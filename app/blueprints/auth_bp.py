from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_user, logout_user
from app.services.auth_service import AuthService
from app.utils.errors import ValidationError

auth_bp = Blueprint('auth_bp', __name__, url_prefix='/auth')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        email = request.form.get('email', '')
        login_as = request.form.get('login_as')
        try:
            user, token = AuthService.login(email, request.form.get('password'), login_as)
        except ValidationError as error:
            flash(str(error), 'danger')
            return render_template('login.html', email=email, login_as=login_as or 'student')
        session.clear()
        session['sid'] = token
        login_user(user)
        return redirect(url_for('index'))

    return render_template('login.html', email='', login_as='student')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        try:
            AuthService.register(request.form.get('name'), request.form.get('email'),
                                 request.form.get('password'), request.form.get('confirm_password'),
                                 request.form.get('account_type'), request.form.get('admin_code'))
            flash('Your account was created. You can log in now.', 'success')
            return redirect(url_for('auth_bp.login'))
        except ValidationError as error:
            flash(str(error), 'danger')
    return render_template('register.html', values=request.form)


@auth_bp.route('/logout', methods=['POST'])
def logout():
    AuthService.logout(session.get('sid'))
    logout_user()
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('auth_bp.login'))
