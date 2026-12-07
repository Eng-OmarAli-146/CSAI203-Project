from app.models.course import Course
from app.repositories.base_repository import BaseRepository


class CourseRepository(BaseRepository):

    def get(self, course_id):
        return self.db.get(Course, course_id)

    def list_all(self):
        return self.db.query(Course).order_by(Course.title).all()

    def list_active(self):
        return self.db.query(Course).filter_by(status='ACTIVE').order_by(Course.title).all()
