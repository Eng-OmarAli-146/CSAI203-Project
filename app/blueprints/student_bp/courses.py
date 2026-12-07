from flask import render_template
from app.blueprints.student_bp import student_bp
from app.services.course_service import CourseService
from app.utils.decorators import role_required


@student_bp.route('/courses')
@role_required('student')
def courses_list():
    return render_template('student/courses.html', courses=CourseService.list_active())
