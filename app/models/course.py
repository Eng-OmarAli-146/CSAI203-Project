from app.extensions import db


class Course(db.Model):
    __tablename__ = 'courses'
    __table_args__ = (db.CheckConstraint("status IN ('ACTIVE','INACTIVE')", name='ck_courses_status'),)

    course_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(10), default='ACTIVE')

    chapters = db.relationship('Chapter', backref='course', cascade='all, delete-orphan',
                               order_by='Chapter.display_order')
    quizzes = db.relationship('Quiz', backref='course')
