from flask import flash, redirect, render_template, request, url_for
from app.blueprints.admin_bp import admin_bp
from app.services.content_service import ContentService
from app.services.course_service import CourseService
from app.utils.decorators import role_required
from app.utils.errors import ValidationError


def back_to_content(course_id):
    return redirect(url_for('admin_bp.content_manage', course_id=course_id))


@admin_bp.route('/courses/<int:course_id>/content')
@role_required('admin')
def content_manage(course_id):
    return render_template('admin/content_manage.html', course=CourseService.get_course(course_id))


@admin_bp.route('/courses/<int:course_id>/chapters/new', methods=['GET', 'POST'])
@role_required('admin')
def chapter_new(course_id):
    course = CourseService.get_course(course_id)
    if request.method == 'POST':
        try:
            ContentService.create_chapter(course_id, request.form.get('title'), request.form.get('display_order'))
            flash('Chapter added.', 'success')
            return back_to_content(course_id)
        except ValidationError as error:
            flash(str(error), 'danger')
    default_order = ContentService.next_chapter_order(course_id)
    return render_template('admin/chapter_form.html', course=course, chapter=None,
                           values=request.form, default_order=default_order)


@admin_bp.route('/chapters/<int:chapter_id>/edit', methods=['GET', 'POST'])
@role_required('admin')
def chapter_edit(chapter_id):
    chapter = ContentService.get_chapter(chapter_id)
    if request.method == 'POST':
        try:
            ContentService.update_chapter(chapter_id, request.form.get('title'), request.form.get('display_order'))
            flash('Chapter updated.', 'success')
            return back_to_content(chapter.course_id)
        except ValidationError as error:
            flash(str(error), 'danger')
    return render_template('admin/chapter_form.html', course=chapter.course, chapter=chapter,
                           values=request.form, default_order=chapter.display_order)


@admin_bp.route('/chapters/<int:chapter_id>/delete', methods=['POST'])
@role_required('admin')
def chapter_delete(chapter_id):
    course_id = ContentService.delete_chapter(chapter_id)
    flash('Chapter deleted.', 'success')
    return back_to_content(course_id)


@admin_bp.route('/chapters/<int:chapter_id>/topics/new', methods=['GET', 'POST'])
@role_required('admin')
def topic_new(chapter_id):
    chapter = ContentService.get_chapter(chapter_id)
    if request.method == 'POST':
        try:
            ContentService.create_topic(chapter_id, request.form.get('title'), request.form.get('content'),
                                        request.form.get('display_order'))
            flash('Topic added.', 'success')
            return back_to_content(chapter.course_id)
        except ValidationError as error:
            flash(str(error), 'danger')
    default_order = ContentService.next_topic_order(chapter_id)
    return render_template('admin/topic_form.html', chapter=chapter, topic=None,
                           values=request.form, default_order=default_order)


@admin_bp.route('/topics/<int:topic_id>/edit', methods=['GET', 'POST'])
@role_required('admin')
def topic_edit(topic_id):
    topic = ContentService.get_topic(topic_id)
    if request.method == 'POST':
        try:
            ContentService.update_topic(topic_id, request.form.get('title'), request.form.get('content'),
                                        request.form.get('display_order'))
            flash('Topic updated.', 'success')
            return back_to_content(topic.chapter.course_id)
        except ValidationError as error:
            flash(str(error), 'danger')
    return render_template('admin/topic_form.html', chapter=topic.chapter, topic=topic,
                           values=request.form, default_order=topic.display_order)


@admin_bp.route('/topics/<int:topic_id>/delete', methods=['POST'])
@role_required('admin')
def topic_delete(topic_id):
    course_id = ContentService.delete_topic(topic_id)
    flash('Topic deleted.', 'success')
    return back_to_content(course_id)


@admin_bp.route('/topics/<int:topic_id>/resources/new', methods=['GET', 'POST'])
@role_required('admin')
def resource_new(topic_id):
    topic = ContentService.get_topic(topic_id)
    if request.method == 'POST':
        try:
            ContentService.create_resource(topic_id, request.form.get('title'), request.form.get('resource_type'),
                                           request.form.get('url'), request.files.get('file'))
            flash('Resource added.', 'success')
            return back_to_content(topic.chapter.course_id)
        except ValidationError as error:
            flash(str(error), 'danger')
    return render_template('admin/resource_form.html', topic=topic, resource=None, values=request.form)


@admin_bp.route('/resources/<int:resource_id>/edit', methods=['GET', 'POST'])
@role_required('admin')
def resource_edit(resource_id):
    resource = ContentService.get_resource(resource_id)
    if request.method == 'POST':
        try:
            ContentService.update_resource(resource_id, request.form.get('title'), request.form.get('resource_type'),
                                           request.form.get('url'), request.files.get('file'))
            flash('Resource updated.', 'success')
            return back_to_content(resource.topic.chapter.course_id)
        except ValidationError as error:
            flash(str(error), 'danger')
    return render_template('admin/resource_form.html', topic=resource.topic, resource=resource, values=request.form)


@admin_bp.route('/resources/<int:resource_id>/delete', methods=['POST'])
@role_required('admin')
def resource_delete(resource_id):
    course_id = ContentService.delete_resource(resource_id)
    flash('Resource deleted.', 'success')
    return back_to_content(course_id)
