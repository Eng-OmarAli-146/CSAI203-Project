from app.repositories.announcement_repository import AnnouncementRepository
from app.repositories.attempt_repository import AttemptRepository
from app.repositories.content_repository import ContentRepository
from app.repositories.course_repository import CourseRepository
from app.repositories.question_repository import QuestionRepository
from app.repositories.quiz_repository import QuizRepository
from app.repositories.repository_factory import RepositoryFactory
from app.repositories.user_repository import UserRepository


def test_factory_returns_user_repo():
    repo = RepositoryFactory.get_repository('user')
    assert isinstance(repo, UserRepository)


def test_factory_returns_course_repo():
    repo = RepositoryFactory.get_repository('course')
    assert isinstance(repo, CourseRepository)


def test_factory_returns_content_repo():
    repo = RepositoryFactory.get_repository('content')
    assert isinstance(repo, ContentRepository)


def test_factory_returns_question_repo():
    repo = RepositoryFactory.get_repository('question')
    assert isinstance(repo, QuestionRepository)


def test_factory_returns_quiz_repo():
    repo = RepositoryFactory.get_repository('quiz')
    assert isinstance(repo, QuizRepository)


def test_factory_returns_attempt_repo():
    repo = RepositoryFactory.get_repository('attempt')
    assert isinstance(repo, AttemptRepository)


def test_factory_returns_announcement_repo():
    repo = RepositoryFactory.get_repository('announcement')
    assert isinstance(repo, AnnouncementRepository)


def test_factory_is_case_insensitive():
    repo = RepositoryFactory.get_repository('USER')
    assert isinstance(repo, UserRepository)


def test_factory_invalid_type():
    try:
        RepositoryFactory.get_repository('unknown')
        assert False
    except ValueError as error:
        assert 'Unknown repository type' in str(error)
