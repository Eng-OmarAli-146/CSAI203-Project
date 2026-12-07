from app.models.user_session import UserSession
from tests.conftest import ADMIN, STUDENT, INACTIVE, log_in

ADMIN_ROUTES = ['/admin/', '/admin/users', '/admin/users/new', '/admin/courses', '/admin/courses/new',
                '/admin/questions', '/admin/questions/new?type=MCQ', '/quizzes/new', '/announcements/new']
STUDENT_ROUTES = ['/student/', '/student/courses']


def test_admin_login_goes_to_admin_home(client):
    response = log_in(client, ADMIN)
    assert b'Admin Dashboard' in response.data


def test_student_login_goes_to_student_home(client):
    response = log_in(client, STUDENT)
    assert b'Welcome, Student' in response.data


def test_wrong_password_gives_generic_message_and_no_session(client):
    response = log_in(client, (ADMIN[0], 'wrong-password'))
    assert b'Invalid email or password.' in response.data
    assert UserSession.query.count() == 0


def test_unknown_email_gives_generic_message_and_no_session(client):
    response = log_in(client, ('nobody@test.com', 'Admin@1234'))
    assert b'Invalid email or password.' in response.data
    assert UserSession.query.count() == 0


def test_inactive_account_gives_generic_message_and_no_session(client):
    response = log_in(client, (INACTIVE[0], INACTIVE[1]))
    assert b'Invalid email or password.' in response.data
    assert UserSession.query.count() == 0


def test_successful_login_creates_session_row(client):
    log_in(client, ADMIN)
    assert UserSession.query.count() == 1


def test_logout_ends_session(client):
    log_in(client, ADMIN)
    client.post('/auth/logout')
    assert UserSession.query.count() == 0
    assert client.get('/admin/').status_code == 302


def test_deleted_session_row_blocks_the_old_cookie(admin_client):
    UserSession.query.delete()
    from app.extensions import db
    db.session.commit()
    assert admin_client.get('/admin/').status_code == 302


def test_student_cannot_open_admin_pages(student_client):
    for url in ADMIN_ROUTES:
        assert student_client.get(url).status_code == 403, url


def test_anonymous_user_is_sent_to_login(client):
    for url in ADMIN_ROUTES + STUDENT_ROUTES:
        response = client.get(url)
        assert response.status_code == 302, url
        assert '/auth/login' in response.headers['Location'], url


def test_admin_cannot_open_student_pages(admin_client):
    for url in STUDENT_ROUTES:
        assert admin_client.get(url).status_code == 403, url


def sign_up(client, **overrides):
    data = {'name': 'New User', 'email': 'new@test.com', 'password': 'Password1',
            'confirm_password': 'Password1', 'account_type': 'student'}
    data.update(overrides)
    return client.post('/auth/register', data=data, follow_redirects=True)


def test_student_sign_up_then_login(client):
    from app.models.user import User
    assert b'You can log in now.' in sign_up(client).data
    user = User.query.filter_by(email='new@test.com').first()
    assert user.role == 'STUDENT' and user.password_hash != 'Password1'
    assert b'Welcome, New User' in log_in(client, ('new@test.com', 'Password1')).data


def test_admin_sign_up_needs_the_correct_code(app, client):
    from app.models.user import User
    assert b'admin code is not correct' in sign_up(client, account_type='admin').data
    assert b'admin code is not correct' in sign_up(client, account_type='admin', admin_code='x').data
    assert User.query.filter_by(email='new@test.com').count() == 0
    code = app.config['ADMIN_SIGNUP_CODE']
    assert b'You can log in now.' in sign_up(client, account_type='admin', admin_code=code).data
    assert User.query.filter_by(email='new@test.com').first().role == 'ADMIN'
    assert b'Admin Dashboard' in log_in(client, ('new@test.com', 'Password1')).data


def test_the_role_field_of_the_form_is_ignored(client):
    from app.models.user import User
    sign_up(client, role='ADMIN', email='sneaky@test.com')
    assert User.query.filter_by(email='sneaky@test.com').first().role == 'STUDENT'


def test_account_type_is_required(client):
    assert b'choose Student or Admin' in sign_up(client, account_type='').data
    assert b'choose Student or Admin' in sign_up(client, account_type='teacher').data


def test_sign_up_rules(client):
    from app.models.user import User
    assert b'do not match' in sign_up(client, confirm_password='Different1').data
    assert b'at least 8' in sign_up(client, password='short', confirm_password='short').data
    assert b'already used' in sign_up(client, email=STUDENT[0]).data
    assert b'valid email' in sign_up(client, email='nope').data
    assert b'Name is required.' in sign_up(client, name=' ').data
    assert User.query.filter_by(email='new@test.com').count() == 0


def test_sign_up_page_is_public_and_logged_in_users_skip_it(client, student_client):
    assert client.get('/auth/register').status_code == 200
    assert student_client.get('/auth/register').status_code == 302


def login_as(client, credentials, kind):
    return client.post('/auth/login', data={'email': credentials[0], 'password': credentials[1],
                                            'login_as': kind}, follow_redirects=True)


def test_login_as_matching_role_works(client):
    assert b'Admin Dashboard' in login_as(client, ADMIN, 'admin').data


def test_login_as_wrong_role_is_refused_without_a_session(client):
    response = login_as(client, ADMIN, 'student')
    assert b'This is a Admin account' in response.data and UserSession.query.count() == 0
    assert b'This is a Student account' in login_as(client, STUDENT, 'admin').data


def test_wrong_password_never_reveals_the_role(client):
    response = login_as(client, (ADMIN[0], 'bad-password'), 'student')
    assert b'Invalid email or password.' in response.data
