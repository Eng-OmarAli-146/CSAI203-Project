from app.extensions import db


class Announcement(db.Model):
    __tablename__ = 'announcements'
    __table_args__ = (db.CheckConstraint("status IN ('DRAFT','PUBLISHED')", name='ck_announcements_status'),)

    announcement_id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    message = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(10), default='DRAFT')
    published_at = db.Column(db.DateTime)

    admin = db.relationship('User')
