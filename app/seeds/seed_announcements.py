from datetime import timedelta
from app.extensions import db
from app.models.announcement import Announcement
from app.models.user import User
from app.utils.helpers import now

ANNOUNCEMENTS = [
    ('admin@lms.test', 'Welcome to Fall 2026', 'Welcome back! All course materials are available on the Courses page.', 'PUBLISHED', 130),
    ('admin2@lms.test', 'Quiz 2 reminder', 'Please finish Quiz 2 before the weekend. You have a fixed time once you start.', 'PUBLISHED', 92),
    ('admin@lms.test', 'Midterm week', 'The midterm schedule will be announced by your instructors.', 'PUBLISHED', 50),
    ('admin2@lms.test', 'End of term survey (draft)', 'Text still to be written.', 'DRAFT', None),
]


def seed_announcements():
    for email, title, message, status, days_ago in ANNOUNCEMENTS:
        admin = User.query.filter_by(email=email).first()
        published_at = None
        if days_ago:
            published_at = now() - timedelta(days=days_ago)
        db.session.add(Announcement(admin=admin, title=title, message=message,
                                    status=status, published_at=published_at))
    db.session.commit()
