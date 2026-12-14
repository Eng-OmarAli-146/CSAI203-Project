from app.extensions import db
from app.models.quiz_attempt import QuizAttempt
from tests.helpers import answers_for, make_quiz, second_student_client
from tests.test_attempts import attempt_url, begin, expire


def test_other_student_cannot_hold_attempt(app, student_client):
    quiz = make_quiz()
    attempt = begin(student_client, quiz)
    other = second_student_client(app)
    assert other.post(attempt_url(attempt, '/hold')).status_code == 404
    db.session.expire_all()
    assert db.session.get(QuizAttempt, attempt.attempt_id).paused_at is None


def test_expired_attempt_is_not_reported_as_held(student_client):
    quiz = make_quiz()
    attempt = begin(student_client, quiz)
    student_client.post(attempt_url(attempt, '/save'), data=answers_for(quiz))
    expire(attempt)
    response = student_client.post(attempt_url(attempt, '/hold'), follow_redirects=True)
    assert b'Quiz on hold.' not in response.data
    assert db.session.get(QuizAttempt, attempt.attempt_id).status == 'AUTO_SUBMITTED'
