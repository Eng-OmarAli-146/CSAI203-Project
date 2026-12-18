from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from app.services.attempt_service import AttemptService
from app.services.course_service import CourseService
from app.services.question_service import QuestionService
from app.services.quiz_service import QuizService
from app.utils.decorators import role_required
from app.utils.errors import ValidationError
from app.utils.search import normalize_search_term

quiz_bp = Blueprint('quiz_bp', __name__, url_prefix='/quizzes')


@quiz_bp.route('/')
@login_required
def index():
    if current_user.role == 'ADMIN':
        return render_template('admin/quizzes.html', quizzes=QuizService.list_quizzes())
    search = normalize_search_term(request.args.get('q', ''))
    course_id = request.args.get('course_id', type=int)
    state = request.args.get('state', '')
    rows = AttemptService.available_quizzes(current_user, search=search,
                                            course_id=course_id, state=state)
    return render_template('student/quizzes.html', rows=rows, search=search,
                           course_id=course_id, state=state,
                           courses=CourseService.list_active())


def question_rows(quiz, questions):
    links = {}
    if quiz:
        for link in quiz.quiz_questions:
            links[link.question_id] = link

    posted = None
    if request.method == 'POST':
        posted = request.form.getlist('question_ids')

    rows = []
    for question in questions:
        key = str(question.question_id)
        link = links.get(question.question_id)
        if posted is not None:
            points = request.form.get('points_' + key)
            if not points:
                points = question.points
            rows.append({'question': question, 'checked': key in posted,
                         'order': request.form.get('order_' + key, ''), 'points': points})
        elif link is not None:
            rows.append({'question': question, 'checked': True,
                         'order': link.display_order, 'points': link.points})
        else:
            rows.append({'question': question, 'checked': False,
                         'order': '', 'points': question.points})
    return rows


def builder(quiz):
    if request.method == 'POST':
        rows = []
        for question_id in request.form.getlist('question_ids'):
            rows.append({'question_id': question_id,
                         'order': request.form.get('order_' + question_id),
                         'points': request.form.get('points_' + question_id)})
        quiz_id = None
        if quiz:
            quiz_id = quiz.quiz_id
        try:
            QuizService.save_quiz(quiz_id, request.form.get('course_id'),
                                  request.form.get('title'), request.form.get('time_limit_min'),
                                  request.form.get('attempt_limit'), request.form.get('result_visibility'),
                                  request.form.get('auto_submit') == 'on', request.form.get('status'), rows)
            flash('Quiz saved.', 'success')
            return redirect(url_for('quiz_bp.index'))
        except ValidationError as error:
            flash(str(error), 'danger')

    locked = False
    if quiz and quiz.attempts:
        locked = True
    rows = question_rows(quiz, QuestionService.list_questions())
    return render_template('admin/quiz_builder.html', quiz=quiz, courses=CourseService.list_courses(),
                           rows=rows, values=request.form, locked=locked)


@quiz_bp.route('/new', methods=['GET', 'POST'])
@role_required('admin')
def quiz_new():
    return builder(None)


@quiz_bp.route('/<int:quiz_id>/edit', methods=['GET', 'POST'])
@role_required('admin')
def quiz_edit(quiz_id):
    return builder(QuizService.get_quiz(quiz_id))


@quiz_bp.route('/<int:quiz_id>/publish', methods=['POST'])
@role_required('admin')
def quiz_publish(quiz_id):
    try:
        QuizService.set_status(quiz_id, 'PUBLISHED')
        flash('Quiz published. Students can start it now.', 'success')
    except ValidationError as error:
        flash(str(error), 'danger')
    return redirect(url_for('quiz_bp.index'))


@quiz_bp.route('/<int:quiz_id>/unpublish', methods=['POST'])
@role_required('admin')
def quiz_unpublish(quiz_id):
    QuizService.set_status(quiz_id, 'DRAFT')
    flash('Quiz set to DRAFT. Students can not start it.', 'success')
    return redirect(url_for('quiz_bp.index'))


@quiz_bp.route('/<int:quiz_id>/delete', methods=['POST'])
@role_required('admin')
def quiz_delete(quiz_id):
    try:
        QuizService.delete_quiz(quiz_id)
        flash('Quiz deleted.', 'success')
    except ValidationError as error:
        flash(str(error), 'danger')
    return redirect(url_for('quiz_bp.index'))
