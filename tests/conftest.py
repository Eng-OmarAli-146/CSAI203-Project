import pytest
from flask import g
from werkzeug.security import generate_password_hash
from app import create_app
from app.extensions import db
from app.models.user import User
from config import TestConfig

ADMIN = ('admin@test.com', 'Admin@1234')
STUDENT = ('student@test.com', 'Student@1234')
INACTIVE = ('inactive@test.com', 'Student@1234')


@pytest.fixture
def app(tmp_path):
    class Config(TestConfig):
        UPLOAD_FOLDER = str(tmp_path / 'uploads')

    app = create_app(Config)

    @app.before_request
    def forget_previous_user():
        g.pop('_login_user', None)

    with app.app_context():
        db.create_all()
        db.session.add_all([
            User(name='Admin', email=ADMIN[0], role='ADMIN', password_hash=generate_password_hash(ADMIN[1])),
            User(name='Student', email=STUDENT[0], role='STUDENT', password_hash=generate_password_hash(STUDENT[1])),
            User(name='Inactive', email=INACTIVE[0], role='STUDENT', is_active=False,
                 password_hash=generate_password_hash(INACTIVE[1])),
        ])
        db.session.commit()
        yield app
        db.session.remove()
        db.drop_all()


def log_in(client, credentials):
    return client.post('/auth/login', data={'email': credentials[0], 'password': credentials[1]},
                       follow_redirects=True)


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def admin_client(app):
    client = app.test_client()
    log_in(client, ADMIN)
    return client


@pytest.fixture
def student_client(app):
    client = app.test_client()
    log_in(client, STUDENT)
    return client
