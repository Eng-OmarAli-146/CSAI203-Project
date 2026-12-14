from app.models.quiz_attempt import QuizAttempt
from app.models.quiz import Quiz
from app.models.student_answer import StudentAnswer
from app.repositories.base_repository import BaseRepository


class AttemptRepository(BaseRepository):

    def get(self, attempt_id):
        return self.db.get(QuizAttempt, attempt_id)

    def lock_quiz_for_start(self, quiz_id):
        # SQLite serializes writers; acquire the write lock before checking limits.
        # Keep the no-op update and the later insert in the same transaction.
        return (self.db.query(Quiz).filter_by(quiz_id=quiz_id)
                .update({Quiz.quiz_id: Quiz.quiz_id}, synchronize_session=False))

    def count_for_student_quiz(self, student_id, quiz_id):
        return self.db.query(QuizAttempt).filter_by(student_id=student_id, quiz_id=quiz_id).count()

    def in_progress(self, student_id, quiz_id):
        query = self.db.query(QuizAttempt).filter_by(student_id=student_id, quiz_id=quiz_id, status='IN_PROGRESS')
        return query.first()

    def in_progress_of_student(self, student_id):
        return self.db.query(QuizAttempt).filter_by(student_id=student_id, status='IN_PROGRESS').all()

    def in_progress_all(self):
        return self.db.query(QuizAttempt).filter_by(status='IN_PROGRESS').all()

    def list_finalized_for_student(self, student_id):
        query = self.db.query(QuizAttempt).filter(QuizAttempt.student_id == student_id,
                                                   QuizAttempt.status != 'IN_PROGRESS')
        return query.order_by(QuizAttempt.submitted_at.desc()).all()

    def list_finalized(self, quiz_id=None):
        query = self.db.query(QuizAttempt).filter(QuizAttempt.status != 'IN_PROGRESS')
        if quiz_id:
            query = query.filter_by(quiz_id=quiz_id)
        return query.order_by(QuizAttempt.submitted_at.desc()).all()

    def get_answer(self, attempt_id, question_id):
        return self.db.query(StudentAnswer).filter_by(attempt_id=attempt_id, question_id=question_id).first()
