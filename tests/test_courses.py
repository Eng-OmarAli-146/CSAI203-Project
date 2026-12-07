from app.extensions import db
from app.models.chapter import Chapter
from app.models.course import Course


def make_course(title='Course A', status='ACTIVE'):
    course = Course(title=title, description='d', status=status)
    db.session.add(course)
    db.session.commit()
    return course


def test_create_course(admin_client):
    response = admin_client.post('/admin/courses/new', data={'title': 'Physics', 'description': 'x',
                                                             'status': 'ACTIVE'}, follow_redirects=True)
    assert b'Course created.' in response.data
    assert Course.query.filter_by(title='Physics').count() == 1


def test_inactive_status_is_saved(admin_client):
    admin_client.post('/admin/courses/new', data={'title': 'Old', 'description': '', 'status': 'INACTIVE'})
    assert Course.query.filter_by(title='Old').first().status == 'INACTIVE'


def test_title_required_and_status_checked(admin_client):
    assert b'title is required' in admin_client.post(
        '/admin/courses/new', data={'title': '', 'status': 'ACTIVE'}).data
    assert b'ACTIVE or INACTIVE' in admin_client.post(
        '/admin/courses/new', data={'title': 'X', 'status': 'WRONG'}).data


def test_update_course(admin_client):
    course = make_course()
    admin_client.post(f'/admin/courses/{course.course_id}/edit',
                      data={'title': 'Changed', 'description': '', 'status': 'ACTIVE'})
    assert db.session.get(Course, course.course_id).title == 'Changed'


def test_delete_empty_course(admin_client):
    course = make_course()
    response = admin_client.post(f'/admin/courses/{course.course_id}/delete', follow_redirects=True)
    assert b'Course deleted.' in response.data


def test_course_with_chapters_cannot_be_deleted(admin_client):
    course = make_course()
    db.session.add(Chapter(course_id=course.course_id, title='Ch', display_order=1))
    db.session.commit()
    response = admin_client.post(f'/admin/courses/{course.course_id}/delete', follow_redirects=True)
    assert b'Set it to INACTIVE' in response.data
    assert db.session.get(Course, course.course_id) is not None


def test_student_sees_only_active_courses(student_client):
    make_course('Visible Course', 'ACTIVE')
    make_course('Hidden Course', 'INACTIVE')
    page = student_client.get('/student/courses').data
    assert b'Visible Course' in page and b'Hidden Course' not in page
    assert b'Hidden Course' not in student_client.get('/student/').data


def test_empty_state_message(student_client):
    assert b'No courses are available' in student_client.get('/student/courses').data


def test_inactive_course_cannot_be_opened_by_url(student_client):
    course = make_course('Secret', 'INACTIVE')
    assert student_client.get(f'/student/courses/{course.course_id}').status_code == 404
