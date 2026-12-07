from unittest.mock import patch

from app.models.course import Course


def test_admin_course_list_controller_uses_service(admin_client):
    course = Course(course_id=9001, title='Mocked Controller Course', status='ACTIVE')

    with patch('app.blueprints.admin_bp.courses.CourseService.list_courses', return_value=[course]):
        response = admin_client.get('/admin/courses')

    assert response.status_code == 200
    assert b'Mocked Controller Course' in response.data


def test_student_course_list_controller_uses_service(student_client):
    course = Course(course_id=9002, title='Mocked Student Course', status='ACTIVE')

    with patch('app.blueprints.student_bp.courses.CourseService.list_active', return_value=[course]):
        response = student_client.get('/student/courses')

    assert response.status_code == 200
    assert b'Mocked Student Course' in response.data
