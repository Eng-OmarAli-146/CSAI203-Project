from app.extensions import db


class QuizQuestion(db.Model):
    __tablename__ = 'quiz_questions'

    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.quiz_id'), primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.question_id'), primary_key=True)
    display_order = db.Column(db.Integer, nullable=False)
    points = db.Column(db.Numeric(5, 2), nullable=False)
