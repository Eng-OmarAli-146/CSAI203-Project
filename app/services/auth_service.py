import secrets
from datetime import timedelta
from flask import current_app
from werkzeug.security import check_password_hash
from app.models.user_session import UserSession
from app.repositories.repository_factory import RepositoryFactory
from app.services.user_service import UserService
from app.utils.errors import ValidationError
from app.utils.helpers import now

LOGIN_ERROR = 'Invalid email or password.'
user_repository = RepositoryFactory.get_repository('user')


class AuthService:

    @staticmethod
    def login(email, password, login_as=None):
        email = (email or '').strip().lower()
        user = user_repository.get_by_email(email)
        if user is None or not user.is_active or not check_password_hash(user.password_hash, password or ''):
            raise ValidationError(LOGIN_ERROR)
        if login_as and user.role != login_as.upper():
            kind = user.role.title()
            raise ValidationError('This is a ' + kind + ' account. Choose "' + kind + '" and try again.')

        token = secrets.token_hex(32)
        started = now()
        expires = started + timedelta(hours=current_app.config['SESSION_HOURS'])
        user_repository.add(UserSession(session_id=token, user_id=user.user_id,
                                       created_at=started, expires_at=expires))
        user_repository.commit()
        return user, token

    @staticmethod
    def register(name, email, password, confirm_password, account_type, admin_code):
        account_type = (account_type or '').strip().lower()
        if account_type not in ('student', 'admin'):
            raise ValidationError('Please choose Student or Admin.')
        if password != confirm_password:
            raise ValidationError('The two passwords do not match.')
        if account_type == 'admin':
            expected = current_app.config['ADMIN_SIGNUP_CODE']
            if not secrets.compare_digest((admin_code or '').encode(), expected.encode()):
                raise ValidationError('The admin code is not correct.')
        return UserService.create_account(name, email, password, account_type.upper())

    @staticmethod
    def get_user_from_session(token, user_id):
        if not token:
            return None
        record = user_repository.get_session(token)
        if record is None or record.user_id != user_id or record.expires_at < now():
            return None
        user = user_repository.get_by_id(user_id)
        if user is None or not user.is_active:
            return None
        return user

    @staticmethod
    def logout(token):
        if not token:
            return
        record = user_repository.get_session(token)
        if record is not None:
            user_repository.delete(record)
            user_repository.commit()
