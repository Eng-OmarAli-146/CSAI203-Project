from app.models.user import User
from app.models.user_session import UserSession
from app.repositories.base_repository import BaseRepository


class UserRepository(BaseRepository):

    def get_by_id(self, user_id):
        return self.db.get(User, user_id)

    def get_by_email(self, email):
        return self.db.query(User).filter_by(email=email).first()

    def list_students(self):
        return self.db.query(User).filter_by(role='STUDENT').order_by(User.name).all()

    def get_session(self, token):
        return self.db.get(UserSession, token)

    def delete_sessions_of_user(self, user_id):
        self.db.query(UserSession).filter_by(user_id=user_id).delete()
