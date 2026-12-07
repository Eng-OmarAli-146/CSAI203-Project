from app.repositories.announcement_repository import AnnouncementRepository
from app.repositories.attempt_repository import AttemptRepository
from app.repositories.content_repository import ContentRepository
from app.repositories.course_repository import CourseRepository
from app.repositories.question_repository import QuestionRepository
from app.repositories.quiz_repository import QuizRepository
from app.repositories.user_repository import UserRepository


class RepositoryFactory:

    @staticmethod
    def get_repository(entity_type):
        name = str(entity_type).strip().lower()
        if name == 'user':
            return UserRepository()
        elif name == 'course':
            return CourseRepository()
        elif name == 'content':
            return ContentRepository()
        elif name == 'question':
            return QuestionRepository()
        elif name == 'quiz':
            return QuizRepository()
        elif name == 'attempt':
            return AttemptRepository()
        elif name == 'announcement':
            return AnnouncementRepository()
        else:
            raise ValueError('Unknown repository type: ' + str(entity_type))
