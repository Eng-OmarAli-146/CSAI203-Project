from app.extensions import db
from app.models.user import User
from app.models.user_session import UserSession
from tests.conftest import ADMIN, STUDENT, log_in


def new_student(client, name='New Student', email='new@test.com', password='Password1'):
    return client.post('/admin/users/new', data={'name': name, 'email': email, 'password': password},
                       follow_redirects=True)


def test_create_student(admin_client):
    response = new_student(admin_client)
    assert b'Student account created.' in response.data
    student = User.query.filter_by(email='new@test.com').first()
    assert student.role == 'STUDENT' and student.is_active


def test_password_is_hashed(admin_client):
    new_student(admin_client)
    assert User.query.filter_by(email='new@test.com').first().password_hash != 'Password1'


def test_duplicate_email_rejected(admin_client):
    response = new_student(admin_client, email=STUDENT[0])
    assert b'already used' in response.data


def test_invalid_data_rejected(admin_client):
    assert b'Name is required.' in new_student(admin_client, name=' ').data
    assert b'valid email' in new_student(admin_client, email='not-an-email').data
    assert b'at least 8' in new_student(admin_client, password='short').data


def test_role_cannot_be_chosen_by_the_form(admin_client):
    admin_client.post('/admin/users/new', data={'name': 'Sneaky', 'email': 's@test.com',
                                                'password': 'Password1', 'role': 'ADMIN'})
    assert User.query.filter_by(email='s@test.com').first().role == 'STUDENT'


def test_update_student(admin_client):
    student = User.query.filter_by(email=STUDENT[0]).first()
    response = admin_client.post(f'/admin/users/{student.user_id}/edit',
                                 data={'name': 'Renamed', 'email': STUDENT[0], 'password': ''},
                                 follow_redirects=True)
    assert b'updated' in response.data
    assert db.session.get(User, student.user_id).name == 'Renamed'


def test_cannot_edit_an_admin_account(admin_client):
    admin = User.query.filter_by(email=ADMIN[0]).first()
    assert admin_client.get(f'/admin/users/{admin.user_id}/edit').status_code == 404


def test_deactivate_ends_the_students_session(app, admin_client):
    student_client = app.test_client()
    log_in(student_client, STUDENT)
    assert student_client.get('/student/').status_code == 200

    student = User.query.filter_by(email=STUDENT[0]).first()
    admin_client.post(f'/admin/users/{student.user_id}/deactivate')

    assert UserSession.query.filter_by(user_id=student.user_id).count() == 0
    assert student_client.get('/student/').status_code == 302
    assert b'Invalid email or password.' in log_in(app.test_client(), STUDENT).data
