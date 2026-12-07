from flask import render_template
from flask_login import current_user
from app.blueprints.student_bp import student_bp
from app.services.announcement_service import AnnouncementService
from app.services.attempt_service import AttemptService, percent
from app.services.course_service import CourseService
from app.utils.decorators import role_required


@student_bp.route('/')
@role_required('student')
def dashboard():
    courses = CourseService.list_active()
    open_quizzes = []
    for row in AttemptService.available_quizzes(current_user):
        if row['left'] > 0 or row['running']:
            open_quizzes.append(row)

    results = AttemptService.results_for_student(current_user)
    shown = []
    for row in results:
        if row['visible'] and row['attempt'].status in ('SUBMITTED', 'AUTO_SUBMITTED'):
            shown.append(row['attempt'])

    average = None
    if shown:
        total = 0
        for attempt in shown:
            total = total + percent(attempt)
        average = round(total / len(shown))

    stats = {'courses': len(courses), 'open_quizzes': len(open_quizzes), 'completed': len(results),
             'average': average}
    return render_template('student/dashboard.html', courses=courses, quiz_rows=open_quizzes[:4], stats=stats,
                           announcements=AnnouncementService.list_published()[:3])
