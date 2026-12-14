from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user
from app.services.attempt_service import AttemptService
from app.utils.decorators import role_required
from app.utils.errors import ValidationError

attempt_bp = Blueprint('attempt_bp', __name__, url_prefix='/attempt')


def read_answers():
    answers = {}
    for key, value in request.form.items():
        if key.startswith('q_'):
            try:
                answers[int(key[2:])] = int(value)
            except ValueError:
                pass
    return answers


@attempt_bp.route('/start/<int:quiz_id>', methods=['POST'])
@role_required('student')
def start(quiz_id):
    try:
        attempt = AttemptService.start_quiz(current_user, quiz_id)
    except ValidationError as error:
        flash(str(error), 'danger')
        return redirect(url_for('quiz_bp.index'))
    return redirect(url_for('attempt_bp.attempt_page', attempt_id=attempt.attempt_id))


@attempt_bp.route('/<int:attempt_id>')
@role_required('student')
def attempt_page(attempt_id):
    attempt = AttemptService.get_attempt(attempt_id, current_user)
    if attempt.status != 'IN_PROGRESS':
        flash('Time is over. Your saved answers were handled by the quiz rules.', 'warning')
        return redirect(url_for('result_bp.index'))
    AttemptService.resume_if_paused(attempt)
    questions, seconds_left = AttemptService.attempt_page(attempt)
    return render_template('student/quiz_attempt.html', attempt=attempt, questions=questions,
                           seconds_left=seconds_left, hide_sidebar=True)


@attempt_bp.route('/<int:attempt_id>/save', methods=['POST'])
@role_required('student')
def save(attempt_id):
    attempt = AttemptService.get_attempt(attempt_id, current_user)
    try:
        AttemptService.save_answers(attempt, read_answers())
    except ValidationError as error:
        return jsonify({'saved': False, 'error': str(error)}), 409
    return jsonify({'saved': True})


@attempt_bp.route('/<int:attempt_id>/hold', methods=['POST'])
@role_required('student')
def hold(attempt_id):
    attempt = AttemptService.get_attempt(attempt_id, current_user)
    AttemptService.hold(attempt)
    if attempt.status == 'IN_PROGRESS':
        flash('Quiz on hold. The timer is stopped until you press Resume.', 'info')
        return redirect(url_for('quiz_bp.index'))
    flash('This attempt has already finished and cannot be put on hold.', 'warning')
    return redirect(url_for('result_bp.index'))


@attempt_bp.route('/<int:attempt_id>/submit', methods=['POST'])
@role_required('student')
def submit(attempt_id):
    try:
        attempt = AttemptService.submit(attempt_id, current_user, read_answers(),
                                        request.form.get('time_over') == '1')
    except ValidationError as error:
        flash(str(error), 'danger')
        return redirect(url_for('attempt_bp.attempt_page', attempt_id=attempt_id))
    if attempt.status == 'SUBMITTED':
        flash('Your answers were submitted.', 'success')
    else:
        flash('Time was over. Your saved answers were handled by the quiz rules.', 'warning')
    return redirect(url_for('result_bp.index'))
