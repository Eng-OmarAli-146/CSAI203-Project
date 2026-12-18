"""Integration coverage for SRS v2.0 search and filter requirements FR-21--FR-25."""
from app.extensions import db
from app.models.announcement import Announcement
from app.models.chapter import Chapter
from app.models.course import Course
from app.models.learning_resource import LearningResource
from app.models.quiz_attempt import QuizAttempt
from app.models.topic import Topic
from tests.helpers import answers_for, make_quiz, second_student_client
from tests.test_announcements import post_announcement
from tests.test_courses import make_course


def add_attempt(client, quiz, correct_count=3):
    client.post(f'/attempt/start/{quiz.quiz_id}')
    attempt = (QuizAttempt.query.filter_by(quiz_id=quiz.quiz_id)
               .order_by(QuizAttempt.attempt_id.desc()).first())
    client.post(f'/attempt/{attempt.attempt_id}/submit', data=answers_for(quiz, correct_count))
    return db.session.get(QuizAttempt, attempt.attempt_id)


def add_content(course, topic_title, topic_text, resource_title):
    chapter = Chapter(course_id=course.course_id, title='Chapter One', display_order=1)
    db.session.add(chapter)
    db.session.commit()
    topic = Topic(chapter_id=chapter.chapter_id, title=topic_title, content=topic_text, display_order=1)
    db.session.add(topic)
    db.session.commit()
    resource = LearningResource(topic_id=topic.topic_id, title=resource_title,
                                resource_type='URL', location='https://learn.example.org/resource')
    db.session.add(resource)
    db.session.commit()
    return topic, resource


def test_fr21_course_search_matches_title_or_description_and_hides_inactive(student_client):
    db.session.add_all([
        Course(title='Astronomy Basics', description='Stars and planets', status='ACTIVE'),
        Course(title='Biology', description='Cellular structures', status='ACTIVE'),
        Course(title='Hidden Astronomy', description='Inactive content', status='INACTIVE'),
    ])
    db.session.commit()

    by_title = student_client.get('/student/courses?q=ASTRONOMY').data.decode()
    assert 'Astronomy Basics' in by_title
    assert 'Hidden Astronomy' not in by_title
    assert 'Biology' not in by_title

    by_description = student_client.get('/student/courses?q=cellular').data.decode()
    assert 'Biology' in by_description
    assert 'Astronomy Basics' not in by_description


def test_fr21_course_search_treats_like_wildcards_as_literal(student_client):
    db.session.add_all([
        Course(title='100% Complete', description='', status='ACTIVE'),
        Course(title='1000 Complete', description='', status='ACTIVE'),
    ])
    db.session.commit()
    page = student_client.get('/student/courses?q=%25').data.decode()
    assert '100% Complete' in page
    assert '1000 Complete' not in page


def test_fr22_content_search_matches_topic_text_and_resource_titles(student_client):
    active = make_course('Active Biology')
    inactive = make_course('Inactive Biology', 'INACTIVE')
    add_content(active, 'Cell Structure', 'Mitochondria produce energy.', 'Cell handbook')
    add_content(inactive, 'Hidden Cell Structure', 'Mitochondria hidden.', 'Hidden handbook')

    topic_page = student_client.get('/student/content/search?q=mitochondria').data.decode()
    assert 'Cell Structure' in topic_page
    assert 'Hidden Cell Structure' not in topic_page
    assert 'Active Biology' in topic_page

    resource_page = student_client.get('/student/content/search?q=handbook').data.decode()
    assert 'Cell handbook' in resource_page
    assert 'Hidden handbook' not in resource_page


def test_fr22_blank_content_search_does_not_return_the_full_catalog(student_client):
    course = make_course('Materials')
    add_content(course, 'Lesson', 'Content', 'Reading')
    page = student_client.get('/student/content/search').data
    assert b'Enter a keyword' in page
    assert b'Reading' not in page


