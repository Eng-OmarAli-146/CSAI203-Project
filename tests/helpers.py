from decimal import Decimal
from werkzeug.security import generate_password_hash
from app.extensions import db
from app.models.quiz import Quiz
from app.models.quiz_question import QuizQuestion
from app.models.user import User
from app.services.question_service import QuestionService
from tests.conftest import log_in
from tests.test_courses import make_course


def make_quiz(status='PUBLISHED', attempts=2, minutes=10, auto_submit=True, visibility='AFTER_SUBMISSION', course=None):
    course = course or make_course('Quiz course')
    questions = [
        QuestionService.save_mcq(None, 'Capital of France?', '2', ['Paris', 'Rome', 'Madrid'], '0'),
        QuestionService.save_mcq(None, 'What is 2 + 2?', '2', ['3', '4'], '1'),
        QuestionService.save_true_false(None, 'The sun is cold.', '2', 'False'),
    ]
    quiz = Quiz(course_id=course.course_id, title='Test Quiz', time_limit_min=minutes, attempt_limit=attempts,
                result_visibility=visibility, auto_submit=auto_submit, status=status)
    for position, question in enumerate(questions, start=1):
        quiz.quiz_questions.append(QuizQuestion(question_id=question.question_id, display_order=position,
                                                points=Decimal('2.00')))
    db.session.add(quiz)
    db.session.commit()
    return quiz


def answers_for(quiz, correct_count=3):
    data = {}
    for index, link in enumerate(quiz.quiz_questions):
        right = None
        wrong = None
        for option in link.question.options:
            if option.is_correct and right is None:
                right = option
            if not option.is_correct and wrong is None:
                wrong = option
        if index < correct_count:
            data['q_%d' % link.question_id] = right.option_id
        else:
            data['q_%d' % link.question_id] = wrong.option_id
    return data


def second_student_client(app):
    db.session.add(User(name='Other Student', email='other@test.com', role='STUDENT',
                        password_hash=generate_password_hash('Student@1234')))
    db.session.commit()
    client = app.test_client()
    log_in(client, ('other@test.com', 'Student@1234'))
    return client


def student_id():
    return User.query.filter_by(email='student@test.com').first().user_id
