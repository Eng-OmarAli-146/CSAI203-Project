import random
from datetime import timedelta
from decimal import Decimal
from app.extensions import db
from app.models.quiz import Quiz
from app.models.quiz_attempt import QuizAttempt
from app.models.student_answer import StudentAnswer
from app.models.user import User
from app.seeds.seed_quizzes import QUIZ_PLAN
from app.utils.helpers import now


def seed_attempts():
    rng = random.Random(146)
    students = User.query.filter_by(role='STUDENT').filter(User.email != 'inactive@lms.test').all()
    ability = {}
    for student in students:
        ability[student.user_id] = rng.uniform(0.45, 0.95)

    for key, course_title, title, minutes, attempts, visibility, auto_submit, status, days_ago in QUIZ_PLAN:
        if status != 'PUBLISHED':
            continue
        quiz = Quiz.query.filter_by(title=title).first()
        opened = now() - timedelta(days=days_ago)

        for student in students:
            if not student.is_active and days_ago < 80:
                continue
            if rng.random() > 0.88:
                continue
            tries = 1
            if quiz.attempt_limit == 2 and rng.random() < 0.35:
                tries = 2

            for number in range(tries):
                chance_correct = min(0.98, ability[student.user_id] + 0.08 * number)
                started = opened + timedelta(days=rng.randint(0, 14) + number * rng.randint(1, 5),
                                             hours=rng.randint(9, 21), minutes=rng.randint(0, 59))
                deadline = started + timedelta(minutes=minutes)

                roll = rng.random()
                if quiz.auto_submit and roll < 0.08:
                    state = 'AUTO_SUBMITTED'
                elif not quiz.auto_submit and roll < 0.10:
                    state = 'EXPIRED'
                else:
                    state = 'SUBMITTED'

                links = quiz.quiz_questions
                if state == 'SUBMITTED':
                    answered = len(links)
                else:
                    answered = rng.randint(1, len(links) - 1)
                if state == 'SUBMITTED':
                    finished = started + timedelta(minutes=rng.randint(int(minutes * 0.4), minutes - 1),
                                                   seconds=rng.randint(0, 59))
                else:
                    finished = deadline

                attempt = QuizAttempt(student=student, quiz=quiz, status=state, started_at=started,
                                      deadline_at=deadline, submitted_at=finished, score=Decimal('0.00'))
                db.session.add(attempt)
                score = Decimal('0.00')
                for link in links[:answered]:
                    options = link.question.options
                    right = None
                    wrong = []
                    for option in options:
                        if option.is_correct:
                            if right is None:
                                right = option
                        else:
                            wrong.append(option)
                    if rng.random() < chance_correct:
                        chosen = right
                    else:
                        chosen = rng.choice(wrong)
                    if state == 'EXPIRED':
                        graded = None
                    else:
                        graded = chosen.is_correct
                    if graded:
                        score += link.points
                    attempt.answers.append(StudentAnswer(question_id=link.question_id,
                                                         selected_option_id=chosen.option_id,
                                                         is_correct=graded))
                attempt.score = score
    db.session.commit()
