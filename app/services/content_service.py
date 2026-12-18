import os
import uuid
from urllib.parse import urlparse
from flask import current_app
from werkzeug.utils import secure_filename
from app.models.chapter import Chapter
from app.models.topic import Topic
from app.models.learning_resource import LearningResource
from app.repositories.repository_factory import RepositoryFactory
from app.services.course_service import CourseService
from app.utils.errors import NotFoundError, ValidationError
from app.utils.search import normalize_search_term

content_repository = RepositoryFactory.get_repository('content')


def _clean_title(title):
    title = (title or '').strip()
    if not title:
        raise ValidationError('Title is required.')
    if len(title) > 150:
        raise ValidationError('Title must be 150 characters or fewer.')
    return title


def _clean_order(value):
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValidationError('Display order must be a whole number.')
    if number < 1:
        raise ValidationError('Display order must be 1 or more.')
    return number


class ContentService:

    @staticmethod
    def get_chapter(chapter_id):
        chapter = content_repository.get_chapter(chapter_id)
        if chapter is None:
            raise NotFoundError('Chapter not found.')
        return chapter

    @staticmethod
    def next_chapter_order(course_id):
        return content_repository.max_chapter_order(course_id) + 1

    @staticmethod
    def create_chapter(course_id, title, display_order):
        course = CourseService.get_course(course_id)
        title = _clean_title(title)
        display_order = _clean_order(display_order)
        chapter = Chapter(course_id=course.course_id, title=title, display_order=display_order)
        content_repository.add(chapter)
        content_repository.commit()
        return chapter

    @staticmethod
    def update_chapter(chapter_id, title, display_order):
        chapter = ContentService.get_chapter(chapter_id)
        chapter.title = _clean_title(title)
        chapter.display_order = _clean_order(display_order)
        content_repository.commit()
        return chapter

    @staticmethod
    def delete_chapter(chapter_id):
        chapter = ContentService.get_chapter(chapter_id)
        course_id = chapter.course_id
        files = []
        for topic in chapter.topics:
            for resource in topic.resources:
                if resource.resource_type == 'PDF':
                    files.append(resource.location)
        content_repository.delete(chapter)
        content_repository.commit()
        for name in files:
            ContentService._delete_file(name)
        return course_id

    @staticmethod
    def get_topic(topic_id):
        topic = content_repository.get_topic(topic_id)
        if topic is None:
            raise NotFoundError('Topic not found.')
        return topic

    @staticmethod
    def get_topic_for_student(topic_id):
        topic = ContentService.get_topic(topic_id)
        if topic.chapter.course.status != 'ACTIVE':
            raise NotFoundError('This course is unavailable.')
        return topic

    @staticmethod
    def search_student_content(search):
        return content_repository.search_student_content(normalize_search_term(search))

    @staticmethod
    def next_topic_order(chapter_id):
        return content_repository.max_topic_order(chapter_id) + 1

    @staticmethod
    def create_topic(chapter_id, title, content, display_order):
        chapter = ContentService.get_chapter(chapter_id)
        title = _clean_title(title)
        content = (content or '').strip()
        display_order = _clean_order(display_order)
        topic = Topic(chapter_id=chapter.chapter_id, title=title, content=content, display_order=display_order)
        content_repository.add(topic)
        content_repository.commit()
        return topic

    @staticmethod
    def update_topic(topic_id, title, content, display_order):
        topic = ContentService.get_topic(topic_id)
        topic.title = _clean_title(title)
        topic.content = (content or '').strip()
        topic.display_order = _clean_order(display_order)
        content_repository.commit()
        return topic

    @staticmethod
    def delete_topic(topic_id):
        topic = ContentService.get_topic(topic_id)
        course_id = topic.chapter.course_id
        files = []
        for resource in topic.resources:
            if resource.resource_type == 'PDF':
                files.append(resource.location)
        content_repository.delete(topic)
        content_repository.commit()
        for name in files:
            ContentService._delete_file(name)
        return course_id

    @staticmethod
    def get_resource(resource_id):
        resource = content_repository.get_resource(resource_id)
        if resource is None:
            raise NotFoundError('Resource not found.')
        return resource

    @staticmethod
    def get_resource_for_student(resource_id):
        resource = ContentService.get_resource(resource_id)
        if resource.topic.chapter.course.status != 'ACTIVE':
            raise NotFoundError('This course is unavailable.')
        return resource

    @staticmethod
    def _read_location(resource_type, url, file, keep_location):
        if resource_type == 'URL':
            url = (url or '').strip()
            try:
                parts = urlparse(url)
                valid = (parts.scheme in ('http', 'https') and parts.hostname
                         and not parts.username and not parts.password
                         and not any(char.isspace() or ord(char) < 32 for char in url))
                parts.port  # Access validates malformed and out-of-range ports.
            except ValueError:
                valid = False
            if not valid:
                raise ValidationError('Please enter a valid link that starts with http:// or https://.')
            if len(url) > 500:
                raise ValidationError('The link is too long (500 characters at most).')
            return url
        if resource_type == 'PDF':
            if file is None or not file.filename:
                if keep_location:
                    return keep_location
                raise ValidationError('Please choose a PDF file to upload.')
            return ContentService._save_pdf(file)
        raise ValidationError('Resource type must be PDF or URL.')

    @staticmethod
    def _save_pdf(file):
        name = secure_filename(file.filename)
        if not name.lower().endswith('.pdf'):
            raise ValidationError('Only PDF files can be uploaded.')
        header = file.stream.read(5)
        file.stream.seek(0)
        if header != b'%PDF-':
            raise ValidationError('The uploaded file is not a valid PDF.')
        stored_name = uuid.uuid4().hex + '_' + name[:100]
        path = os.path.join(current_app.config['UPLOAD_FOLDER'], stored_name)
        try:
            file.save(path)
        except Exception:
            if os.path.exists(path):
                os.remove(path)
            raise
        return stored_name

    @staticmethod
    def _delete_file(stored_name):
        # Treat even database-stored filenames as untrusted: never delete outside uploads.
        if not stored_name or os.path.basename(stored_name) != stored_name or '\\' in stored_name:
            current_app.logger.warning('Skipped unsafe uploaded-file name')
            return
        root = os.path.realpath(current_app.config['UPLOAD_FOLDER'])
        path = os.path.join(root, stored_name)
        if os.path.commonpath([root, os.path.realpath(path)]) != root:
            current_app.logger.warning('Skipped uploaded-file path outside upload directory')
            return
        if os.path.exists(path):
            os.remove(path)

    @staticmethod
    def create_resource(topic_id, title, resource_type, url, file):
        topic = ContentService.get_topic(topic_id)
        title = _clean_title(title)
        location = ContentService._read_location(resource_type, url, file, None)
        resource = LearningResource(topic_id=topic.topic_id, title=title, resource_type=resource_type,
                                    location=location)
        try:
            content_repository.add(resource)
            content_repository.commit()
        except Exception:
            content_repository.rollback()
            if resource_type == 'PDF':
                ContentService._delete_file(location)
            raise
        return resource

    @staticmethod
    def update_resource(resource_id, title, resource_type, url, file):
        resource = ContentService.get_resource(resource_id)
        old_type = resource.resource_type
        old_location = resource.location
        title = _clean_title(title)
        keep = None
        if old_type == 'PDF' and resource_type == 'PDF':
            keep = old_location
        new_location = ContentService._read_location(resource_type, url, file, keep)
        resource.title = title
        resource.resource_type = resource_type
        resource.location = new_location
        try:
            content_repository.commit()
        except Exception:
            content_repository.rollback()
            if resource_type == 'PDF' and new_location != old_location:
                ContentService._delete_file(new_location)
            raise
        if old_type == 'PDF' and new_location != old_location:
            ContentService._delete_file(old_location)
        return resource

    @staticmethod
    def delete_resource(resource_id):
        resource = ContentService.get_resource(resource_id)
        course_id = resource.topic.chapter.course_id
        old_type = resource.resource_type
        old_location = resource.location
        content_repository.delete(resource)
        content_repository.commit()
        if old_type == 'PDF':
            ContentService._delete_file(old_location)
        return course_id
