from app.extensions import db


class Chapter(db.Model):
    __tablename__ = 'chapters'

    chapter_id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.course_id'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    display_order = db.Column(db.Integer, nullable=False)

    topics = db.relationship('Topic', backref='chapter', cascade='all, delete-orphan',
                             order_by='Topic.display_order')
