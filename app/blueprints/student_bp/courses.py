from flask import render_template, request
from app.blueprints.student_bp import student_bp
from app.services.course_service import CourseService
from app.utils.decorators import role_required
from app.utils.search import normalize_search_term


@student_bp.route('/courses')
@role_required('student')
def courses_list():
    search = normalize_search_term(request.args.get('q', ''))
    return render_template('student/courses.html', courses=CourseService.list_active(search), search=search)
