from app.extensions import db


class LearningResource(db.Model):
    __tablename__ = 'resources'
    __table_args__ = (db.CheckConstraint("resource_type IN ('PDF','URL')", name='ck_resources_type'),)

    resource_id = db.Column(db.Integer, primary_key=True)
    topic_id = db.Column(db.Integer, db.ForeignKey('topics.topic_id'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    resource_type = db.Column(db.String(5), nullable=False)
    location = db.Column(db.String(500), nullable=False)
