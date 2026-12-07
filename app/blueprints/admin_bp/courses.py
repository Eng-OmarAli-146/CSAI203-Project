from flask import flash, redirect, render_template, request, url_for
from app.blueprints.admin_bp import admin_bp
from app.services.course_service import CourseService
from app.utils.decorators import role_required
from app.utils.errors import ValidationError


@admin_bp.route('/courses')
@role_required('admin')
def courses_list():
    return render_template('admin/courses.html', courses=CourseService.list_courses())


@admin_bp.route('/courses/new', methods=['GET', 'POST'])
@role_required('admin')
def course_new():
    if request.method == 'POST':
        try:
            CourseService.create_course(request.form.get('title'), request.form.get('description'),
                                        request.form.get('status'))
            flash('Course created.', 'success')
            return redirect(url_for('admin_bp.courses_list'))
        except ValidationError as error:
            flash(str(error), 'danger')
    return render_template('admin/course_form.html', course=None, values=request.form)


@admin_bp.route('/courses/<int:course_id>/edit', methods=['GET', 'POST'])
@role_required('admin')
def course_edit(course_id):
    course = CourseService.get_course(course_id)
    if request.method == 'POST':
        try:
            CourseService.update_course(course_id, request.form.get('title'), request.form.get('description'),
                                        request.form.get('status'))
            flash('Course updated.', 'success')
            return redirect(url_for('admin_bp.courses_list'))
        except ValidationError as error:
            flash(str(error), 'danger')
    return render_template('admin/course_form.html', course=course, values=request.form)


@admin_bp.route('/courses/<int:course_id>/delete', methods=['POST'])
@role_required('admin')
def course_delete(course_id):
    try:
        CourseService.delete_course(course_id)
        flash('Course deleted.', 'success')
    except ValidationError as error:
        flash(str(error), 'danger')
    return redirect(url_for('admin_bp.courses_list'))
