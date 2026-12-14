"""Focused NFR checks. These do not certify all SRS acceptance criteria."""
import re

import pytest
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models.chapter import Chapter
from app.models.quiz_attempt import QuizAttempt
from app.models.student_answer import StudentAnswer
from app.models.user import User
from config import TestConfig
from tests.helpers import answers_for, make_quiz


@pytest.fixture
def persistent_app(tmp_path):
    class Config(TestConfig):
        SQLALCHEMY_DATABASE_URI = f'sqlite:///{tmp_path / "nfr.db"}'
        UPLOAD_FOLDER = str(tmp_path / 'uploads')
        WTF_CSRF_ENABLED = True

    app = create_app(Config)
    with app.app_context():
        db.session.add(User(name='Student', email='nfr@example.test', role='STUDENT',
                            password_hash=generate_password_hash('test-only-password')))
        db.session.commit()
    return app, Config


def token(page):
    match = re.search(rb'name="csrf_token"[^>]*value="([^"]+)"', page.data)
    assert match is not None
    return match.group(1).decode()


def login(client):
    page = client.get('/auth/login')
    return client.post('/auth/login', data={'csrf_token': token(page), 'email': 'nfr@example.test',
                                             'password': 'test-only-password'})


def test_csrf_and_admin_authorization_with_real_csrf(persistent_app):
    app, _ = persistent_app
    client = app.test_client()
    assert client.post('/auth/login', data={'email': 'nfr@example.test',
                                            'password': 'test-only-password'}).status_code == 400
    assert login(client).status_code == 302
    assert client.get('/admin/users').status_code == 403
    assert client.post('/admin/courses/new', data={'title': 'no csrf'}).status_code == 400


def test_foreign_key_integrity_rejects_missing_parent(persistent_app):
    app, _ = persistent_app
    with app.app_context():
        db.session.add(Chapter(course_id=999999, title='Invalid parent', display_order=1))
        with pytest.raises(IntegrityError):
            db.session.commit()
        db.session.rollback()
        assert Chapter.query.count() == 0


def test_confirmed_submission_persists_across_app_restart(persistent_app):
    app, config = persistent_app
    with app.app_context():
        quiz = make_quiz(attempts=1)
        quiz_id = quiz.quiz_id
        answers = answers_for(quiz)

    client = app.test_client()
    assert login(client).status_code == 302
    quiz_page = client.get('/quizzes/')
    response = client.post(f'/attempt/start/{quiz_id}', data={'csrf_token': token(quiz_page)})
    assert response.status_code == 302
    attempt_page = client.get(response.headers['Location'])
    data = dict(answers, csrf_token=token(attempt_page))
    assert client.post(response.headers['Location'] + '/submit', data=data).status_code == 302

    restarted = create_app(config)
    with restarted.app_context():
        saved = QuizAttempt.query.one()
        assert saved.status == 'SUBMITTED'
        assert float(saved.score) == 6.0
        assert StudentAnswer.query.count() == 3
        assert all(answer.is_correct for answer in saved.answers)
