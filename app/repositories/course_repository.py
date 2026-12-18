from sqlalchemy import or_
from app.models.course import Course
from app.repositories.base_repository import BaseRepository
from app.utils.search import contains_pattern, normalize_search_term


class CourseRepository(BaseRepository):

    def get(self, course_id):
        return self.db.get(Course, course_id)

    def list_all(self):
        return self.db.query(Course).order_by(Course.title).all()

    def list_active(self, search=None):
        query = self.db.query(Course).filter_by(status='ACTIVE')
        term = normalize_search_term(search)
        if term:
            pattern = contains_pattern(term)
            query = query.filter(or_(Course.title.ilike(pattern, escape='\\'),
                                     Course.description.ilike(pattern, escape='\\')))
        return query.order_by(Course.title).all()
