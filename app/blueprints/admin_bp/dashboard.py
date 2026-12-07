from flask import render_template
from app.blueprints.admin_bp import admin_bp
from app.services.announcement_service import AnnouncementService
from app.services.attempt_service import AttemptService, percent
from app.services.course_service import CourseService
from app.services.question_service import QuestionService
from app.services.quiz_service import QuizService
from app.services.user_service import UserService
from app.utils.decorators import role_required


@admin_bp.route('/')
@role_required('admin')
def dashboard():
    quizzes = QuizService.list_quizzes()
    attempts = AttemptService.results_for_admin()
    graded = []
    for attempt in attempts:
        if attempt.status in ('SUBMITTED', 'AUTO_SUBMITTED'):
            graded.append(attempt)

    average = None
    if graded:
        total = 0
        for attempt in graded:
            total = total + percent(attempt)
        average = round(total / len(graded))

    counts = {
        'students': len(UserService.list_students()),
        'courses': len(CourseService.list_courses()),
        'questions': len(QuestionService.list_questions()),
        'quizzes': len(quizzes),
        'attempts': len(attempts),
        'announcements': len(AnnouncementService.list_all()),
        'average': average,
    }

    drafts = []
    for quiz in quizzes:
        if quiz.status == 'DRAFT':
            drafts.append(quiz)
    return render_template('admin/dashboard.html', counts=counts, recent=attempts[:6], drafts=drafts, percent=percent)
