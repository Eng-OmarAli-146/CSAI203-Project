from unittest.mock import patch


def test_missing_course_returns_404(admin_client):
    response = admin_client.get('/admin/courses/999999/edit')

    assert response.status_code == 404
    assert b'404' in response.data


def test_missing_student_returns_404(admin_client):
    response = admin_client.get('/admin/users/999999/edit')

    assert response.status_code == 404
    assert b'404' in response.data


def test_invalid_course_input_shows_validation_message(admin_client):
    response = admin_client.post('/admin/courses/new', data={
        'title': '',
        'description': '',
        'status': 'ACTIVE',
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Course title is required.' in response.data


def test_invalid_route_returns_404(client):
    response = client.get('/this-route-does-not-exist')

    assert response.status_code == 404
    assert b'404' in response.data


def test_unexpected_service_error_returns_friendly_500(app, admin_client):
    app.config['PROPAGATE_EXCEPTIONS'] = False

    with patch('app.blueprints.admin_bp.courses.CourseService.list_courses',
               side_effect=RuntimeError('Database failed')):
        response = admin_client.get('/admin/courses')

    assert response.status_code == 500
    assert b'500' in response.data
