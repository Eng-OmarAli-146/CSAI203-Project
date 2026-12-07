from app.models.announcement import Announcement
from app.repositories.base_repository import BaseRepository


class AnnouncementRepository(BaseRepository):

    def get(self, announcement_id):
        return self.db.get(Announcement, announcement_id)

    def list_all(self):
        return self.db.query(Announcement).order_by(Announcement.announcement_id.desc()).all()

    def list_published(self):
        query = self.db.query(Announcement).filter_by(status='PUBLISHED')
        return query.order_by(Announcement.published_at.desc()).all()
