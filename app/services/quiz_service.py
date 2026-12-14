from decimal import Decimal, InvalidOperation
from app.models.quiz import Quiz
from app.models.quiz_question import QuizQuestion
from app.repositories.repository_factory import RepositoryFactory
from app.services.course_service import CourseService
from app.utils.errors import NotFoundError, ValidationError

VISIBILITY = ('AFTER_SUBMISSION', 'ADMIN_RELEASE')
STATUSES = ('DRAFT', 'PUBLISHED')
quiz_repository = RepositoryFactory.get_repository('quiz')
question_repository = RepositoryFactory.get_repository('question')


def _whole_number(value, label):
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValidationError(label + ' must be a whole number.')
    if number < 1:
        raise ValidationError(label + ' must be 1 or more.')
    return number


def _points(value):
    try:
        points = Decimal(str(value).strip())
    except InvalidOperation:
        raise ValidationError('Points must be a number.')
    if not points.is_finite() or points <= 0 or points > 999:
        raise ValidationError('Points must be greater than 0 and at most 999.')
    return points.quantize(Decimal('0.01'))


class QuizService:

    @staticmethod
    def list_quizzes():
        return quiz_repository.list_all()

    @staticmethod
    def get_quiz(quiz_id):
        quiz = quiz_repository.get(quiz_id)
        if quiz is None:
            raise NotFoundError('Quiz not found.')
        return quiz

    @staticmethod
    def _read_rows(rows):
        chosen = {}
        for row in rows:
            try:
                question_id = int(row['question_id'])
            except (TypeError, ValueError):
                raise ValidationError('Invalid question selected.')
            question = question_repository.get(question_id)
            if question is None:
                raise ValidationError('A selected question does not exist.')
            points = _points(row.get('points') or question.points)
            order = _whole_number(row.get('order') or 9999, 'Question order')
            chosen[question_id] = (order, question_id, points)

        items = list(chosen.values())
        items.sort()
        result = []
        for order, question_id, points in items:
            result.append((question_id, points))
        return result

    @staticmethod
    def save_quiz(quiz_id, course_id, title, time_limit, attempt_limit, visibility, auto_submit, status, rows):
        title = (title or '').strip()
        if not title:
            raise ValidationError('Quiz title is required.')
        if len(title) > 150:
            raise ValidationError('Quiz title must be 150 characters or fewer.')
        try:
            course = CourseService.get_course(int(course_id))
        except (TypeError, ValueError, NotFoundError):
            raise ValidationError('Please choose a course.')
        time_limit = _whole_number(time_limit, 'Time limit')
        attempt_limit = _whole_number(attempt_limit, 'Attempt limit')
        if visibility not in VISIBILITY:
            raise ValidationError('Please choose when results are shown.')
        if status not in STATUSES:
            raise ValidationError('Status must be DRAFT or PUBLISHED.')

        quiz = None
        if quiz_id:
            if not quiz_repository.lock_for_edit(quiz_id):
                raise NotFoundError('Quiz not found.')
            quiz = QuizService.get_quiz(quiz_id)
            quiz_repository.refresh(quiz)

        locked = False
        if quiz is not None and len(quiz.attempts) > 0:
            locked = True

        if locked:
            chosen = []
            question_count = len(quiz.quiz_questions)
        else:
            chosen = QuizService._read_rows(rows)
            question_count = len(chosen)
        if status == 'PUBLISHED' and question_count == 0:
            raise ValidationError('A quiz needs at least one question before it can be published.')

        if quiz is None:
            quiz = Quiz()
        quiz.course_id = course.course_id
        quiz.title = title
        quiz.time_limit_min = time_limit
        quiz.attempt_limit = attempt_limit
        quiz.result_visibility = visibility
        quiz.auto_submit = bool(auto_submit)
        quiz.status = status
        quiz_repository.add(quiz)

        if not locked:
            current = {}
            for link in quiz.quiz_questions:
                current[link.question_id] = link
            keep = []
            for question_id, points in chosen:
                keep.append(question_id)

            for question_id in list(current.keys()):
                if question_id not in keep:
                    quiz.quiz_questions.remove(current[question_id])

            position = 1
            for question_id, points in chosen:
                link = current.get(question_id)
                if link is not None:
                    link.display_order = position
                    link.points = points
                else:
                    new_link = QuizQuestion(question_id=question_id, display_order=position, points=points)
                    quiz.quiz_questions.append(new_link)
                position = position + 1
        quiz_repository.commit()
        return quiz

    @staticmethod
    def set_status(quiz_id, status):
        quiz = QuizService.get_quiz(quiz_id)
        if status == 'PUBLISHED' and not quiz.quiz_questions:
            raise ValidationError('A quiz needs at least one question before it can be published.')
        quiz.status = status
        quiz_repository.commit()
        return quiz

    @staticmethod
    def release_results(quiz_id):
        quiz = QuizService.get_quiz(quiz_id)
        quiz.result_visibility = 'AFTER_SUBMISSION'
        quiz_repository.commit()
        return quiz

    @staticmethod
    def delete_quiz(quiz_id):
        if not quiz_repository.lock_for_edit(quiz_id):
            raise NotFoundError('Quiz not found.')
        quiz = QuizService.get_quiz(quiz_id)
        quiz_repository.refresh(quiz)
        if quiz.attempts:
            raise ValidationError('This quiz has attempts. Set it to DRAFT instead of deleting it.')
        quiz_repository.delete(quiz)
        quiz_repository.commit()
