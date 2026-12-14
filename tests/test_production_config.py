import pytest

from app import create_app
from config import ProductionConfig


def test_production_requires_explicit_secrets(tmp_path):
    class MissingSecrets(ProductionConfig):
        SECRET_KEY = ''
        ADMIN_SIGNUP_CODE = ''
        SQLALCHEMY_DATABASE_URI = 'sqlite://'
        UPLOAD_FOLDER = str(tmp_path / 'uploads')

    with pytest.raises(RuntimeError, match='SECRET_KEY'):
        create_app(MissingSecrets)


def test_production_requires_admin_registration_code(tmp_path):
    class MissingCode(ProductionConfig):
        SECRET_KEY = 'an-explicit-secret-value'
        ADMIN_SIGNUP_CODE = ''
        SQLALCHEMY_DATABASE_URI = 'sqlite://'
        UPLOAD_FOLDER = str(tmp_path / 'uploads')

    with pytest.raises(RuntimeError, match='ADMIN_SIGNUP_CODE'):
        create_app(MissingCode)


def test_production_uses_secure_cookie_settings(tmp_path):
    class ValidProduction(ProductionConfig):
        SECRET_KEY = 'an-explicit-secret-value'
        ADMIN_SIGNUP_CODE = 'an-explicit-admin-code'
        SQLALCHEMY_DATABASE_URI = 'sqlite://'
        UPLOAD_FOLDER = str(tmp_path / 'uploads')

    app = create_app(ValidProduction)
    assert app.config['SESSION_COOKIE_SECURE'] is True
    assert app.config['SESSION_COOKIE_HTTPONLY'] is True
    assert app.config['SESSION_COOKIE_SAMESITE'] == 'Lax'
    assert app.debug is False
