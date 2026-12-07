from app.extensions import db


class Topic(db.Model):
    __tablename__ = 'topics'

    topic_id = db.Column(db.Integer, primary_key=True)
    chapter_id = db.Column(db.Integer, db.ForeignKey('chapters.chapter_id'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    content = db.Column(db.Text)
    display_order = db.Column(db.Integer, nullable=False)

    resources = db.relationship('LearningResource', backref='topic', cascade='all, delete-orphan',
                                order_by='LearningResource.resource_id')
