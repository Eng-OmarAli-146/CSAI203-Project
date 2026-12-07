from functools import wraps
from flask import abort, flash, redirect, url_for
from flask_login import current_user


def role_required(role):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Please log in to continue.', 'warning')
                return redirect(url_for('auth_bp.login'))
            if current_user.role.lower() != role.lower():
                abort(403)
            return view(*args, **kwargs)
        return wrapper
    return decorator
