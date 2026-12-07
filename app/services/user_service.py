import re
from werkzeug.security import generate_password_hash
from app.models.user import User
from app.repositories.repository_factory import RepositoryFactory
from app.utils.errors import NotFoundError, ValidationError

EMAIL_PATTERN = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
user_repository = RepositoryFactory.get_repository('user')


class UserService:

    @staticmethod
    def list_students():
        return user_repository.list_students()

    @staticmethod
    def get_student(user_id):
        user = user_repository.get_by_id(user_id)
        if user is None or user.role != 'STUDENT':
            raise NotFoundError('Student not found.')
        return user

    @staticmethod
    def _check(name, email, password, user_id, password_required):
        name = (name or '').strip()
        email = (email or '').strip().lower()
        if not name:
            raise ValidationError('Name is required.')
        if len(name) > 100:
            raise ValidationError('Name must be 100 characters or fewer.')
        if not email:
            raise ValidationError('Email is required.')
        if len(email) > 120 or not EMAIL_PATTERN.match(email):
            raise ValidationError('Please enter a valid email address.')
        other = user_repository.get_by_email(email)
        if other is not None and other.user_id != user_id:
            raise ValidationError('This email is already used by another account.')
        if password_required or password:
            if len(password or '') < 8:
                raise ValidationError('Password must be at least 8 characters.')
        return name, email

    @staticmethod
    def create_account(name, email, password, role):
        if role not in ('STUDENT', 'ADMIN'):
            raise ValidationError('Unknown account type.')
        name, email = UserService._check(name, email, password, None, True)
        user = User(name=name, email=email, role=role, is_active=True,
                    password_hash=generate_password_hash(password))
        user_repository.add(user)
        user_repository.commit()
        return user

    @staticmethod
    def create_student(name, email, password):
        return UserService.create_account(name, email, password, 'STUDENT')

    @staticmethod
    def update_student(user_id, name, email, password):
        student = UserService.get_student(user_id)
        name, email = UserService._check(name, email, password, user_id, False)
        student.name = name
        student.email = email
        if password:
            student.password_hash = generate_password_hash(password)
        user_repository.commit()
        return student

    @staticmethod
    def set_active(user_id, active):
        student = UserService.get_student(user_id)
        student.is_active = active
        if not active:
            user_repository.delete_sessions_of_user(user_id)
        user_repository.commit()
        return student
