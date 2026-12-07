from app.extensions import db
from app.models.quiz import Quiz
from app.models.quiz_attempt import QuizAttempt
from tests.helpers import answers_for, make_quiz, second_student_client


def finish(client, quiz, correct=2):
    client.post(f'/attempt/start/{quiz.quiz_id}')
    attempt = QuizAttempt.query.order_by(QuizAttempt.attempt_id.desc()).first()
    client.post(f'/attempt/{attempt.attempt_id}/submit', data=answers_for(quiz, correct))
    return attempt


def test_student_sees_score_and_details_after_submission(student_client):
    quiz = make_quiz()
    attempt = finish(student_client, quiz, 2)
    page = student_client.get('/results/').data
    assert b'4.00 / 6.00' in page and b'67%' in page
    detail = student_client.get(f'/results/{attempt.attempt_id}').data
    assert b'(correct)' in detail and b'(wrong)' in detail and b'Correct answer:' in detail


def test_hidden_result_is_stored_but_not_shown(student_client):
    quiz = make_quiz(visibility='ADMIN_RELEASE')
    attempt = finish(student_client, quiz, 3)
    assert float(db.session.get(QuizAttempt, attempt.attempt_id).score) == 6.0
    assert b'Hidden until' in student_client.get('/results/').data
    assert b'6.00' not in student_client.get('/results/').data
    detail = student_client.get(f'/results/{attempt.attempt_id}').data
    assert b'hidden until the Admin releases' in detail and b'Correct answer' not in detail


def test_admin_release_shows_the_results(admin_client, student_client):
    quiz = make_quiz(visibility='ADMIN_RELEASE')
    finish(student_client, quiz, 3)
    admin_client.post(f'/results/quiz/{quiz.quiz_id}/release')
    assert db.session.get(Quiz, quiz.quiz_id).result_visibility == 'AFTER_SUBMISSION'
    assert b'6.00 / 6.00' in student_client.get('/results/').data


def test_student_cannot_see_other_students_results(app, student_client):
    attempt = finish(student_client, make_quiz())
    other = second_student_client(app)
    assert other.get(f'/results/{attempt.attempt_id}').status_code == 404
    assert b'You have no results yet.' in other.get('/results/').data


def test_student_cannot_release_results(student_client):
    quiz = make_quiz(visibility='ADMIN_RELEASE')
    assert student_client.post(f'/results/quiz/{quiz.quiz_id}/release').status_code == 403
    assert db.session.get(Quiz, quiz.quiz_id).result_visibility == 'ADMIN_RELEASE'


def test_running_attempt_is_not_a_result(student_client):
    quiz = make_quiz()
    student_client.post(f'/attempt/start/{quiz.quiz_id}')
    attempt = QuizAttempt.query.first()
    assert student_client.get(f'/results/{attempt.attempt_id}').status_code == 404
    assert b'You have no results yet.' in student_client.get('/results/').data


def test_admin_sees_all_results_even_hidden_ones(admin_client, student_client):
    quiz = make_quiz(visibility='ADMIN_RELEASE')
    finish(student_client, quiz, 2)
    page = admin_client.get('/results/').data
    assert b'Student' in page and b'4.00 / 6.00' in page and b'Release results' in page


def test_admin_results_filter_and_statistics(admin_client, student_client):
    quiz = make_quiz()
    finish(student_client, quiz, 3)
    other_quiz = make_quiz()
    other_quiz.title = 'Other Quiz'
    db.session.commit()
    finish(student_client, other_quiz, 0)
    page = admin_client.get(f'/results/?quiz_id={other_quiz.quiz_id}').data.decode()
    attempts_table = page.split('</form>')[-1]
    assert 'Other Quiz' in attempts_table and 'Test Quiz' not in attempts_table
    assert '100.0 %' in page and '0.0 %' in page
