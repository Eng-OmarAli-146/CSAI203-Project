from datetime import timedelta
from app.extensions import db
from app.models.quiz_attempt import QuizAttempt
from app.models.student_answer import StudentAnswer
from app.utils.helpers import now
from tests.helpers import answers_for, make_quiz, second_student_client, student_id
from tests.test_courses import make_course


def start(client, quiz):
    return client.post(f'/attempt/start/{quiz.quiz_id}')


def attempt_url(attempt, action=''):
    return f'/attempt/{attempt.attempt_id}{action}'


def begin(client, quiz):
    start(client, quiz)
    return QuizAttempt.query.order_by(QuizAttempt.attempt_id.desc()).first()


def expire(attempt):
    attempt.deadline_at = now() - timedelta(minutes=1)
    db.session.commit()


def test_start_creates_attempt_with_server_deadline(student_client):
    quiz = make_quiz(minutes=10)
    response = start(student_client, quiz)
    attempt = QuizAttempt.query.first()
    assert response.status_code == 302 and attempt.status == 'IN_PROGRESS'
    assert attempt.deadline_at - attempt.started_at == timedelta(minutes=10)


def test_quiz_page_never_contains_the_answer_key(student_client):
    quiz = make_quiz()
    attempt = begin(student_client, quiz)
    page = student_client.get(attempt_url(attempt))
    assert page.status_code == 200 and b'Capital of France?' in page.data
    assert b'is_correct' not in page.data and b'Question 3' in page.data


def test_starting_again_resumes_the_running_attempt(student_client):
    quiz = make_quiz()
    start(student_client, quiz)
    start(student_client, quiz)
    assert QuizAttempt.query.count() == 1


def test_attempt_limit_is_enforced(student_client):
    quiz = make_quiz(attempts=2)
    for _ in range(2):
        attempt = begin(student_client, quiz)
        student_client.post(attempt_url(attempt, '/submit'), data=answers_for(quiz))
    response = student_client.post(f'/attempt/start/{quiz.quiz_id}', follow_redirects=True)
    assert b'used all your attempts' in response.data and QuizAttempt.query.count() == 2


def test_draft_or_closed_course_quiz_cannot_be_started(student_client):
    assert start(student_client, make_quiz(status='DRAFT')).status_code == 404
    assert start(student_client, make_quiz(course=make_course('Off', 'INACTIVE'))).status_code == 404
    assert QuizAttempt.query.count() == 0


def test_autosave_keeps_answers_and_page_shows_them(student_client):
    quiz = make_quiz()
    attempt = begin(student_client, quiz)
    answers = answers_for(quiz, 1)
    assert student_client.post(attempt_url(attempt, '/save'), data=answers).get_json() == {'saved': True}
    assert StudentAnswer.query.count() == 3
    assert student_client.get(attempt_url(attempt)).data.count(b'checked') == 3


def test_answer_from_another_question_is_rejected(student_client):
    quiz = make_quiz()
    attempt = begin(student_client, quiz)
    first, second = quiz.quiz_questions[0], quiz.quiz_questions[1]
    bad = {'q_%d' % first.question_id: second.question.options[0].option_id}
    response = student_client.post(attempt_url(attempt, '/save'), data=bad)
    assert response.status_code == 409 and StudentAnswer.query.count() == 0


def test_submit_saves_and_grades(student_client):
    quiz = make_quiz()
    attempt = begin(student_client, quiz)
    student_client.post(attempt_url(attempt, '/submit'), data=answers_for(quiz, 2))
    attempt = db.session.get(QuizAttempt, attempt.attempt_id)
    assert attempt.status == 'SUBMITTED' and float(attempt.score) == 4.0 and attempt.submitted_at is not None
    results = []
    for answer in attempt.answers:
        results.append(answer.is_correct)
    results.sort()
    assert results == [False, True, True]


