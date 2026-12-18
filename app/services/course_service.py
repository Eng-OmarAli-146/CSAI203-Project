from app.models.course import Course
from app.repositories.repository_factory import RepositoryFactory
from app.utils.errors import NotFoundError, ValidationError

STATUSES = ('ACTIVE', 'INACTIVE')
course_repository = RepositoryFactory.get_repository('course')


class CourseService:

    @staticmethod
    def list_courses():
        return course_repository.list_all()

    @staticmethod
    def list_active(search=None):
        return course_repository.list_active(search)

    @staticmethod
    def get_course(course_id):
        course = course_repository.get(course_id)
        if course is None:
            raise NotFoundError('Course not found.')
        return course

    @staticmethod
    def get_active_course(course_id):
        course = course_repository.get(course_id)
        if course is None or course.status != 'ACTIVE':
            raise NotFoundError('This course is unavailable.')
        return course

    @staticmethod
    def _check(title, description, status):
        title = (title or '').strip()
        if not title:
            raise ValidationError('Course title is required.')
        if len(title) > 150:
            raise ValidationError('Course title must be 150 characters or fewer.')
        if status not in STATUSES:
            raise ValidationError('Status must be ACTIVE or INACTIVE.')
        description = (description or '').strip()
        return title, description

    @staticmethod
    def create_course(title, description, status):
        title, description = CourseService._check(title, description, status)
        course = Course(title=title, description=description, status=status)
        course_repository.add(course)
        course_repository.commit()
        return course

    @staticmethod
    def update_course(course_id, title, description, status):
        course = CourseService.get_course(course_id)
        title, description = CourseService._check(title, description, status)
        course.title = title
        course.description = description
        course.status = status
        course_repository.commit()
        return course

    @staticmethod
    def delete_course(course_id):
        course = CourseService.get_course(course_id)
        if course.chapters or course.quizzes:
            raise ValidationError('This course has content. Set it to INACTIVE instead of deleting it.')
        course_repository.delete(course)
        course_repository.commit()
