from datetime import timedelta
from decimal import Decimal
from app.repositories.repository_factory import RepositoryFactory
from app.utils.helpers import now

attempt_repository = RepositoryFactory.get_repository('attempt')


class GradingService:

    @staticmethod
    def grade(attempt):
        points = {}
        for link in attempt.quiz.quiz_questions:
            points[link.question_id] = link.points

        total = Decimal('0.00')
        for answer in attempt.answers:
            option = answer.selected_option
            if option is not None and option.is_correct:
                answer.is_correct = True
            else:
                answer.is_correct = False
            if answer.is_correct:
                total += points.get(answer.question_id, Decimal('0.00'))
        attempt.score = total

    @staticmethod
    def finalize(attempt, status, finished_at=None):
        attempt.status = status
        if finished_at is None:
            finished_at = now()
        attempt.submitted_at = finished_at
        GradingService.grade(attempt)
        attempt_repository.commit()
        return attempt

    @staticmethod
    def finalize_if_expired(attempt, grace=timedelta(0)):
        if attempt.status != 'IN_PROGRESS':
            return attempt
        if attempt.paused_at is not None:
            return attempt
        if now() + grace > attempt.deadline_at:
            if attempt.quiz.auto_submit:
                GradingService.finalize(attempt, 'AUTO_SUBMITTED', attempt.deadline_at)
            else:
                attempt.status = 'EXPIRED'
                attempt.submitted_at = attempt.deadline_at
                attempt.score = Decimal('0.00')
                attempt_repository.commit()
        return attempt

    @staticmethod
    def finalize_expired_for_student(student_id):
        for attempt in attempt_repository.in_progress_of_student(student_id):
            GradingService.finalize_if_expired(attempt)

    @staticmethod
    def finalize_all_expired():
        for attempt in attempt_repository.in_progress_all():
            GradingService.finalize_if_expired(attempt)
