from flask import render_template, request
from app.blueprints.student_bp import student_bp
from app.services.content_service import ContentService
from app.services.course_service import CourseService
from app.services.resource_access import ResourceAccessAdapter
from app.utils.decorators import role_required
from app.utils.search import normalize_search_term


@student_bp.route('/courses/<int:course_id>')
@role_required('student')
def course_view(course_id):
    course = CourseService.get_active_course(course_id)
    return render_template('student/course_view.html', course=course)


@student_bp.route('/content/search')
@role_required('student')
def content_search():
    search = normalize_search_term(request.args.get('q', ''))
    results = ContentService.search_student_content(search)
    return render_template('student/content_search.html', search=search,
                           topics=results['topics'], resources=results['resources'])


@student_bp.route('/topics/<int:topic_id>')
@role_required('student')
def topic_view(topic_id):
    return render_template('student/topic_view.html', topic=ContentService.get_topic_for_student(topic_id))


@student_bp.route('/resources/<int:resource_id>/open')
@role_required('student')
def resource_open(resource_id):
    resource = ContentService.get_resource_for_student(resource_id)
    return ResourceAccessAdapter.open(resource)
