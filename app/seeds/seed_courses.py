from app.extensions import db
from app.models.course import Course

COURSES = [
    ('Introduction to Software Engineering', 'Requirements, design, MVC, UML and testing.', 'ACTIVE'),
    ('Object-Oriented Programming', 'Classes, inheritance, polymorphism and the STL in C++.', 'ACTIVE'),
    ('Data Structures', 'Arrays, linked lists, stacks, queues and trees.', 'ACTIVE'),
    ('Database Systems', 'The relational model, SQL, normalization and transactions.', 'ACTIVE'),
    ('Discrete Mathematics', 'Logic, sets, relations and counting.', 'ACTIVE'),
    ('Digital Logic Design (archived)', 'Old course kept for reference. Hidden from Students.', 'INACTIVE'),
]


def seed_courses():
    for title, description, status in COURSES:
        db.session.add(Course(title=title, description=description, status=status))
    db.session.commit()
