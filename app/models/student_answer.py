from app.extensions import db


class StudentAnswer(db.Model):
    __tablename__ = 'student_answers'
    __table_args__ = (db.UniqueConstraint('attempt_id', 'question_id', name='uq_attempt_question'),)

    answer_id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(db.Integer, db.ForeignKey('quiz_attempts.attempt_id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.question_id'), nullable=False)
    selected_option_id = db.Column(db.Integer, db.ForeignKey('question_options.option_id'))
    is_correct = db.Column(db.Boolean)

    question = db.relationship('Question')
    selected_option = db.relationship('QuestionOption')
