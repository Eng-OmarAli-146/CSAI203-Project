from decimal import Decimal, InvalidOperation
from app.models.question import Question
from app.models.question_option import QuestionOption
from app.repositories.repository_factory import RepositoryFactory
from app.utils.errors import NotFoundError, ValidationError

TYPES = ('MCQ', 'TRUE_FALSE')
question_repository = RepositoryFactory.get_repository('question')


class QuestionService:

    TYPES = TYPES

    @staticmethod
    def list_questions(question_type=None, search=None):
        if question_type not in TYPES:
            question_type = None
        search = (search or '').strip()
        return question_repository.list(question_type, search)

    @staticmethod
    def get_question(question_id):
        question = question_repository.get(question_id)
        if question is None:
            raise NotFoundError('Question not found.')
        return question

    @staticmethod
    def _check_text_and_points(text, points):
        text = (text or '').strip()
        if not text:
            raise ValidationError('Question text is required.')
        try:
            value = Decimal(str(points or '1').strip())
        except InvalidOperation:
            raise ValidationError('Points must be a number.')
        if not value.is_finite() or value <= 0 or value > 999:
            raise ValidationError('Points must be greater than 0 and at most 999.')
        return text, value.quantize(Decimal('0.01'))

    @staticmethod
    def _get_or_new(question_id, question_type):
        if question_id is None:
            return Question(question_type=question_type)
        question_repository.lock_for_edit(question_id)
        question = QuestionService.get_question(question_id)
        if question_repository.has_attempts(question_id):
            raise ValidationError('This question cannot be edited because a quiz using it has an attempt.')
        if question.question_type != question_type:
            raise ValidationError('The type of an existing question cannot be changed.')
        return question

    @staticmethod
    def save_mcq(question_id, text, points, option_texts, correct_index):
        text, points = QuestionService._check_text_and_points(text, points)

        options = []
        if option_texts:
            for option in option_texts:
                options.append(option.strip())

        if len(options) < 2 or len(options) > 6:
            raise ValidationError('A multiple-choice question needs between 2 and 6 options.')
        if '' in options:
            raise ValidationError('Options cannot be empty.')
        for option in options:
            if len(option) > 300:
                raise ValidationError('Each option must be 300 characters or fewer.')
        seen = []
        for option in options:
            if option.lower() in seen:
                raise ValidationError('Options must be different from each other.')
            seen.append(option.lower())

        try:
            correct = int(correct_index)
        except (TypeError, ValueError):
            raise ValidationError('Please choose exactly one correct option.')
        if correct < 0 or correct >= len(options):
            raise ValidationError('Please choose exactly one correct option.')

        question = QuestionService._get_or_new(question_id, 'MCQ')
        question.question_text = text
        question.points = points
        new_options = []
        for index in range(len(options)):
            new_options.append(QuestionOption(option_text=options[index], is_correct=(index == correct)))
        question.options = new_options
        question_repository.add(question)
        question_repository.commit()
        return question

    @staticmethod
    def save_true_false(question_id, text, points, correct_answer):
        text, points = QuestionService._check_text_and_points(text, points)
        if correct_answer not in ('True', 'False'):
            raise ValidationError('Please choose True or False as the correct answer.')

        question = QuestionService._get_or_new(question_id, 'TRUE_FALSE')
        question.question_text = text
        question.points = points
        if question_id is None:
            true_option = QuestionOption(option_text='True', is_correct=(correct_answer == 'True'))
            false_option = QuestionOption(option_text='False', is_correct=(correct_answer == 'False'))
            question.options = [true_option, false_option]
        else:
            for option in question.options:
                option.is_correct = (option.option_text == correct_answer)
        question_repository.add(question)
        question_repository.commit()
        return question

    @staticmethod
    def delete_question(question_id):
        question = QuestionService.get_question(question_id)
        if question_repository.is_used_in_quiz(question_id):
            raise ValidationError('This question is used in a quiz and cannot be deleted.')
        question_repository.delete(question)
        question_repository.commit()

    @staticmethod
    def get_question_for_student(question_id):
        question = QuestionService.get_question(question_id)
        options = []
        for option in question.options:
            options.append({'option_id': option.option_id, 'text': option.option_text})
        return {
            'question_id': question.question_id,
            'text': question.question_text,
            'type': question.question_type,
            'points': float(question.points),
            'options': options,
        }
