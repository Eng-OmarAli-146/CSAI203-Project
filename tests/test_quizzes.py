from app.extensions import db
from app.models.question import Question
from app.models.quiz import Quiz
from app.models.quiz_attempt import QuizAttempt
from datetime import timedelta
from app.utils.helpers import now
from tests.helpers import make_quiz, student_id
from tests.test_courses import make_course
from tests.test_questions import post_mcq, post_tf


def quiz_form(course_id, **overrides):
    data = {'title': 'Midterm', 'course_id': course_id, 'time_limit_min': '20', 'attempt_limit': '2',
            'result_visibility': 'AFTER_SUBMISSION', 'auto_submit': 'on', 'status': 'DRAFT'}
    data.update(overrides)
    return data


def two_questions(admin_client):
    post_mcq(admin_client)
    post_tf(admin_client)
    ids = []
    for question in Question.query.order_by(Question.question_id):
        ids.append(question.question_id)
    return ids


def test_create_quiz_with_order_and_points(admin_client):
    course = make_course()
    first, second = two_questions(admin_client)
    data = quiz_form(course.course_id, question_ids=[first, second])
    data.update({'order_%d' % first: '2', 'points_%d' % first: '3', 'order_%d' % second: '1', 'points_%d' % second: '1.5'})
    response = admin_client.post('/quizzes/new', data=data, follow_redirects=True)
    assert b'Quiz saved.' in response.data
    quiz = Quiz.query.first()
    links = quiz.quiz_questions
    assert len(links) == 2
    assert links[0].question_id == second and links[0].display_order == 1 and float(links[0].points) == 1.5
    assert links[1].question_id == first and links[1].display_order == 2 and float(links[1].points) == 3.0


def test_quiz_validation(admin_client):
    course = make_course()
    first, _ = two_questions(admin_client)
    for bad, message in [({'title': ' '}, b'title is required'), ({'time_limit_min': '0'}, b'Time limit'),
                         ({'attempt_limit': 'x'}, b'Attempt limit'), ({'result_visibility': 'NEVER'}, b'when results'),
                         ({'status': 'ARCHIVED'}, b'DRAFT or PUBLISHED'), ({'course_id': ''}, b'choose a course')]:
        data = quiz_form(course.course_id, question_ids=[first])
        data.update(bad)
        assert message in admin_client.post('/quizzes/new', data=data).data
    assert Quiz.query.count() == 0


def test_points_must_be_positive(admin_client):
    course = make_course()
    first, _ = two_questions(admin_client)
    data = quiz_form(course.course_id, question_ids=[first])
    data['points_%d' % first] = '-1'
    assert b'Points must be' in admin_client.post('/quizzes/new', data=data).data


def test_quiz_needs_a_question_to_be_published(admin_client):
    course = make_course()
    assert b'at least one question' in admin_client.post('/quizzes/new', data=quiz_form(course.course_id, status='PUBLISHED')).data
    assert Quiz.query.count() == 0
    admin_client.post('/quizzes/new', data=quiz_form(course.course_id))
    quiz = Quiz.query.first()
    assert b'at least one question' in admin_client.post(f'/quizzes/{quiz.quiz_id}/publish', follow_redirects=True).data


def test_edit_settings_and_questions(admin_client):
    quiz = make_quiz(status='DRAFT')
    keep = quiz.quiz_questions[0].question_id
    data = quiz_form(quiz.course_id, title='Renamed', time_limit_min='45', attempt_limit='3',
                     result_visibility='ADMIN_RELEASE', status='PUBLISHED', question_ids=[keep])
    data.pop('auto_submit')
    admin_client.post(f'/quizzes/{quiz.quiz_id}/edit', data=data)
    quiz = db.session.get(Quiz, quiz.quiz_id)
    assert (quiz.title, quiz.time_limit_min, quiz.attempt_limit) == ('Renamed', 45, 3)
    assert quiz.result_visibility == 'ADMIN_RELEASE' and quiz.auto_submit is False and quiz.status == 'PUBLISHED'
    assert len(quiz.quiz_questions) == 1
    assert quiz.quiz_questions[0].question_id == keep


def test_questions_are_locked_after_attempts(admin_client):
    quiz = make_quiz()
    db.session.add(QuizAttempt(student_id=student_id(), quiz_id=quiz.quiz_id, status='SUBMITTED',
                               started_at=now(), deadline_at=now(), submitted_at=now(), score=0))
    db.session.commit()
    admin_client.post(f'/quizzes/{quiz.quiz_id}/edit',
                      data=quiz_form(quiz.course_id, title='New title', status='PUBLISHED', question_ids=[]))
    quiz = db.session.get(Quiz, quiz.quiz_id)
    assert quiz.title == 'New title' and len(quiz.quiz_questions) == 3


def test_publish_unpublish_and_delete(admin_client):
    quiz = make_quiz(status='DRAFT')
    admin_client.post(f'/quizzes/{quiz.quiz_id}/publish')
    assert db.session.get(Quiz, quiz.quiz_id).status == 'PUBLISHED'
    admin_client.post(f'/quizzes/{quiz.quiz_id}/unpublish')
    assert db.session.get(Quiz, quiz.quiz_id).status == 'DRAFT'
    admin_client.post(f'/quizzes/{quiz.quiz_id}/delete')
    assert Quiz.query.count() == 0


def test_quiz_with_attempts_cannot_be_deleted(admin_client):
    quiz = make_quiz()
    db.session.add(QuizAttempt(student_id=student_id(), quiz_id=quiz.quiz_id, status='SUBMITTED',
                               started_at=now(), deadline_at=now(), submitted_at=now(), score=0))
    db.session.commit()
    assert b'Set it to DRAFT' in admin_client.post(f'/quizzes/{quiz.quiz_id}/delete', follow_redirects=True).data
    assert Quiz.query.count() == 1


def test_students_cannot_manage_quizzes(student_client):
    quiz = make_quiz()
    for url in ('/quizzes/new', f'/quizzes/{quiz.quiz_id}/edit'):
        assert student_client.get(url).status_code == 403
    for action in ('publish', 'unpublish', 'delete'):
        assert student_client.post(f'/quizzes/{quiz.quiz_id}/{action}').status_code == 403


def test_student_sees_only_published_quizzes_of_active_courses(student_client):
    make_quiz(status='PUBLISHED')
    draft = make_quiz(status='DRAFT')
    draft.title = 'Hidden draft'
    hidden_course = make_quiz(course=make_course('Closed', 'INACTIVE'))
    hidden_course.title = 'Closed course quiz'
    db.session.commit()
    page = student_client.get('/quizzes/').data
    assert b'Test Quiz' in page and b'Hidden draft' not in page and b'Closed course quiz' not in page


def test_admin_sees_all_quizzes(admin_client):
    make_quiz(status='DRAFT')
    assert b'DRAFT' in admin_client.get('/quizzes/').data