def test_browser_cannot_send_correctness_or_score(student_client):
    quiz = make_quiz()
    attempt = begin(student_client, quiz)
    data = answers_for(quiz, 0)
    data.update({'score': '6', 'is_correct': 'True', 'status': 'SUBMITTED'})
    student_client.post(attempt_url(attempt, '/submit'), data=data)
    assert float(db.session.get(QuizAttempt, attempt.attempt_id).score) == 0.0


def test_same_attempt_gives_the_same_score_and_double_submit_changes_nothing(student_client):
    quiz = make_quiz()
    attempt = begin(student_client, quiz)
    student_client.post(attempt_url(attempt, '/submit'), data=answers_for(quiz, 3))
    student_client.post(attempt_url(attempt, '/submit'), data=answers_for(quiz, 0))
    assert float(db.session.get(QuizAttempt, attempt.attempt_id).score) == 6.0


def test_other_students_cannot_touch_my_attempt(app, student_client):
    quiz = make_quiz()
    attempt = begin(student_client, quiz)
    other = second_student_client(app)
    assert other.get(attempt_url(attempt)).status_code == 404
    assert other.post(attempt_url(attempt, '/save'), data=answers_for(quiz)).status_code == 404
    assert other.post(attempt_url(attempt, '/submit'), data=answers_for(quiz)).status_code == 404
    assert db.session.get(QuizAttempt, attempt.attempt_id).status == 'IN_PROGRESS'


def test_admin_cannot_take_quizzes(admin_client):
    assert admin_client.post(f'/attempt/start/{make_quiz().quiz_id}').status_code == 403


def test_timeout_with_auto_submit_grades_the_saved_answers(student_client):
    quiz = make_quiz(auto_submit=True)
    attempt = begin(student_client, quiz)
    student_client.post(attempt_url(attempt, '/save'), data=answers_for(quiz, 3))
    expire(attempt)
    student_client.get(attempt_url(attempt))
    attempt = db.session.get(QuizAttempt, attempt.attempt_id)
    assert attempt.status == 'AUTO_SUBMITTED' and float(attempt.score) == 6.0
    assert attempt.submitted_at == attempt.deadline_at


def test_timeout_without_auto_submit_is_expired_with_score_zero(student_client):
    quiz = make_quiz(auto_submit=False)
    attempt = begin(student_client, quiz)
    student_client.post(attempt_url(attempt, '/save'), data=answers_for(quiz, 3))
    expire(attempt)
    student_client.get('/quizzes/')
    attempt = db.session.get(QuizAttempt, attempt.attempt_id)
    assert attempt.status == 'EXPIRED' and float(attempt.score) == 0.0


def test_empty_attempt_is_auto_submitted_with_zero(student_client):
    attempt = begin(student_client, make_quiz())
    expire(attempt)
    student_client.get('/results/')
    attempt = db.session.get(QuizAttempt, attempt.attempt_id)
    assert attempt.status == 'AUTO_SUBMITTED' and float(attempt.score) == 0.0


def test_late_submit_only_counts_saved_answers(student_client):
    quiz = make_quiz()
    attempt = begin(student_client, quiz)
    student_client.post(attempt_url(attempt, '/save'), data=answers_for(quiz, 1))
    expire(attempt)
    student_client.post(attempt_url(attempt, '/submit'), data=answers_for(quiz, 3))
    attempt = db.session.get(QuizAttempt, attempt.attempt_id)
    assert attempt.status == 'AUTO_SUBMITTED' and float(attempt.score) == 2.0


def test_finished_attempt_does_not_accept_answers(student_client):
    quiz = make_quiz()
    attempt = begin(student_client, quiz)
    expire(attempt)
    response = student_client.post(attempt_url(attempt, '/save'), data=answers_for(quiz))
    assert response.status_code == 409 and StudentAnswer.query.count() == 0


def test_expired_attempt_frees_the_attempt_for_the_limit(student_client):
    quiz = make_quiz(attempts=1)
    attempt = begin(student_client, quiz)
    expire(attempt)
    response = student_client.post(f'/attempt/start/{quiz.quiz_id}', follow_redirects=True)
    assert b'used all your attempts' in response.data
