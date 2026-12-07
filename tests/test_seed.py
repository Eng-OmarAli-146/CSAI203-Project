from app.models.course import Course
from app.models.quiz_attempt import QuizAttempt
from app.models.user import User
from seed import seed_if_empty


def test_seed_adds_data_once_and_keeps_existing_accounts(app):
    assert seed_if_empty() is True
    assert Course.query.count() == 6 and QuizAttempt.query.count() > 100
    assert User.query.filter_by(email='admin@test.com').count() == 1
    assert User.query.filter_by(email='admin@lms.test').count() == 1
    assert seed_if_empty() is False
    assert Course.query.count() == 6
