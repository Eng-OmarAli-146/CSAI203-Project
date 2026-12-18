from sqlalchemy import func, or_
from app.models.chapter import Chapter
from app.models.course import Course
from app.models.topic import Topic
from app.models.learning_resource import LearningResource
from app.repositories.base_repository import BaseRepository
from app.utils.search import contains_pattern, normalize_search_term


class ContentRepository(BaseRepository):

    def get_chapter(self, chapter_id):
        return self.db.get(Chapter, chapter_id)

    def get_topic(self, topic_id):
        return self.db.get(Topic, topic_id)

    def get_resource(self, resource_id):
        return self.db.get(LearningResource, resource_id)

    def search_student_content(self, search):
        term = normalize_search_term(search)
        if not term:
            return {'topics': [], 'resources': []}

        pattern = contains_pattern(term)
        topic_query = (self.db.query(Topic)
                       .join(Chapter, Topic.chapter_id == Chapter.chapter_id)
                       .join(Course, Chapter.course_id == Course.course_id)
                       .filter(Course.status == 'ACTIVE')
                       .filter(or_(Topic.title.ilike(pattern, escape='\\'),
                                   Topic.content.ilike(pattern, escape='\\')))
                       .order_by(Course.title, Chapter.display_order, Topic.display_order))
        resource_query = (self.db.query(LearningResource)
                          .join(Topic, LearningResource.topic_id == Topic.topic_id)
                          .join(Chapter, Topic.chapter_id == Chapter.chapter_id)
                          .join(Course, Chapter.course_id == Course.course_id)
                          .filter(Course.status == 'ACTIVE')
                          .filter(LearningResource.title.ilike(pattern, escape='\\'))
                          .order_by(Course.title, Chapter.display_order, Topic.display_order,
                                    LearningResource.title))
        return {'topics': topic_query.all(), 'resources': resource_query.all()}

    def max_chapter_order(self, course_id):
        biggest = self.db.query(func.max(Chapter.display_order)).filter_by(course_id=course_id).scalar()
        if biggest is None:
            return 0
        return biggest

    def max_topic_order(self, chapter_id):
        biggest = self.db.query(func.max(Topic.display_order)).filter_by(chapter_id=chapter_id).scalar()
        if biggest is None:
            return 0
        return biggest
