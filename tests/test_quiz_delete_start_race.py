"""Deleting a quiz and starting an attempt must be ordered safely."""
import threading
from concurrent.futures import ThreadPoolExecutor

from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models.quiz import Quiz
from app.models.quiz_attempt import QuizAttempt
from app.models.user import User
from app.services.attempt_service import AttemptService
from app.services.quiz_service import QuizService, quiz_repository
from app.utils.errors import NotFoundError
from config import TestConfig
from tests.helpers import make_quiz


def test_delete_serializes_with_concurrent_start(tmp_path, monkeypatch):
    class Config(TestConfig):
        SQLALCHEMY_DATABASE_URI = f'sqlite:///{tmp_path / "delete-race.db"}'
        UPLOAD_FOLDER = str(tmp_path / 'uploads')

    app = create_app(Config)
    with app.app_context():
        student = User(name='Student', email='delete-race@example.test', role='STUDENT',
                       password_hash=generate_password_hash('temporary-test-password'))
        db.session.add(student)
        db.session.commit()
        quiz = make_quiz(attempts=1)
        student_id, quiz_id = student.user_id, quiz.quiz_id

    before_delete = threading.Event()
    start_done = threading.Event()
    start_before_delete = []
    original = quiz_repository.delete

    def delayed_delete(quiz):
        before_delete.set()
        start_before_delete.append(start_done.wait(timeout=0.5))
        return original(quiz)
    monkeypatch.setattr(quiz_repository, 'delete', delayed_delete)

    def delete():
        with app.app_context():
            QuizService.delete_quiz(quiz_id)

    def start():
        assert before_delete.wait(timeout=5)
        with app.app_context():
            student = db.session.get(User, student_id)
            try:
                AttemptService.start_quiz(student, quiz_id)
            except NotFoundError:
                pass
            start_done.set()

    with ThreadPoolExecutor(max_workers=2) as pool:
        delete_future = pool.submit(delete)
        start_future = pool.submit(start)
        delete_future.result(timeout=15)
        start_future.result(timeout=15)
    assert start_before_delete == [False]
    with app.app_context():
        assert db.session.get(Quiz, quiz_id) is None
        assert QuizAttempt.query.filter_by(quiz_id=quiz_id).count() == 0
