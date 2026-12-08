from decimal import Decimal
from app.extensions import db


class Quiz(db.Model):
    __tablename__ = 'quizzes'
    __table_args__ = (
        db.CheckConstraint('time_limit_min > 0', name='ck_quizzes_time'),
        db.CheckConstraint('attempt_limit >= 1', name='ck_quizzes_attempts'),
        db.CheckConstraint("result_visibility IN ('AFTER_SUBMISSION','ADMIN_RELEASE')", name='ck_quizzes_visibility'),
        db.CheckConstraint("status IN ('DRAFT','PUBLISHED')", name='ck_quizzes_status'),
    )

    quiz_id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.course_id'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    time_limit_min = db.Column(db.Integer, nullable=False)
    attempt_limit = db.Column(db.Integer, nullable=False)
    result_visibility = db.Column(db.String(20), default='AFTER_SUBMISSION')
    auto_submit = db.Column(db.Boolean, default=True)
    status = db.Column(db.String(10), default='DRAFT')

    quiz_questions = db.relationship('QuizQuestion', backref='quiz', cascade='all, delete-orphan',
                                     order_by='QuizQuestion.display_order')

    @property
    def total_points(self):
        total = Decimal('0.00')
        for link in self.quiz_questions:
            total = total + link.points
        return total
