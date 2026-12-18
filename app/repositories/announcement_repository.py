from sqlalchemy import or_
from app.models.announcement import Announcement
from app.repositories.base_repository import BaseRepository
from app.utils.search import contains_pattern, normalize_search_term


class AnnouncementRepository(BaseRepository):

    def get(self, announcement_id):
        return self.db.get(Announcement, announcement_id)

    def list_all(self, search=None, status=None):
        query = self.db.query(Announcement)
        if status in ('DRAFT', 'PUBLISHED'):
            query = query.filter(Announcement.status == status)
        term = normalize_search_term(search)
        if term:
            pattern = contains_pattern(term)
            query = query.filter(or_(Announcement.title.ilike(pattern, escape='\\'),
                                     Announcement.message.ilike(pattern, escape='\\')))
        return query.order_by(Announcement.announcement_id.desc()).all()

    def list_published(self, search=None):
        query = self.db.query(Announcement).filter_by(status='PUBLISHED')
        term = normalize_search_term(search)
        if term:
            pattern = contains_pattern(term)
            query = query.filter(or_(Announcement.title.ilike(pattern, escape='\\'),
                                     Announcement.message.ilike(pattern, escape='\\')))
        return query.order_by(Announcement.published_at.desc()).all()
