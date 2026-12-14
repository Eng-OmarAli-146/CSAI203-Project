from app.models.question import Question
from app.models.quiz_question import QuizQuestion
from app.models.quiz_attempt import QuizAttempt
from app.repositories.base_repository import BaseRepository


class QuestionRepository(BaseRepository):

    def get(self, question_id):
        return self.db.get(Question, question_id)

    def list(self, question_type=None, search=None):
        query = self.db.query(Question)
        if question_type:
            query = query.filter_by(question_type=question_type)
        if search:
            query = query.filter(Question.question_text.ilike('%' + search + '%'))
        return query.order_by(Question.question_id.desc()).all()

    def lock_for_edit(self, question_id):
        # Acquire SQLite's write lock before testing for attempts; hold it through commit.
        return (self.db.query(Question).filter_by(question_id=question_id)
                .update({Question.question_id: Question.question_id}, synchronize_session=False))

    def has_attempts(self, question_id):
        return (self.db.query(QuizAttempt.attempt_id)
                .join(QuizQuestion, QuizQuestion.quiz_id == QuizAttempt.quiz_id)
                .filter(QuizQuestion.question_id == question_id)
                .first() is not None)

    def is_used_in_quiz(self, question_id):
        count = self.db.query(QuizQuestion).filter_by(question_id=question_id).count()
        return count > 0
