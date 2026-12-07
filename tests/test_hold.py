from datetime import timedelta
from sqlalchemy import inspect, text
from app import upgrade_database
from app.extensions import db
from app.models.quiz_attempt import QuizAttempt
from app.models.student_answer import StudentAnswer
from app.utils.helpers import now
from tests.helpers import answers_for, make_quiz
from tests.test_attempts import attempt_url, begin, expire


def reload(attempt):
    db.session.expire_all()
    return db.session.get(QuizAttempt, attempt.attempt_id)


def test_hold_stops_the_timer_and_keeps_the_answers(student_client):
    quiz = make_quiz(minutes=10)
    attempt = begin(student_client, quiz)
    student_client.post(attempt_url(attempt, '/save'), data=answers_for(quiz, 1))
    deadline = attempt.deadline_at
    response = student_client.post(attempt_url(attempt, '/hold'), follow_redirects=True)
    attempt = reload(attempt)
    assert attempt.paused_at is not None and attempt.deadline_at == deadline and attempt.status == 'IN_PROGRESS'
    assert b'Quiz on hold' in response.data and b'On hold' in response.data
    assert StudentAnswer.query.count() == 3


def test_coming_back_gives_the_time_spent_away_back(student_client):
    quiz = make_quiz(minutes=10)
    attempt = begin(student_client, quiz)
    student_client.post(attempt_url(attempt, '/save'), data=answers_for(quiz, 3))
    attempt.paused_at = now() - timedelta(minutes=5)
    deadline = attempt.deadline_at
    db.session.commit()
    page = student_client.get(attempt_url(attempt))
    attempt = reload(attempt)
    assert attempt.paused_at is None
    assert abs((attempt.deadline_at - deadline) - timedelta(minutes=5)) < timedelta(seconds=3)
    assert page.data.count(b'checked') == 3
    import re
    seconds_left = int(re.search(rb'data-seconds="(\d+)"', page.data).group(1))
    assert 15 * 60 - 10 <= seconds_left <= 15 * 60


def test_a_quiz_on_hold_never_expires(student_client):
    quiz = make_quiz(minutes=10)
    attempt = begin(student_client, quiz)
    attempt.deadline_at = now() - timedelta(minutes=1)
    attempt.paused_at = now() - timedelta(minutes=2)
    db.session.commit()
    student_client.get('/quizzes/')
    student_client.get('/results/')
    assert reload(attempt).status == 'IN_PROGRESS'
    student_client.get(attempt_url(attempt))
    attempt = reload(attempt)
    assert attempt.status == 'IN_PROGRESS' and attempt.paused_at is None
    assert timedelta(seconds=50) < attempt.deadline_at - now() <= timedelta(seconds=61)


def test_start_button_resumes_the_held_quiz(student_client):
    quiz = make_quiz()
    attempt = begin(student_client, quiz)
    student_client.post(attempt_url(attempt, '/hold'))
    response = student_client.post(f'/attempt/start/{quiz.quiz_id}')
    assert response.headers['Location'].endswith(attempt_url(attempt)) and QuizAttempt.query.count() == 1


def test_hold_does_nothing_after_the_quiz_is_finished(student_client):
    quiz = make_quiz()
    attempt = begin(student_client, quiz)
    student_client.post(attempt_url(attempt, '/submit'), data=answers_for(quiz))
    student_client.post(attempt_url(attempt, '/hold'))
    assert reload(attempt).paused_at is None


def test_holding_twice_keeps_the_first_time(student_client):
    attempt = begin(student_client, make_quiz())
    student_client.post(attempt_url(attempt, '/hold'))
    first = reload(attempt).paused_at
    student_client.post(attempt_url(attempt, '/hold'))
    assert reload(attempt).paused_at == first


def test_cannot_submit_with_an_empty_question(student_client):
    quiz = make_quiz()
    attempt = begin(student_client, quiz)
    partial = dict(list(answers_for(quiz).items())[:2])
    response = student_client.post(attempt_url(attempt, '/submit'), data=partial, follow_redirects=True)
    attempt = reload(attempt)
    assert b'answer all questions' in response.data and b'1 left' in response.data
    assert attempt.status == 'IN_PROGRESS' and attempt.score is None
    assert StudentAnswer.query.count() == 2


def test_can_submit_after_answering_the_last_question(student_client):
    quiz = make_quiz()
    attempt = begin(student_client, quiz)
    full = answers_for(quiz)
    student_client.post(attempt_url(attempt, '/submit'), data=dict(list(full.items())[:2]))
    student_client.post(attempt_url(attempt, '/submit'), data=full)
    assert reload(attempt).status == 'SUBMITTED'


def test_answers_saved_earlier_count_for_the_submit(student_client):
    quiz = make_quiz()
    attempt = begin(student_client, quiz)
    student_client.post(attempt_url(attempt, '/save'), data=answers_for(quiz))
    student_client.post(attempt_url(attempt, '/submit'), data={})
    assert reload(attempt).status == 'SUBMITTED'


def test_time_over_submit_is_accepted_even_if_incomplete(student_client):
    quiz = make_quiz(auto_submit=True)
    attempt = begin(student_client, quiz)
    attempt.deadline_at = now() + timedelta(seconds=2)
    db.session.commit()
    partial = dict(list(answers_for(quiz).items())[:1])
    student_client.post(attempt_url(attempt, '/submit'), data=dict(partial, time_over='1'))
    assert reload(attempt).status == 'AUTO_SUBMITTED'


def test_time_over_flag_is_ignored_when_there_is_plenty_of_time(student_client):
    quiz = make_quiz()
    attempt = begin(student_client, quiz)
    partial = dict(list(answers_for(quiz).items())[:1])
    response = student_client.post(attempt_url(attempt, '/submit'), data=dict(partial, time_over='1'), follow_redirects=True)
    assert b'answer all questions' in response.data and reload(attempt).status == 'IN_PROGRESS'


def test_quiz_page_has_hold_button_and_blocked_submit(student_client):
    attempt = begin(student_client, make_quiz())
    page = student_client.get(attempt_url(attempt)).data
    assert b'id="hold-btn"' in page and b'id="submit-btn"' in page and b'disabled' in page


def column_names(table):
    names = []
    for column in inspect(db.engine).get_columns(table):
        names.append(column['name'])
    return names


def test_old_database_gets_the_new_column(app):
    db.session.execute(text('ALTER TABLE quiz_attempts DROP COLUMN paused_at'))
    db.session.commit()
    assert 'paused_at' not in column_names('quiz_attempts')
    upgrade_database()
    assert 'paused_at' in column_names('quiz_attempts')
