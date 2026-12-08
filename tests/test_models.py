from decimal import Decimal

from app.extensions import db
from app.models.chapter import Chapter
from app.models.course import Course
from app.models.question import Question
from app.models.question_option import QuestionOption
from app.models.quiz import Quiz
from app.models.quiz_question import QuizQuestion
from app.models.user import User


def test_user_model_creation_and_get_id(app):
    user = User(name='Model User', email='model.user@test.com', role='STUDENT',
                password_hash='hashed-password')
    db.session.add(user)
    db.session.commit()

    assert user.user_id is not None
    assert user.get_id() == str(user.user_id)
    assert user.is_active is True


def test_course_and_chapter_relationship(app):
    course = Course(title='Model Course', status='ACTIVE')
    chapter = Chapter(title='Model Chapter', display_order=1, course=course)
    db.session.add(course)
    db.session.commit()

    assert course.chapters == [chapter]
    assert chapter.course == course


def test_question_options_relationship(app):
    question = Question(question_text='Model question?', question_type='MCQ', points=Decimal('2.00'))
    question.options = [
        QuestionOption(option_text='Correct', is_correct=True),
        QuestionOption(option_text='Wrong', is_correct=False),
    ]
    db.session.add(question)
    db.session.commit()

    assert len(question.options) == 2
    assert question.options[0].question == question
    assert question.options[0].is_correct is True
    assert question.options[1].is_correct is False


def test_quiz_total_points_uses_question_links(app):
    course = Course(title='Quiz Model Course', status='ACTIVE')
    first = Question(question_text='First?', question_type='MCQ', points=1)
    second = Question(question_text='Second?', question_type='TRUE_FALSE', points=1)
    quiz = Quiz(course=course, title='Model Quiz', time_limit_min=10, attempt_limit=1, status='DRAFT')
    quiz.quiz_questions = [
        QuizQuestion(question=first, display_order=1, points=Decimal('2.50')),
        QuizQuestion(question=second, display_order=2, points=Decimal('1.50')),
    ]
    db.session.add(quiz)
    db.session.commit()

    assert quiz.total_points == Decimal('4.00')
