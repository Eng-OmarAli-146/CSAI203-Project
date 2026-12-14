from app.models.course import Course
from app.models.quiz import Quiz
from app.repositories.base_repository import BaseRepository


class QuizRepository(BaseRepository):

    def get(self, quiz_id):
        return self.db.get(Quiz, quiz_id)

    def refresh_for_start(self, quiz):
        # Availability may have changed before the start transaction got its lock.
        self.db.refresh(quiz)
        self.db.refresh(quiz.course)
        return quiz

    def refresh(self, quiz):
        self.db.refresh(quiz)
        return quiz

    def lock_for_edit(self, quiz_id):
        # Serialize edits with attempt starts on SQLite until the transaction ends.
        return (self.db.query(Quiz).filter_by(quiz_id=quiz_id)
                .update({Quiz.quiz_id: Quiz.quiz_id}, synchronize_session=False))

    def list_all(self):
        return self.db.query(Quiz).order_by(Quiz.quiz_id.desc()).all()

    def list_published_active(self):
        query = self.db.query(Quiz).join(Course)
        query = query.filter(Quiz.status == 'PUBLISHED', Course.status == 'ACTIVE')
        return query.order_by(Quiz.quiz_id).all()
