from app.services.course_service import CourseService
from app.services.user_service import UserService


def test_admin_users_page_integrates_controller_service_factory_and_repository(admin_client):
    UserService.create_student('Integration User', 'integration.user@test.com', 'Password1')

    response = admin_client.get('/admin/users')

    assert response.status_code == 200
    assert b'Integration User' in response.data
    assert b'integration.user@test.com' in response.data


def test_student_courses_page_integrates_controller_service_factory_and_repository(student_client):
    CourseService.create_course('Integration Course', 'Created for integration testing.', 'ACTIVE')

    response = student_client.get('/student/courses')

    assert response.status_code == 200
    assert b'Integration Course' in response.data
