from decimal import Decimal
from app.extensions import db
from app.models.question import Question
from app.models.question_option import QuestionOption
from app.services.question_service import QuestionService


def post_mcq(client, **overrides):
    data = {'question_text': 'What is 2 + 2?', 'points': '2', 'option_text': ['3', '4', '5'], 'correct_index': '1'}
    data.update(overrides)
    return client.post('/admin/questions/new?type=MCQ', data=data, follow_redirects=True)


def post_tf(client, **overrides):
    data = {'question_text': 'The sky is green.', 'points': '1', 'correct_answer': 'False'}
    data.update(overrides)
    return client.post('/admin/questions/new?type=TRUE_FALSE', data=data, follow_redirects=True)


def test_create_mcq(admin_client):
    assert b'Question saved.' in post_mcq(admin_client).data
    question = Question.query.first()
    assert question.question_type == 'MCQ' and question.points == Decimal('2.00')
    assert len(question.options) == 3
    assert question.options[0].option_text == '3' and question.options[0].is_correct is False
    assert question.options[1].option_text == '4' and question.options[1].is_correct is True
    assert question.options[2].option_text == '5' and question.options[2].is_correct is False


def test_mcq_rules(admin_client):
    assert b'between 2 and 6' in post_mcq(admin_client, option_text=['only one']).data
    assert b'between 2 and 6' in post_mcq(admin_client, option_text=list('1234567')).data
    assert b'cannot be empty' in post_mcq(admin_client, option_text=['a', ' ']).data
    assert b'different from each other' in post_mcq(admin_client, option_text=['Yes', 'yes']).data
    assert b'exactly one correct' in post_mcq(admin_client, correct_index='').data
    assert b'exactly one correct' in post_mcq(admin_client, correct_index='9').data
    assert Question.query.count() == 0


def test_edit_mcq_replaces_options(admin_client):
    post_mcq(admin_client)
    question = Question.query.first()
    admin_client.post(f'/admin/questions/{question.question_id}/edit',
                      data={'question_text': 'New text', 'points': '1', 'option_text': ['x', 'y'], 'correct_index': '0'})
    question = db.session.get(Question, question.question_id)
    assert question.question_text == 'New text' and len(question.options) == 2
    assert QuestionOption.query.count() == 2


def test_create_true_false_makes_exactly_two_options(admin_client):
    assert b'Question saved.' in post_tf(admin_client).data
    question = Question.query.first()
    assert question.question_type == 'TRUE_FALSE'
    assert len(question.options) == 2
    assert question.options[0].option_text == 'True' and question.options[0].is_correct is False
    assert question.options[1].option_text == 'False' and question.options[1].is_correct is True


def test_true_false_needs_a_valid_answer(admin_client):
    assert b'True or False' in post_tf(admin_client, correct_answer='Maybe').data
    assert Question.query.count() == 0


def test_edit_true_false_flips_flags_without_new_rows(admin_client):
    post_tf(admin_client)
    question = Question.query.first()
    admin_client.post(f'/admin/questions/{question.question_id}/edit',
                      data={'question_text': 'Changed', 'points': '1', 'correct_answer': 'True'})
    assert QuestionOption.query.count() == 2
    options = db.session.get(Question, question.question_id).options
    assert len(options) == 2
    assert options[0].is_correct is True
    assert options[1].is_correct is False


def test_unknown_type_rejected(admin_client):
    response = admin_client.get('/admin/questions/new?type=ESSAY', follow_redirects=True)
    assert b'must be MCQ or True/False' in response.data


def test_points_rules(admin_client):
    for bad in ('0', '-1', 'abc', '1000', 'nan'):
        assert b'Points' in post_tf(admin_client, points=bad).data
    assert Question.query.count() == 0


def test_text_required(admin_client):
    assert b'Question text is required.' in post_tf(admin_client, question_text='  ').data


def test_list_filter_and_search(admin_client):
    post_mcq(admin_client)
    post_tf(admin_client)
    assert len(QuestionService.list_questions('MCQ')) == 1
    assert len(QuestionService.list_questions('TRUE_FALSE', 'green')) == 1
    assert len(QuestionService.list_questions(None, 'nothing like this')) == 0
    page = admin_client.get('/admin/questions?type=MCQ').data
    assert b'2 + 2' in page and b'sky is green' not in page


def test_delete_question(admin_client):
    post_tf(admin_client)
    question = Question.query.first()
    admin_client.post(f'/admin/questions/{question.question_id}/delete')
    assert Question.query.count() == 0 and QuestionOption.query.count() == 0


def test_question_used_in_quiz_cannot_be_deleted(admin_client):
    from app.models.quiz import Quiz
    from app.models.quiz_question import QuizQuestion
    from tests.test_courses import make_course
    post_tf(admin_client)
    question = Question.query.first()
    course = make_course()
    quiz = Quiz(course_id=course.course_id, title='Q', time_limit_min=10, attempt_limit=1)
    db.session.add(quiz)
    db.session.commit()
    db.session.add(QuizQuestion(quiz_id=quiz.quiz_id, question_id=question.question_id, display_order=1, points=1))
    db.session.commit()
    response = admin_client.post(f'/admin/questions/{question.question_id}/delete', follow_redirects=True)
    assert b'used in a quiz' in response.data and Question.query.count() == 1


def test_student_view_has_no_answer_key(admin_client):
    post_mcq(admin_client)
    data = QuestionService.get_question_for_student(Question.query.first().question_id)
    assert 'is_correct' not in str(data)
    texts = []
    for option in data['options']:
        texts.append(option['text'])
    assert texts == ['3', '4', '5']


def test_students_cannot_use_the_question_bank(student_client):
    assert student_client.get('/admin/questions').status_code == 403
    assert student_client.post('/admin/questions/new?type=MCQ', data={}).status_code == 403
