from app import create_app
from app.models import (User, Course, Chapter, Topic, LearningResource, Question, QuestionOption,
                        Quiz, QuizQuestion, QuizAttempt, StudentAnswer, Announcement)


def percent(attempt):
    total = 0
    for link in attempt.quiz.quiz_questions:
        total = total + link.points
    return float(attempt.score) / float(total) * 100


def graded_only(attempts):
    result = []
    for attempt in attempts:
        if attempt.status in ('SUBMITTED', 'AUTO_SUBMITTED'):
            result.append(attempt)
    return result


def by_average(row):
    return row[0]


app = create_app()
with app.app_context():
    print('ROWS IN EACH TABLE')
    for model in (User, Course, Chapter, Topic, LearningResource, Question, QuestionOption,
                  Quiz, QuizQuestion, QuizAttempt, StudentAnswer, Announcement):
        print(f'  {model.__tablename__:<18}{model.query.count()}')

    print('\nCOURSES')
    for course in Course.query.order_by(Course.course_id):
        print(f'  {course.title:<40}{course.status:<9}{len(course.chapters)} chapters, {len(course.quizzes)} quiz(zes)')

    print('\nQUIZZES AND RESULTS (graded attempts only)')
    print(f'  {"quiz":<42}{"status":<11}{"attempts":>8}{"avg %":>8}{"best %":>8}{"worst %":>9}')
    for quiz in Quiz.query.order_by(Quiz.quiz_id):
        graded = graded_only(quiz.attempts)
        if graded:
            marks = []
            for attempt in graded:
                marks.append(percent(attempt))
            print(f'  {quiz.title:<42}{quiz.status:<11}{len(quiz.attempts):>8}{sum(marks) / len(marks):>8.1f}{max(marks):>8.1f}{min(marks):>9.1f}')
        else:
            print(f'  {quiz.title:<42}{quiz.status:<11}{len(quiz.attempts):>8}{"-":>8}{"-":>8}{"-":>9}')

    print('\nSTUDENTS BY AVERAGE SCORE')
    rows = []
    for student in User.query.filter_by(role='STUDENT'):
        graded = graded_only(QuizAttempt.query.filter_by(student_id=student.user_id))
        if graded:
            total = 0
            for attempt in graded:
                total = total + percent(attempt)
            rows.append((total / len(graded), student, len(graded)))
    rows.sort(key=by_average, reverse=True)
    for average, student, count in rows:
        flag = ''
        if not student.is_active:
            flag = '  (deactivated account)'
        print(f'  {student.name:<22}{average:>6.1f} %   {count} attempt(s){flag}')
