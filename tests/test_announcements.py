from app.extensions import db
from app.models.announcement import Announcement
from tests.helpers import make_quiz


def post_announcement(client, **overrides):
    data = {'title': 'Exam notice', 'message': 'The exam is on Sunday.', 'status': 'PUBLISHED'}
    data.update(overrides)
    return client.post('/announcements/new', data=data, follow_redirects=True)


def test_admin_publishes_and_student_reads(admin_client, student_client):
    assert b'Announcement saved.' in post_announcement(admin_client).data
    announcement = Announcement.query.first()
    assert announcement.status == 'PUBLISHED' and announcement.published_at is not None
    page = student_client.get('/announcements/').data
    assert b'Exam notice' in page and b'The exam is on Sunday.' in page
    assert b'Edit' not in page and b'Delete' not in page and b'New Announcement' not in page


def test_students_do_not_see_drafts_but_admin_does(admin_client, student_client):
    post_announcement(admin_client, title='Secret draft', status='DRAFT')
    assert Announcement.query.first().published_at is None
    assert b'Secret draft' not in student_client.get('/announcements/').data
    assert b'Secret draft' in admin_client.get('/announcements/').data


def test_edit_and_unpublish(admin_client):
    post_announcement(admin_client)
    announcement = Announcement.query.first()
    admin_client.post(f'/announcements/{announcement.announcement_id}/edit',
                      data={'title': 'Changed', 'message': 'New text', 'status': 'DRAFT'})
    announcement = db.session.get(Announcement, announcement.announcement_id)
    assert announcement.title == 'Changed' and announcement.published_at is None


def test_validation(admin_client):
    assert b'Title is required.' in post_announcement(admin_client, title=' ').data
    assert b'Message is required.' in post_announcement(admin_client, message='').data
    assert b'DRAFT or PUBLISHED' in post_announcement(admin_client, status='X').data
    assert Announcement.query.count() == 0


def test_delete(admin_client):
    post_announcement(admin_client)
    admin_client.post(f'/announcements/{Announcement.query.first().announcement_id}/delete')
    assert Announcement.query.count() == 0


def test_students_cannot_write_edit_delete_or_reply(admin_client, student_client):
    post_announcement(admin_client)
    announcement_id = Announcement.query.first().announcement_id
    assert student_client.get('/announcements/new').status_code == 403
    assert student_client.post('/announcements/new', data={'title': 'x', 'message': 'y', 'status': 'PUBLISHED'}).status_code == 403
    assert student_client.post(f'/announcements/{announcement_id}/edit', data={}).status_code == 403
    assert student_client.post(f'/announcements/{announcement_id}/delete').status_code == 403
    assert student_client.post(f'/announcements/{announcement_id}/reply', data={}).status_code == 404
    assert Announcement.query.count() == 1


def test_student_dashboard_shows_quizzes_and_announcements(admin_client, student_client):
    post_announcement(admin_client, title='Dashboard news')
    make_quiz()
    page = student_client.get('/student/').data
    assert b'Dashboard news' in page and b'Test Quiz' in page and b'Start Quiz' in page
