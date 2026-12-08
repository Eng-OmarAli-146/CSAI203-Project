from app.extensions import db


class Question(db.Model):
    __tablename__ = 'questions'
    __table_args__ = (db.CheckConstraint("question_type IN ('MCQ','TRUE_FALSE')", name='ck_questions_type'),)

    question_id = db.Column(db.Integer, primary_key=True)
    question_text = db.Column(db.Text, nullable=False)
    question_type = db.Column(db.String(10), nullable=False)
    points = db.Column(db.Numeric(5, 2), default=1)

    options = db.relationship('QuestionOption', backref='question', cascade='all, delete-orphan',
                              order_by='QuestionOption.option_id')
    quiz_links = db.relationship('QuizQuestion', backref='question')
