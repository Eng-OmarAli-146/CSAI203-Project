"""Protect question data used in an existing quiz attempt."""
import pytest

from app.extensions import db
from app.models.quiz_attempt import QuizAttempt
from app.services.question_service import QuestionService
from app.utils.errors import ValidationError
from tests.helpers import make_quiz


@pytest.mark.parametrize('question_index', [0, 2], ids=['mcq', 'true-false'])
def test_attempted_question_cannot_be_edited(student_client, question_index):
    quiz = make_quiz()
    response = student_client.post(f'/attempt/start/{quiz.quiz_id}')
    assert response.status_code == 302
    assert QuizAttempt.query.count() == 1
    question = quiz.quiz_questions[question_index].question
    original = (question.question_text, [(o.option_text, o.is_correct) for o in question.options])

    with pytest.raises(ValidationError, match='attempt'):
        if question.question_type == 'MCQ':
            QuestionService.save_mcq(question.question_id, 'Changed', '2', ['A', 'B'], '1')
        else:
            QuestionService.save_true_false(question.question_id, 'Changed', '2', 'True')

    db.session.expire_all()
    assert (question.question_text, [(o.option_text, o.is_correct) for o in question.options]) == original


def test_question_on_unattempted_quiz_can_still_be_edited(student_client):
    quiz = make_quiz()
    question = quiz.quiz_questions[0].question
    QuestionService.save_mcq(question.question_id, 'Updated', '2', ['A', 'B'], '1')
    assert question.question_text == 'Updated'
