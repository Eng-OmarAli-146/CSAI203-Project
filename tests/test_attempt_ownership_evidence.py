"""Selected attempt ownership checks; not exhaustive security acceptance."""
import pytest

from app.extensions import db
from app.models.quiz_attempt import QuizAttempt
from app.models.student_answer import StudentAnswer
from tests.helpers import answers_for, make_quiz, second_student_client


@pytest.mark.parametrize(('method', 'suffix'), [
    ('get', ''),
    ('post', '/save'),
    ('post', '/hold'),
    ('post', '/submit'),
])
def test_another_student_cannot_read_or_mutate_an_in_progress_attempt(app, student_client, method, suffix):
    quiz = make_quiz()
    student_client.post(f'/attempt/start/{quiz.quiz_id}')
    attempt = QuizAttempt.query.one()
    attempt_id = attempt.attempt_id
    deadline = attempt.deadline_at
    other = second_student_client(app)

    response = getattr(other, method)(f'/attempt/{attempt_id}{suffix}', data=answers_for(quiz))
    assert response.status_code == 404
    db.session.expire_all()
    attempt = db.session.get(QuizAttempt, attempt_id)
    assert attempt.status == 'IN_PROGRESS'
    assert attempt.paused_at is None
    assert attempt.deadline_at == deadline
    assert attempt.score is None
    assert StudentAnswer.query.filter_by(attempt_id=attempt_id).count() == 0


def test_invalid_mixed_answers_do_not_partially_save(student_client):
    quiz = make_quiz()
    student_client.post(f'/attempt/start/{quiz.quiz_id}')
    attempt = QuizAttempt.query.one()
    answers = answers_for(quiz)
    answers['q_999999'] = 999999

    response = student_client.post(f'/attempt/{attempt.attempt_id}/save', data=answers)
    assert response.status_code == 409
    assert response.get_json()['saved'] is False
    assert StudentAnswer.query.filter_by(attempt_id=attempt.attempt_id).count() == 0