def test_fr23_student_quiz_search_filters_by_title_course_and_visibility(student_client):
    active_course = make_course('Algebra Department')
    hidden_course = make_course('Closed Algebra', 'INACTIVE')
    visible = make_quiz(course=active_course)
    visible.title = 'Linear Equations'
    draft = make_quiz(course=active_course, status='DRAFT')
    draft.title = 'Linear Draft'
    hidden = make_quiz(course=hidden_course)
    hidden.title = 'Linear Closed'
    db.session.commit()

    page = student_client.get('/quizzes/?q=LINEAR').data.decode()
    assert 'Linear Equations' in page
    assert 'Linear Draft' not in page
    assert 'Linear Closed' not in page

    course_page = student_client.get(f'/quizzes/?course_id={active_course.course_id}').data.decode()
    assert 'Linear Equations' in course_page
    assert 'Linear Closed' not in course_page


def test_fr23_student_can_filter_quizzes_by_per_student_state(student_client):
    running_quiz = make_quiz()
    running_quiz.title = 'Running quiz'
    db.session.commit()
    student_client.post(f'/attempt/start/{running_quiz.quiz_id}')

    running_page = student_client.get('/quizzes/?state=IN_PROGRESS').data.decode()
    available_page = student_client.get('/quizzes/?state=AVAILABLE').data.decode()
    assert 'Running quiz' in running_page
    assert 'Running quiz' not in available_page

    completed_quiz = make_quiz(attempts=1)
    completed_quiz.title = 'Completed quiz'
    db.session.commit()
    add_attempt(student_client, completed_quiz)
    completed_page = student_client.get('/quizzes/?state=COMPLETED').data.decode()
    assert 'Completed quiz' in completed_page
    assert 'Start Quiz' not in completed_page


def test_fr24_student_result_filters_keep_ownership_and_result_visibility(student_client, app):
    biology = make_quiz()
    biology.title = 'Biology Final'
    chemistry = make_quiz()
    chemistry.title = 'Chemistry Quiz'
    db.session.commit()
    add_attempt(student_client, biology, 2)
    add_attempt(student_client, chemistry, 1)
    hidden = make_quiz(visibility='ADMIN_RELEASE')
    hidden.title = 'Physics Hidden'
    db.session.commit()
    add_attempt(student_client, hidden, 3)

    page = student_client.get('/results/?q=biology&status=SUBMITTED').data.decode()
    assert 'Biology Final' in page
    assert 'Chemistry Quiz' not in page

    hidden_page = student_client.get('/results/?q=physics&status=SUBMITTED').data.decode()
    assert 'Physics Hidden' in hidden_page
    assert 'Hidden until the Admin releases it' in hidden_page
    assert '6.00 / 6.00' not in hidden_page

    other = second_student_client(app)
    other_page = other.get('/results/?q=Biology').data
    assert b'Biology Final' not in other_page


def test_fr24_admin_can_filter_by_student_quiz_and_status(admin_client, student_client):
    quiz = make_quiz()
    quiz.title = 'Data Structures'
    db.session.commit()
    add_attempt(student_client, quiz)

    page = admin_client.get('/results/?q=student%40test.com&status=SUBMITTED').data.decode()
    all_attempts = page.split('<h5 class="mt-4">All attempts</h5>')[-1]
    assert 'Data Structures' in all_attempts
    assert '>Student</td>' in all_attempts

    no_match = admin_client.get('/results/?q=missing%40test.com&status=SUBMITTED').data
    assert b'No attempts match these filters' in no_match


def test_fr25_student_announcement_search_never_exposes_drafts(admin_client, student_client):
    post_announcement(admin_client, title='Exam reminder', message='Exam starts Sunday.', status='PUBLISHED')
    post_announcement(admin_client, title='Exam draft', message='Internal exam note.', status='DRAFT')

    page = student_client.get('/announcements/?q=exam&status=DRAFT').data.decode()
    assert 'Exam reminder' in page
    assert 'Exam draft' not in page
    assert 'Internal exam note' not in page


def test_fr25_admin_can_search_and_filter_announcement_status(admin_client):
    post_announcement(admin_client, title='Exam reminder', status='PUBLISHED')
    post_announcement(admin_client, title='Exam draft', status='DRAFT')

    page = admin_client.get('/announcements/?q=exam&status=DRAFT').data.decode()
    assert 'Exam draft' in page
    assert 'Exam reminder' not in page
