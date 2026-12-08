from decimal import Decimal
from app.extensions import db
from app.models.course import Course
from app.models.question import Question
from app.models.quiz import Quiz
from app.models.quiz_question import QuizQuestion
from app.seeds.seed_questions import QUIZ_QUESTIONS

QUIZ_PLAN = [
    ('se1', 'Introduction to Software Engineering', 'Quiz 1: Requirements Basics', 15, 2, 'AFTER_SUBMISSION', True, 'PUBLISHED', 120),
    ('se2', 'Introduction to Software Engineering', 'Quiz 2: MVC and Design', 15, 1, 'AFTER_SUBMISSION', True, 'PUBLISHED', 90),
    ('oop1', 'Object-Oriented Programming', 'Quiz 1: Classes and Objects', 12, 2, 'AFTER_SUBMISSION', True, 'PUBLISHED', 105),
    ('oop2', 'Object-Oriented Programming', 'Quiz 2: Inheritance and Polymorphism', 15, 1, 'ADMIN_RELEASE', True, 'PUBLISHED', 70),
    ('ds1', 'Data Structures', 'Quiz 1: Arrays and Linked Lists', 15, 2, 'AFTER_SUBMISSION', True, 'PUBLISHED', 80),
    ('ds2', 'Data Structures', 'Quiz 2: Stacks and Queues', 10, 1, 'AFTER_SUBMISSION', False, 'PUBLISHED', 45),
    ('db1', 'Database Systems', 'Quiz 1: SQL Basics', 20, 2, 'AFTER_SUBMISSION', True, 'PUBLISHED', 60),
    ('db2', 'Database Systems', 'Quiz 2: Normalization (draft)', 15, 1, 'ADMIN_RELEASE', True, 'DRAFT', 0),
    ('dm1', 'Discrete Mathematics', 'Quiz 1: Logic and Sets', 15, 1, 'ADMIN_RELEASE', True, 'PUBLISHED', 30),
]


def seed_quizzes():
    for key, course_title, title, minutes, attempts, visibility, auto_submit, status, days_ago in QUIZ_PLAN:
        course = Course.query.filter_by(title=course_title).first()
        quiz = Quiz(course=course, title=title, time_limit_min=minutes, attempt_limit=attempts,
                    result_visibility=visibility, auto_submit=auto_submit, status=status)
        db.session.add(quiz)
        for position, item in enumerate(QUIZ_QUESTIONS[key], start=1):
            question = Question.query.filter_by(question_text=item[1]).first()
            quiz.quiz_questions.append(QuizQuestion(question=question, display_order=position,
                                                    points=Decimal('2.00')))
    db.session.commit()
