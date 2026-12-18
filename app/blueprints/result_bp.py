from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from app.services.attempt_service import AttemptService, percent
from app.services.quiz_service import QuizService
from app.utils.decorators import role_required
from app.utils.search import normalize_search_term

result_bp = Blueprint('result_bp', __name__, url_prefix='/results')


@result_bp.route('/')
@login_required
def index():
    search = normalize_search_term(request.args.get('q', ''))
    status = request.args.get('status', '')
    if current_user.role == 'ADMIN':
        quiz_id = request.args.get('quiz_id', type=int)
        return render_template('admin/results.html',
                               attempts=AttemptService.results_for_admin(quiz_id, search, status),
                               stats=AttemptService.quiz_statistics(), quizzes=QuizService.list_quizzes(),
                               quiz_id=quiz_id, search=search, status=status, percent=percent)
    return render_template('student/results.html',
                           rows=AttemptService.results_for_student(current_user, search, status),
                           search=search, status=status, percent=percent)


@result_bp.route('/<int:attempt_id>')
@role_required('student')
def detail(attempt_id):
    attempt, rows = AttemptService.result_detail(attempt_id, current_user)
    return render_template('student/result_detail.html', attempt=attempt, rows=rows, percent=percent)


@result_bp.route('/quiz/<int:quiz_id>/release', methods=['POST'])
@role_required('admin')
def release(quiz_id):
    QuizService.release_results(quiz_id)
    flash('Results released. Students can see their scores now.', 'success')
    return redirect(url_for('result_bp.index'))
