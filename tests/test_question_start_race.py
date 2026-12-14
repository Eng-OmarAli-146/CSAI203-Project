"""An edit and a quiz start must not both pass their checks out of order."""
import threading
from concurrent.futures import ThreadPoolExecutor

from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models.user import User
from app.services.attempt_service import AttemptService
from app.services.question_service import QuestionService, question_repository
from config import TestConfig
from tests.helpers import make_quiz


def test_question_edit_serializes_with_concurrent_quiz_start(tmp_path, monkeypatch):
    class Config(TestConfig):
        SQLALCHEMY_DATABASE_URI = f'sqlite:///{tmp_path / "race.db"}'
        UPLOAD_FOLDER = str(tmp_path / 'uploads')

    app = create_app(Config)
    with app.app_context():
        student = User(name='Student', email='race@example.test', role='STUDENT',
                       password_hash=generate_password_hash('temporary-test-password'))
        db.session.add(student)
        db.session.commit()
        quiz = make_quiz(attempts=1)
        student_id, quiz_id = student.user_id, quiz.quiz_id
        question_id = quiz.quiz_questions[0].question_id

    check_reached = threading.Event()
    start_done = threading.Event()
    start_completed_before_edit = []
    original = question_repository.has_attempts

    def delayed_check(question_id):
        result = original(question_id)
        check_reached.set()
        start_completed_before_edit.append(start_done.wait(timeout=0.5))
        return result

    monkeypatch.setattr(question_repository, 'has_attempts', delayed_check)

    def edit():
        with app.app_context():
            QuestionService.save_mcq(question_id, 'Edited before start', '2', ['Yes', 'No'], '0')

    def start():
        assert check_reached.wait(timeout=5)
        with app.app_context():
            student = db.session.get(User, student_id)
            AttemptService.start_quiz(student, quiz_id)
            start_done.set()

    with ThreadPoolExecutor(max_workers=2) as pool:
        edit_future = pool.submit(edit)
        start_future = pool.submit(start)
        edit_future.result(timeout=15)
        start_future.result(timeout=15)
    assert start_completed_before_edit == [False]
