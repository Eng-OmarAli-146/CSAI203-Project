"""Integration regression using separate sessions and a file-backed SQLite DB."""
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models.quiz_attempt import QuizAttempt
from app.models.user import User
from app.services.attempt_service import AttemptService, attempt_repository
from config import TestConfig
from tests.helpers import make_quiz


def test_concurrent_starts_resume_same_attempt(tmp_path, monkeypatch):
    class Config(TestConfig):
        SQLALCHEMY_DATABASE_URI = f'sqlite:///{tmp_path / "concurrency.db"}'
        UPLOAD_FOLDER = str(tmp_path / 'uploads')

    app = create_app(Config)
    with app.app_context():
        student = User(name='Concurrent', email='race@test.example', role='STUDENT',
                       password_hash=generate_password_hash('temporary-test-password'))
        db.session.add(student)
        db.session.commit()
        quiz = make_quiz(attempts=1)
        student_id, quiz_id = student.user_id, quiz.quiz_id

    original = attempt_repository.in_progress
    def delayed_check(student_id, quiz_id):
        result = original(student_id, quiz_id)
        time.sleep(0.15)
        return result
    monkeypatch.setattr(attempt_repository, 'in_progress', delayed_check)
    barrier = threading.Barrier(2)

    def start():
        with app.app_context():
            student = db.session.get(User, student_id)
            barrier.wait(timeout=5)
            return AttemptService.start_quiz(student, quiz_id).attempt_id

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(start) for _ in range(2)]
        ids = [future.result(timeout=15) for future in futures]
    with app.app_context():
        assert ids[0] == ids[1]
        assert QuizAttempt.query.filter_by(student_id=student_id, quiz_id=quiz_id).count() == 1
