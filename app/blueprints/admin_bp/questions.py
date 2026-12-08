from flask import flash, redirect, render_template, request, url_for
from app.blueprints.admin_bp import admin_bp
from app.services.question_service import QuestionService
from app.utils.decorators import role_required
from app.utils.errors import ValidationError


def save_from_form(question_type, question_id=None):
    text = request.form.get('question_text')
    points = request.form.get('points')
    if question_type == 'MCQ':
        QuestionService.save_mcq(question_id, text, points, request.form.getlist('option_text'),
                                 request.form.get('correct_index'))
    else:
        QuestionService.save_true_false(question_id, text, points, request.form.get('correct_answer'))


def option_rows(question):
    rows = []
    if request.method == 'POST':
        correct = request.form.get('correct_index')
        texts = request.form.getlist('option_text')
        for index in range(len(texts)):
            rows.append({'text': texts[index], 'correct': str(index) == correct})
        return rows
    if question is not None:
        for option in question.options:
            rows.append({'text': option.option_text, 'correct': option.is_correct})
        return rows
    for index in range(4):
        rows.append({'text': '', 'correct': False})
    return rows


@admin_bp.route('/questions')
@role_required('admin')
def question_bank():
    question_type = request.args.get('type', '')
    search = request.args.get('q', '')
    questions = QuestionService.list_questions(question_type, search)
    return render_template('admin/question_bank.html', questions=questions,
                           question_type=question_type, search=search)


@admin_bp.route('/questions/new', methods=['GET', 'POST'])
@role_required('admin')
def question_new():
    question_type = request.args.get('type')
    if question_type not in QuestionService.TYPES:
        flash('Question type must be MCQ or True/False.', 'danger')
        return redirect(url_for('admin_bp.question_bank'))
    if request.method == 'POST':
        try:
            save_from_form(question_type)
            flash('Question saved.', 'success')
            return redirect(url_for('admin_bp.question_bank'))
        except ValidationError as error:
            flash(str(error), 'danger')
    return render_template('admin/question_form.html', question=None, question_type=question_type,
                           values=request.form, rows=option_rows(None))


@admin_bp.route('/questions/<int:question_id>/edit', methods=['GET', 'POST'])
@role_required('admin')
def question_edit(question_id):
    question = QuestionService.get_question(question_id)
    if request.method == 'POST':
        try:
            save_from_form(question.question_type, question_id)
            flash('Question updated.', 'success')
            return redirect(url_for('admin_bp.question_bank'))
        except ValidationError as error:
            flash(str(error), 'danger')
    return render_template('admin/question_form.html', question=question, question_type=question.question_type,
                           values=request.form, rows=option_rows(question))


@admin_bp.route('/questions/<int:question_id>/delete', methods=['POST'])
@role_required('admin')
def question_delete(question_id):
    try:
        QuestionService.delete_question(question_id)
        flash('Question deleted.', 'success')
    except ValidationError as error:
        flash(str(error), 'danger')
    return redirect(url_for('admin_bp.question_bank'))
