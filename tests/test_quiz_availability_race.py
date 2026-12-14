"""Availability must be checked again when the quiz-start write lock is acquired."""
import threading
from concurrent.futures import ThreadPoolExecutor

import pytest
from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models.course import Course
from app.models.quiz import Quiz
from app.models.quiz_attempt import QuizAttempt
from app.models.user import User
from app.services.attempt_service import AttemptService, attempt_repository
from app.utils.errors import NotFoundError
from config import TestConfig
from tests.helpers import make_quiz


@pytest.mark.parametrize('target', ['quiz', 'course'])
def test_start_rechecks_availability_after_lock(tmp_path, monkeypatch, target):
    class Config(TestConfig):
        SQLALCHEMY_DATABASE_URI = f'sqlite:///{tmp_path / "availability.db"}'
        UPLOAD_FOLDER = str(tmp_path / 'uploads')

    app = create_app(Config)
    with app.app_context():
        student = User(name='Student', email='availability@example.test', role='STUDENT',
                       password_hash=generate_password_hash('temporary-test-password'))
        db.session.add(student)
        db.session.commit()
        quiz = make_quiz(attempts=1)
        student_id, quiz_id, course_id = student.user_id, quiz.quiz_id, quiz.course_id

    before_lock = threading.Event()
    change_done = threading.Event()
    original = attempt_repository.lock_quiz_for_start

    def delayed_lock(quiz_id):
        before_lock.set()
        assert change_done.wait(timeout=5)
        return original(quiz_id)
    monkeypatch.setattr(attempt_repository, 'lock_quiz_for_start', delayed_lock)

    def start():
        with app.app_context():
            student = db.session.get(User, student_id)
            with pytest.raises(NotFoundError):
                AttemptService.start_quiz(student, quiz_id)

    def make_unavailable():
        assert before_lock.wait(timeout=5)
        with app.app_context():
            if target == 'quiz':
                db.session.get(Quiz, quiz_id).status = 'DRAFT'
            else:
                db.session.get(Course, course_id).status = 'INACTIVE'
            db.session.commit()
        change_done.set()

    with ThreadPoolExecutor(max_workers=2) as pool:
        start_future = pool.submit(start)
        change_future = pool.submit(make_unavailable)
        start_future.result(timeout=15)
        change_future.result(timeout=15)
    with app.app_context():
        assert QuizAttempt.query.filter_by(student_id=student_id, quiz_id=quiz_id).count() == 0
