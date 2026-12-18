import math
from datetime import timedelta
from app.models.quiz_attempt import QuizAttempt
from app.models.student_answer import StudentAnswer
from app.repositories.repository_factory import RepositoryFactory
from app.services.grading_service import GradingService
from app.services.question_service import QuestionService
from app.services.quiz_service import QuizService
from app.utils.errors import NotFoundError, ValidationError
from app.utils.helpers import now

attempt_repository = RepositoryFactory.get_repository('attempt')
quiz_repository = RepositoryFactory.get_repository('quiz')


def percent(attempt):
    total = attempt.quiz.total_points
    if not total:
        return 0.0
    return float(attempt.score or 0) / float(total) * 100


class AttemptService:

    @staticmethod
    def remaining_seconds(attempt):
        if attempt.paused_at:
            reference = attempt.paused_at
        else:
            reference = now()
        seconds = int((attempt.deadline_at - reference).total_seconds())
        return max(seconds, 0)

    @staticmethod
    def hold(attempt):
        if attempt.status == 'IN_PROGRESS' and attempt.paused_at is None:
            attempt.paused_at = now()
            attempt_repository.commit()
        return attempt

    @staticmethod
    def resume_if_paused(attempt):
        if attempt.status == 'IN_PROGRESS' and attempt.paused_at is not None:
            attempt.deadline_at += now() - attempt.paused_at
            attempt.paused_at = None
            attempt_repository.commit()
        return attempt

    @staticmethod
    def unanswered_count(attempt):
        answered = []
        for answer in attempt.answers:
            if answer.selected_option_id is not None:
                answered.append(answer.question_id)
        count = 0
        for link in attempt.quiz.quiz_questions:
            if link.question_id not in answered:
                count = count + 1
        return count

    @staticmethod
    def available_quizzes(student, search=None, course_id=None, state=None):
        GradingService.finalize_expired_for_student(student.user_id)
        state_filter = state if state in ('AVAILABLE', 'IN_PROGRESS', 'COMPLETED') else None
        rows = []
        for quiz in quiz_repository.list_published_active(search, course_id):
            used = attempt_repository.count_for_student_quiz(student.user_id, quiz.quiz_id)
            running = attempt_repository.in_progress(student.user_id, quiz.quiz_id)
            on_hold = False
            remaining = None
            if running:
                on_hold = bool(running.paused_at)
                remaining = AttemptService.remaining_seconds(running)
            left = max(quiz.attempt_limit - used, 0)
            quiz_state = 'IN_PROGRESS' if running else ('AVAILABLE' if left > 0 else 'COMPLETED')
            if state_filter and quiz_state != state_filter:
                continue
            rows.append({
                'quiz': quiz,
                'used': used,
                'left': left,
                'running': running,
                'on_hold': on_hold,
                'remaining': remaining,
                'state': quiz_state,
            })
        return rows

    @staticmethod
    def start_quiz(student, quiz_id):
        quiz = QuizService.get_quiz(quiz_id)
        if quiz.status != 'PUBLISHED' or quiz.course.status != 'ACTIVE':
            raise NotFoundError('This quiz is not available.')
        GradingService.finalize_expired_for_student(student.user_id)

        # Serialize concurrent starts before checking for a running attempt or the limit.
        if not attempt_repository.lock_quiz_for_start(quiz_id):
            raise NotFoundError('This quiz is not available.')
        quiz_repository.refresh_for_start(quiz)
        if quiz.status != 'PUBLISHED' or quiz.course.status != 'ACTIVE':
            raise NotFoundError('This quiz is not available.')
        running = attempt_repository.in_progress(student.user_id, quiz_id)
        if running is not None:
            return running
        if attempt_repository.count_for_student_quiz(student.user_id, quiz_id) >= quiz.attempt_limit:
            raise ValidationError('You have used all your attempts for this quiz.')
        if not quiz.quiz_questions:
            raise ValidationError('This quiz has no questions yet.')

        started = now()
        deadline = started + timedelta(minutes=quiz.time_limit_min)
        attempt = QuizAttempt(student_id=student.user_id, quiz_id=quiz_id, status='IN_PROGRESS',
                              started_at=started, deadline_at=deadline)
        attempt_repository.add(attempt)
        attempt_repository.commit()
        return attempt

    @staticmethod
    def get_attempt(attempt_id, student):
        attempt = attempt_repository.get(attempt_id)
        if attempt is None or attempt.student_id != student.user_id:
            raise NotFoundError('Attempt not found.')
        return GradingService.finalize_if_expired(attempt)

    @staticmethod
    def attempt_page(attempt):
        saved = {}
        for answer in attempt.answers:
            saved[answer.question_id] = answer.selected_option_id

        questions = []
        number = 1
        for link in attempt.quiz.quiz_questions:
            data = QuestionService.get_question_for_student(link.question_id)
            data['number'] = number
            data['points'] = float(link.points)
            data['selected'] = saved.get(link.question_id)
            questions.append(data)
            number = number + 1

        seconds = (attempt.deadline_at - now()).total_seconds()
        seconds_left = math.ceil(max(seconds, 0))
        return questions, seconds_left

    @staticmethod
    def save_answers(attempt, answers):
        if attempt.status != 'IN_PROGRESS':
            raise ValidationError('This attempt is already finished.')
        AttemptService.resume_if_paused(attempt)

        options_of = {}
        for link in attempt.quiz.quiz_questions:
            option_ids = []
            for option in link.question.options:
                option_ids.append(option.option_id)
            options_of[link.question_id] = option_ids

        for question_id, option_id in answers.items():
            if question_id not in options_of or option_id not in options_of[question_id]:
                raise ValidationError('Invalid answer.')

        for question_id, option_id in answers.items():
            answer = attempt_repository.get_answer(attempt.attempt_id, question_id)
            if answer is None:
                answer = StudentAnswer(attempt_id=attempt.attempt_id, question_id=question_id)
                attempt_repository.add(answer)
            answer.selected_option_id = option_id
            answer.is_correct = None
        attempt_repository.commit()

    @staticmethod
    def submit(attempt_id, student, answers, time_over=False):
        attempt = AttemptService.get_attempt(attempt_id, student)
        if attempt.status != 'IN_PROGRESS':
            return attempt
        if time_over:
            GradingService.finalize_if_expired(attempt, grace=timedelta(seconds=5))
            if attempt.status != 'IN_PROGRESS':
                return attempt
        AttemptService.save_answers(attempt, answers)
        missing = AttemptService.unanswered_count(attempt)
        if missing:
            raise ValidationError('Please answer all questions before you submit (' + str(missing)
                                  + ' left). You can hold the quiz and come back later.')
        GradingService.finalize(attempt, 'SUBMITTED')
        return attempt

    @staticmethod
    def results_for_student(student, search=None, status=None):
        GradingService.finalize_expired_for_student(student.user_id)
        rows = []
        for attempt in attempt_repository.list_finalized_for_student(student.user_id, search, status):
            visible = attempt.quiz.result_visibility == 'AFTER_SUBMISSION'
            rows.append({'attempt': attempt, 'visible': visible})
        return rows

    @staticmethod
    def result_detail(attempt_id, student):
        attempt = AttemptService.get_attempt(attempt_id, student)
        if attempt.status == 'IN_PROGRESS':
            raise NotFoundError('Attempt not found.')
        if attempt.quiz.result_visibility != 'AFTER_SUBMISSION':
            return attempt, None

        saved = {}
        for answer in attempt.answers:
            saved[answer.question_id] = answer

        rows = []
        for link in attempt.quiz.quiz_questions:
            answer = saved.get(link.question_id)

            correct = ''
            for option in link.question.options:
                if option.is_correct:
                    correct = option.option_text
                    break

            chosen = None
            if answer and answer.selected_option:
                chosen = answer.selected_option.option_text

            is_correct = False
            if answer and answer.is_correct:
                is_correct = True

            rows.append({'question': link.question.question_text, 'points': link.points,
                         'chosen': chosen, 'is_correct': is_correct, 'correct': correct})
        return attempt, rows

    @staticmethod
    def results_for_admin(quiz_id=None, search=None, status=None):
        GradingService.finalize_all_expired()
        return attempt_repository.list_finalized(quiz_id, search, status)

    @staticmethod
    def quiz_statistics():
        quizzes = QuizService.list_quizzes()
        quizzes.reverse()
        rows = []
        for quiz in quizzes:
            graded = []
            for attempt in quiz.attempts:
                if attempt.status in ('SUBMITTED', 'AUTO_SUBMITTED'):
                    graded.append(attempt)
            marks = []
            for attempt in graded:
                marks.append(percent(attempt))

            average = None
            best = None
            worst = None
            if marks:
                average = sum(marks) / len(marks)
                best = max(marks)
                worst = min(marks)
            rows.append({'quiz': quiz, 'attempts': len(quiz.attempts), 'graded': len(graded),
                         'average': average, 'best': best, 'worst': worst})
        return rows
