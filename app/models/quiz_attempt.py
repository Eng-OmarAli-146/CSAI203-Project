from app.extensions import db


class QuizAttempt(db.Model):
    __tablename__ = 'quiz_attempts'
    __table_args__ = (db.CheckConstraint(
        "status IN ('IN_PROGRESS','SUBMITTED','AUTO_SUBMITTED','EXPIRED')", name='ck_attempts_status'),)

    attempt_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.quiz_id'), nullable=False)
    status = db.Column(db.String(15), nullable=False, default='IN_PROGRESS')
    started_at = db.Column(db.DateTime, nullable=False)
    deadline_at = db.Column(db.DateTime, nullable=False)
    submitted_at = db.Column(db.DateTime)
    score = db.Column(db.Numeric(6, 2))
    paused_at = db.Column(db.DateTime)

    student = db.relationship('User')
    quiz = db.relationship('Quiz', backref='attempts')
    answers = db.relationship('StudentAnswer', backref='attempt', cascade='all, delete-orphan')
