from app.extensions import db


class QuestionOption(db.Model):
    __tablename__ = 'question_options'

    option_id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.question_id'), nullable=False)
    option_text = db.Column(db.String(300), nullable=False)
    is_correct = db.Column(db.Boolean, nullable=False)
