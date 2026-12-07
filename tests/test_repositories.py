from unittest.mock import MagicMock

from app.extensions import db
from app.models.course import Course
from app.models.question import Question
from app.repositories.course_repository import CourseRepository
from app.repositories.question_repository import QuestionRepository
from app.repositories.user_repository import UserRepository


def test_user_repository_finds_user_by_email(app):
    repo = UserRepository()
    user = repo.get_by_email('student@test.com')

    assert user is not None
    assert user.role == 'STUDENT'


def test_user_repository_get_by_id_uses_database_session(app):
    repo = UserRepository()
    fake_user = MagicMock()
    repo.db = MagicMock()
    repo.db.get.return_value = fake_user

    result = repo.get_by_id(7)

    assert result is fake_user
    repo.db.get.assert_called_once()


def test_course_repository_returns_only_active_courses(app):
    db.session.add(Course(title='Active Repository Course', status='ACTIVE'))
    db.session.add(Course(title='Inactive Repository Course', status='INACTIVE'))
    db.session.commit()

    repo = CourseRepository()
    titles = []
    for course in repo.list_active():
        titles.append(course.title)

    assert 'Active Repository Course' in titles
    assert 'Inactive Repository Course' not in titles


def test_question_repository_filters_by_type_and_search(app):
    db.session.add(Question(question_text='Repository Python question', question_type='MCQ'))
    db.session.add(Question(question_text='Repository Flask question', question_type='TRUE_FALSE'))
    db.session.commit()

    repo = QuestionRepository()
    mcq = repo.list(question_type='MCQ', search='Python')
    true_false = repo.list(question_type='TRUE_FALSE', search='Flask')

    assert len(mcq) == 1
    assert mcq[0].question_text == 'Repository Python question'
    assert len(true_false) == 1
    assert true_false[0].question_text == 'Repository Flask question'


def test_base_repository_can_add_commit_and_delete(app):
    repo = CourseRepository()
    course = Course(title='Temporary Repository Course', status='ACTIVE')
    repo.add(course)
    repo.commit()
    course_id = course.course_id

    assert repo.get(course_id) is course

    repo.delete(course)
    repo.commit()

    assert repo.get(course_id) is None
