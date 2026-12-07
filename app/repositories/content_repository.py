from sqlalchemy import func
from app.models.chapter import Chapter
from app.models.topic import Topic
from app.models.learning_resource import LearningResource
from app.repositories.base_repository import BaseRepository


class ContentRepository(BaseRepository):

    def get_chapter(self, chapter_id):
        return self.db.get(Chapter, chapter_id)

    def get_topic(self, topic_id):
        return self.db.get(Topic, topic_id)

    def get_resource(self, resource_id):
        return self.db.get(LearningResource, resource_id)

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
