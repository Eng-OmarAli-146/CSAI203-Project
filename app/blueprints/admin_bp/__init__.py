from flask import Blueprint

admin_bp = Blueprint('admin_bp', __name__, url_prefix='/admin')

from app.blueprints.admin_bp import dashboard, users, courses, content, questions
