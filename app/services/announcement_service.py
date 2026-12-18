from app.models.announcement import Announcement
from app.repositories.repository_factory import RepositoryFactory
from app.utils.errors import NotFoundError, ValidationError
from app.utils.helpers import now

STATUSES = ('DRAFT', 'PUBLISHED')
announcement_repository = RepositoryFactory.get_repository('announcement')


class AnnouncementService:

    @staticmethod
    def list_all(search=None, status=None):
        return announcement_repository.list_all(search, status)

    @staticmethod
    def list_published(search=None):
        return announcement_repository.list_published(search)

    @staticmethod
    def get(announcement_id):
        announcement = announcement_repository.get(announcement_id)
        if announcement is None:
            raise NotFoundError('Announcement not found.')
        return announcement

    @staticmethod
    def save(announcement_id, admin, title, message, status):
        title = (title or '').strip()
        message = (message or '').strip()
        if not title:
            raise ValidationError('Title is required.')
        if len(title) > 150:
            raise ValidationError('Title must be 150 characters or fewer.')
        if not message:
            raise ValidationError('Message is required.')
        if status not in STATUSES:
            raise ValidationError('Status must be DRAFT or PUBLISHED.')

        if announcement_id:
            announcement = AnnouncementService.get(announcement_id)
        else:
            announcement = Announcement(admin_id=admin.user_id)
        announcement.title = title
        announcement.message = message
        announcement.status = status
        if status == 'PUBLISHED' and announcement.published_at is None:
            announcement.published_at = now()
        if status == 'DRAFT':
            announcement.published_at = None
        announcement_repository.add(announcement)
        announcement_repository.commit()
        return announcement

    @staticmethod
    def delete(announcement_id):
        announcement = AnnouncementService.get(announcement_id)
        announcement_repository.delete(announcement)
        announcement_repository.commit()
