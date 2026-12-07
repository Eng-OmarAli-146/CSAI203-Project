import sys
from app import create_app
from app.extensions import db
from app.models.course import Course
from app.seeds.seed_users import seed_users
from app.seeds.seed_courses import seed_courses
from app.seeds.seed_content import seed_content
from app.seeds.seed_questions import seed_questions
from app.seeds.seed_quizzes import seed_quizzes
from app.seeds.seed_attempts import seed_attempts
from app.seeds.seed_announcements import seed_announcements


def seed_all():
    seed_users()
    seed_courses()
    seed_content()
    seed_questions()
    seed_quizzes()
    seed_attempts()
    seed_announcements()


def seed_if_empty():
    db.create_all()
    if Course.query.count() > 0:
        return False
    seed_all()
    return True


def run():
    app = create_app()
    with app.app_context():
        if '--reset' in sys.argv:
            db.drop_all()
        if seed_if_empty():
            print('Sample data added. Run  python show_data.py  to see a summary.')
            print('Admin   : admin@lms.test    / Admin@1234   (sign up as Admin with code admin146@)')
            print('Student : student1@lms.test / Student@1234')
        else:
            print('The database already has courses. Use  python seed.py --reset  to delete everything and start again.')


if __name__ == '__main__':
    run()
