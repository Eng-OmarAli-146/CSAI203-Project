"""A quiz's questions must not change after a concurrent attempt starts."""
import threading
from concurrent.futures import ThreadPoolExecutor

from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models.quiz import Quiz
from app.models.user import User
from app.services.attempt_service import AttemptService
from app.services.quiz_service import QuizService
from config import TestConfig
from tests.helpers import make_quiz


def test_quiz_edit_serializes_with_start(tmp_path, monkeypatch):
    class Config(TestConfig):
        SQLALCHEMY_DATABASE_URI = f'sqlite:///{tmp_path / "quiz-edit-race.db"}'
        UPLOAD_FOLDER = str(tmp_path / 'uploads')

    app = create_app(Config)
    with app.app_context():
        student = User(name='Student', email='quiz-race@example.test', role='STUDENT',
                       password_hash=generate_password_hash('temporary-test-password'))
        db.session.add(student)
        db.session.commit()
        quiz = make_quiz(attempts=1)
        student_id, quiz_id, course_id = student.user_id, quiz.quiz_id, quiz.course_id
        question_id = quiz.quiz_questions[0].question_id

    check_reached = threading.Event()
    start_done = threading.Event()
    start_before_edit = []
    original = QuizService._read_rows

    def delayed_read(rows):
        chosen = original(rows)
        check_reached.set()
        start_before_edit.append(start_done.wait(timeout=0.5))
        return chosen

    monkeypatch.setattr(QuizService, '_read_rows', staticmethod(delayed_read))

    def edit():
        with app.app_context():
            QuizService.save_quiz(quiz_id, course_id, 'Edited quiz', 10, 1,
                                  'AFTER_SUBMISSION', True, 'PUBLISHED',
                                  [{'question_id': question_id, 'points': '2', 'order': '1'}])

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
    assert start_before_edit == [False]
    with app.app_context():
        quiz = db.session.get(Quiz, quiz_id)
        assert len(quiz.attempts) == 1
        assert [link.question_id for link in quiz.quiz_questions] == [question_id]
