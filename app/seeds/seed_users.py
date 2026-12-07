from werkzeug.security import generate_password_hash
from app.extensions import db
from app.models.user import User

ADMIN_PASSWORD = 'Admin@1234'
STUDENT_PASSWORD = 'Student@1234'

ADMINS = [('System Admin', 'admin@lms.test'), ('Dr. Sara Hassan', 'admin2@lms.test')]

STUDENTS = [
    ('Student One', 'student1@lms.test'), ('Student Two', 'student2@lms.test'),
    ('Ahmed Mostafa', 'ahmed.mostafa@lms.test'), ('Mariam Khaled', 'mariam.khaled@lms.test'),
    ('Youssef Adel', 'youssef.adel@lms.test'), ('Nour El-Din Samir', 'nour.samir@lms.test'),
    ('Salma Tarek', 'salma.tarek@lms.test'), ('Karim Fathy', 'karim.fathy@lms.test'),
    ('Hana Mahmoud', 'hana.mahmoud@lms.test'), ('Mostafa Ibrahim', 'mostafa.ibrahim@lms.test'),
    ('Laila Ashraf', 'laila.ashraf@lms.test'), ('Ali Hossam', 'ali.hossam@lms.test'),
    ('Farida Emad', 'farida.emad@lms.test'), ('Tamer Wael', 'tamer.wael@lms.test'),
    ('Rana Sherif', 'rana.sherif@lms.test'), ('Hossam Gamal', 'hossam.gamal@lms.test'),
]

OLD_STUDENTS = [('Mahmoud Zaki', 'mahmoud.zaki@lms.test'), ('Inactive Student', 'inactive@lms.test')]


def seed_users():
    admin_hash = generate_password_hash(ADMIN_PASSWORD)
    student_hash = generate_password_hash(STUDENT_PASSWORD)
    existing = []
    for user in User.query.all():
        existing.append(user.email)

    people = []
    for name, email in ADMINS:
        people.append((name, email, 'ADMIN', True, admin_hash))
    for name, email in STUDENTS:
        people.append((name, email, 'STUDENT', True, student_hash))
    for name, email in OLD_STUDENTS:
        people.append((name, email, 'STUDENT', False, student_hash))
    for name, email, role, active, password_hash in people:
        if email not in existing:
            db.session.add(User(name=name, email=email, role=role, is_active=active, password_hash=password_hash))
    db.session.commit()
