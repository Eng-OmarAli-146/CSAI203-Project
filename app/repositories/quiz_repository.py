from app.models.course import Course
from app.models.quiz import Quiz
from app.repositories.base_repository import BaseRepository


class QuizRepository(BaseRepository):

    def get(self, quiz_id):
        return self.db.get(Quiz, quiz_id)

    def list_all(self):
        return self.db.query(Quiz).order_by(Quiz.quiz_id.desc()).all()

    def list_published_active(self):
        query = self.db.query(Quiz).join(Course)
        query = query.filter(Quiz.status == 'PUBLISHED', Course.status == 'ACTIVE')
        return query.order_by(Quiz.quiz_id).all()
