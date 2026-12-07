from flask import flash, redirect, render_template, request, url_for
from app.blueprints.admin_bp import admin_bp
from app.services.user_service import UserService
from app.utils.decorators import role_required
from app.utils.errors import ValidationError


@admin_bp.route('/users')
@role_required('admin')
def users_list():
    return render_template('admin/users.html', students=UserService.list_students())


@admin_bp.route('/users/new', methods=['GET', 'POST'])
@role_required('admin')
def user_new():
    if request.method == 'POST':
        try:
            UserService.create_student(request.form.get('name'), request.form.get('email'),
                                       request.form.get('password'))
            flash('Student account created.', 'success')
            return redirect(url_for('admin_bp.users_list'))
        except ValidationError as error:
            flash(str(error), 'danger')
    return render_template('admin/user_form.html', student=None, values=request.form)


@admin_bp.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
@role_required('admin')
def user_edit(user_id):
    student = UserService.get_student(user_id)
    if request.method == 'POST':
        try:
            UserService.update_student(user_id, request.form.get('name'), request.form.get('email'),
                                       request.form.get('password'))
            flash('Student account updated.', 'success')
            return redirect(url_for('admin_bp.users_list'))
        except ValidationError as error:
            flash(str(error), 'danger')
    return render_template('admin/user_form.html', student=student, values=request.form)


@admin_bp.route('/users/<int:user_id>/deactivate', methods=['POST'])
@role_required('admin')
def user_deactivate(user_id):
    UserService.set_active(user_id, False)
    flash('Student account deactivated.', 'success')
    return redirect(url_for('admin_bp.users_list'))


@admin_bp.route('/users/<int:user_id>/activate', methods=['POST'])
@role_required('admin')
def user_activate(user_id):
    UserService.set_active(user_id, True)
    flash('Student account activated.', 'success')
    return redirect(url_for('admin_bp.users_list'))
