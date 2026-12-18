from sqlalchemy import or_
from app.models.quiz_attempt import QuizAttempt
from app.models.quiz import Quiz
from app.models.course import Course
from app.models.user import User
from app.models.student_answer import StudentAnswer
from app.repositories.base_repository import BaseRepository
from app.utils.search import contains_pattern, normalize_search_term

FINALIZED_STATUSES = ('SUBMITTED', 'AUTO_SUBMITTED', 'EXPIRED')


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

    def list_finalized_for_student(self, student_id, search=None, status=None):
        query = (self.db.query(QuizAttempt)
                 .join(Quiz, QuizAttempt.quiz_id == Quiz.quiz_id)
                 .join(Course, Quiz.course_id == Course.course_id)
                 .filter(QuizAttempt.student_id == student_id,
                         QuizAttempt.status.in_(FINALIZED_STATUSES)))
        if status in FINALIZED_STATUSES:
            query = query.filter(QuizAttempt.status == status)
        term = normalize_search_term(search)
        if term:
            pattern = contains_pattern(term)
            query = query.filter(or_(Quiz.title.ilike(pattern, escape='\\'),
                                     Course.title.ilike(pattern, escape='\\')))
        return query.order_by(QuizAttempt.submitted_at.desc()).all()

    def list_finalized(self, quiz_id=None, search=None, status=None):
        query = (self.db.query(QuizAttempt)
                 .join(Quiz, QuizAttempt.quiz_id == Quiz.quiz_id)
                 .join(Course, Quiz.course_id == Course.course_id)
                 .join(User, QuizAttempt.student_id == User.user_id)
                 .filter(QuizAttempt.status.in_(FINALIZED_STATUSES)))
        if quiz_id:
            query = query.filter(QuizAttempt.quiz_id == quiz_id)
        if status in FINALIZED_STATUSES:
            query = query.filter(QuizAttempt.status == status)
        term = normalize_search_term(search)
        if term:
            pattern = contains_pattern(term)
            query = query.filter(or_(User.name.ilike(pattern, escape='\\'),
                                     User.email.ilike(pattern, escape='\\'),
                                     Quiz.title.ilike(pattern, escape='\\'),
                                     Course.title.ilike(pattern, escape='\\')))
        return query.order_by(QuizAttempt.submitted_at.desc()).all()

    def get_answer(self, attempt_id, question_id):
        return self.db.query(StudentAnswer).filter_by(attempt_id=attempt_id, question_id=question_id).first()
