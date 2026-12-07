from tests.helpers import make_quiz


def test_login_page_has_role_switch_theme_toggle_and_password_eye(client):
    page = client.get('/auth/login').data
    assert b'role-switch' in page and b'id="theme-toggle"' in page and b'data-toggle-password' in page
    assert b'Create an account' in page


def test_sign_up_page_has_account_type_and_admin_code(client):
    page = client.get('/auth/register').data
    assert b'name="account_type"' in page and b'id="admin-code-box"' in page


def test_dashboards_use_coloured_tiles(admin_client, student_client):
    assert student_client.get('/student/').data.count(b'stat-tile') >= 4
    admin_page = admin_client.get('/admin/').data
    assert admin_page.count(b'stat-tile') >= 6 and b'Admin Dashboard' in admin_page


def test_sidebar_highlights_the_current_page(student_client, admin_client):
    assert b'side-link active" href="/quizzes/"' in student_client.get('/quizzes/').data
    assert b'side-link active" href="/student/"' in student_client.get('/student/').data
    assert b'side-link active" href="/admin/users"' in admin_client.get('/admin/users/new').data


def test_student_average_only_uses_visible_results(student_client):
    from tests.test_results import finish
    finish(student_client, make_quiz(visibility='ADMIN_RELEASE'), 3)
    page = student_client.get('/student/').data
    assert b'data-count="100"' not in page


def test_static_files_are_served(client):
    for path in ('/static/css/style.css', '/static/js/app.js', '/static/js/quiz_timer.js'):
        assert client.get(path).status_code == 200


def test_error_page_is_styled(student_client):
    page = student_client.get('/does-not-exist')
    assert page.status_code == 404 and b'error-code' in page.data
