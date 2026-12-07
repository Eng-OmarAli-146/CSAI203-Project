import io
import os
from app.extensions import db
from app.models.chapter import Chapter
from app.models.learning_resource import LearningResource
from app.models.topic import Topic
from tests.test_courses import make_course

PDF = b'%PDF-1.4 sample'


def make_tree():
    course = make_course('Tree')
    second = Chapter(course_id=course.course_id, title='Second chapter', display_order=2)
    first = Chapter(course_id=course.course_id, title='First chapter', display_order=1)
    db.session.add_all([second, first])
    db.session.commit()
    topic = Topic(chapter_id=first.chapter_id, title='Topic A', content='Hello', display_order=1)
    db.session.add(topic)
    db.session.commit()
    return course, first, topic


def test_add_chapter_with_default_order(admin_client):
    course = make_course()
    admin_client.post(f'/admin/courses/{course.course_id}/chapters/new', data={'title': 'C1', 'display_order': '1'})
    admin_client.post(f'/admin/courses/{course.course_id}/chapters/new', data={'title': 'C2', 'display_order': '2'})
    titles = []
    for chapter in db.session.get(type(course), course.course_id).chapters:
        titles.append(chapter.title)
    assert titles == ['C1', 'C2']


def test_chapter_order_follows_display_order(student_client):
    course, _, _ = make_tree()
    page = student_client.get(f'/student/courses/{course.course_id}').data.decode()
    assert page.index('First chapter') < page.index('Second chapter')


def test_invalid_parent_is_rejected(admin_client):
    assert admin_client.get('/admin/courses/999/chapters/new').status_code == 404
    assert admin_client.get('/admin/chapters/999/topics/new').status_code == 404


def test_chapter_validation(admin_client):
    course = make_course()
    url = f'/admin/courses/{course.course_id}/chapters/new'
    assert b'Title is required.' in admin_client.post(url, data={'title': '', 'display_order': '1'}).data
    assert b'whole number' in admin_client.post(url, data={'title': 'X', 'display_order': 'abc'}).data
    assert b'1 or more' in admin_client.post(url, data={'title': 'X', 'display_order': '0'}).data


def test_add_and_edit_topic(admin_client):
    _, chapter, _ = make_tree()
    admin_client.post(f'/admin/chapters/{chapter.chapter_id}/topics/new',
                      data={'title': 'Topic B', 'content': 'text', 'display_order': '2'})
    topic = Topic.query.filter_by(title='Topic B').first()
    admin_client.post(f'/admin/topics/{topic.topic_id}/edit',
                      data={'title': 'Topic B2', 'content': 'new', 'display_order': '2'})
    assert db.session.get(Topic, topic.topic_id).title == 'Topic B2'


def test_deleting_chapter_deletes_topics_and_resources(admin_client):
    _, chapter, topic = make_tree()
    db.session.add(LearningResource(topic_id=topic.topic_id, title='R', resource_type='URL',
                                    location='https://example.com'))
    db.session.commit()
    admin_client.post(f'/admin/chapters/{chapter.chapter_id}/delete')
    assert Topic.query.count() == 0 and LearningResource.query.count() == 0


def add_resource(client, topic_id, **data):
    return client.post(f'/admin/topics/{topic_id}/resources/new', data=data,
                       content_type='multipart/form-data', follow_redirects=True)


def test_add_url_resource(admin_client):
    _, _, topic = make_tree()
    response = add_resource(admin_client, topic.topic_id, title='Link', resource_type='URL', url='https://example.com/x')
    assert b'Resource added.' in response.data


def test_bad_links_are_rejected(admin_client):
    _, _, topic = make_tree()
    for bad in ('javascript:alert(1)', 'example.com', 'ftp://example.com', ''):
        response = add_resource(admin_client, topic.topic_id, title='Bad', resource_type='URL', url=bad)
        assert b'valid link' in response.data
    assert LearningResource.query.count() == 0


def test_upload_pdf_and_delete_removes_file(app, admin_client):
    _, _, topic = make_tree()
    add_resource(admin_client, topic.topic_id, title='Notes', resource_type='PDF', file=(io.BytesIO(PDF), 'notes.pdf'))
    resource = LearningResource.query.first()
    path = os.path.join(app.config['UPLOAD_FOLDER'], resource.location)
    assert os.path.exists(path)
    admin_client.post(f'/admin/resources/{resource.resource_id}/delete')
    assert not os.path.exists(path)


def test_non_pdf_upload_rejected(admin_client):
    _, _, topic = make_tree()
    response = add_resource(admin_client, topic.topic_id, title='X', resource_type='PDF', file=(io.BytesIO(b'text'), 'a.txt'))
    assert b'Only PDF' in response.data
    response = add_resource(admin_client, topic.topic_id, title='X', resource_type='PDF', file=(io.BytesIO(b'text'), 'fake.pdf'))
    assert b'not a valid PDF' in response.data
    assert LearningResource.query.count() == 0


def test_unsupported_type_rejected(admin_client):
    _, _, topic = make_tree()
    assert b'PDF or URL' in add_resource(admin_client, topic.topic_id, title='X', resource_type='VIDEO', url='https://a.b').data


def test_update_resource_title_keeps_pdf(admin_client):
    _, _, topic = make_tree()
    add_resource(admin_client, topic.topic_id, title='Notes', resource_type='PDF', file=(io.BytesIO(PDF), 'notes.pdf'))
    resource = LearningResource.query.first()
    old_location = resource.location
    admin_client.post(f'/admin/resources/{resource.resource_id}/edit',
                      data={'title': 'Renamed', 'resource_type': 'PDF'}, content_type='multipart/form-data')
    resource = db.session.get(LearningResource, resource.resource_id)
    assert resource.title == 'Renamed' and resource.location == old_location


def test_student_opens_course_topic_and_resources(student_client, app):
    course, _, topic = make_tree()
    db.session.add(LearningResource(topic_id=topic.topic_id, title='Docs', resource_type='URL',
                                    location='https://example.com/docs'))
    db.session.commit()
    resource = LearningResource.query.first()
    assert b'Topic A' in student_client.get(f'/student/courses/{course.course_id}').data
    assert b'Hello' in student_client.get(f'/student/topics/{topic.topic_id}').data
    response = student_client.get(f'/student/resources/{resource.resource_id}/open')
    assert response.status_code == 302 and response.headers['Location'] == 'https://example.com/docs'


def test_student_downloads_pdf(admin_client, student_client):
    _, _, topic = make_tree()
    add_resource(admin_client, topic.topic_id, title='Notes', resource_type='PDF', file=(io.BytesIO(PDF), 'notes.pdf'))
    resource = LearningResource.query.first()
    response = student_client.get(f'/student/resources/{resource.resource_id}/open')
    assert response.status_code == 200 and response.data == PDF


def test_content_of_inactive_course_is_hidden(student_client):
    course, _, topic = make_tree()
    course.status = 'INACTIVE'
    db.session.add(LearningResource(topic_id=topic.topic_id, title='Docs', resource_type='URL', location='https://a.b'))
    db.session.commit()
    resource = LearningResource.query.first()
    assert student_client.get(f'/student/topics/{topic.topic_id}').status_code == 404
    assert student_client.get(f'/student/resources/{resource.resource_id}/open').status_code == 404


def test_student_cannot_manage_content(student_client):
    course, chapter, topic = make_tree()
    assert student_client.get(f'/admin/courses/{course.course_id}/content').status_code == 403
    assert student_client.post(f'/admin/chapters/{chapter.chapter_id}/delete').status_code == 403
