from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from app.services.announcement_service import AnnouncementService
from app.utils.decorators import role_required
from app.utils.errors import ValidationError
from app.utils.search import normalize_search_term

announcement_bp = Blueprint('announcement_bp', __name__, url_prefix='/announcements')


@announcement_bp.route('/')
@login_required
def index():
    search = normalize_search_term(request.args.get('q', ''))
    if current_user.role == 'ADMIN':
        status = request.args.get('status', '')
        announcements = AnnouncementService.list_all(search, status)
    else:
        # A status query supplied by a Student can never reveal a draft.
        status = ''
        announcements = AnnouncementService.list_published(search)
    return render_template('announcements.html', announcements=announcements,
                           search=search, status=status)


def form_page(announcement):
    if request.method == 'POST':
        announcement_id = None
        if announcement:
            announcement_id = announcement.announcement_id
        try:
            AnnouncementService.save(announcement_id, current_user, request.form.get('title'),
                                     request.form.get('message'), request.form.get('status'))
            flash('Announcement saved.', 'success')
            return redirect(url_for('announcement_bp.index'))
        except ValidationError as error:
            flash(str(error), 'danger')
    return render_template('admin/announcement_form.html', announcement=announcement, values=request.form)


@announcement_bp.route('/new', methods=['GET', 'POST'])
@role_required('admin')
def announcement_new():
    return form_page(None)


@announcement_bp.route('/<int:announcement_id>/edit', methods=['GET', 'POST'])
@role_required('admin')
def announcement_edit(announcement_id):
    return form_page(AnnouncementService.get(announcement_id))


@announcement_bp.route('/<int:announcement_id>/delete', methods=['POST'])
@role_required('admin')
def announcement_delete(announcement_id):
    AnnouncementService.delete(announcement_id)
    flash('Announcement deleted.', 'success')
    return redirect(url_for('announcement_bp.index'))
