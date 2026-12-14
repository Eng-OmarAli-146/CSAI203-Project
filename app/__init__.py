import os
from flask import Flask, redirect, render_template, session, url_for
from flask_login import current_user
from sqlalchemy import event, inspect, text
from sqlalchemy.engine import Engine

from config import Config
from app.extensions import db, login_manager, csrf
from app.utils.errors import NotFoundError


@event.listens_for(Engine, 'connect')
def turn_on_foreign_keys(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute('PRAGMA foreign_keys=ON')
    cursor.close()


def upgrade_database():
    columns = []
    for column in inspect(db.engine).get_columns('quiz_attempts'):
        columns.append(column['name'])
    if 'paused_at' not in columns:
        with db.engine.begin() as connection:
            connection.execute(text('ALTER TABLE quiz_attempts ADD COLUMN paused_at DATETIME'))


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    if app.config.get('PRODUCTION'):
        if not app.config.get('SECRET_KEY') or app.config['SECRET_KEY'] == 'dev-secret-change-me':
            raise RuntimeError('A non-default SECRET_KEY is required in production.')
        if not app.config.get('ADMIN_SIGNUP_CODE') or app.config['ADMIN_SIGNUP_CODE'] == 'admin146@':
            raise RuntimeError('A non-default ADMIN_SIGNUP_CODE is required in production.')
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth_bp.login'
    login_manager.login_message_category = 'warning'

    from app import models
    with app.app_context():
        db.create_all()
        upgrade_database()
    from app.services.auth_service import AuthService

    @login_manager.user_loader
    def load_user(user_id):
        return AuthService.get_user_from_session(session.get('sid'), int(user_id))

    from app.blueprints.auth_bp import auth_bp
    from app.blueprints.admin_bp import admin_bp
    from app.blueprints.student_bp import student_bp
    from app.blueprints.quiz_bp import quiz_bp
    from app.blueprints.attempt_bp import attempt_bp
    from app.blueprints.result_bp import result_bp
    from app.blueprints.announcement_bp import announcement_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(quiz_bp)
    app.register_blueprint(attempt_bp)
    app.register_blueprint(result_bp)
    app.register_blueprint(announcement_bp)

    @app.route('/')
    def index():
        if not current_user.is_authenticated:
            return redirect(url_for('auth_bp.login'))
        if current_user.role == 'ADMIN':
            return redirect(url_for('admin_bp.dashboard'))
        return redirect(url_for('student_bp.dashboard'))

    def show_error(code, message):
        return render_template('error.html', code=code, message=message), code

    @app.errorhandler(403)
    def forbidden(error):
        return show_error(403, 'You do not have permission to open this page.')

    @app.errorhandler(404)
    def not_found(error):
        return show_error(404, 'The page you asked for was not found.')

    @app.errorhandler(NotFoundError)
    def service_not_found(error):
        return show_error(404, str(error))

    @app.errorhandler(413)
    def too_large(error):
        return show_error(413, 'The uploaded file is too large (10 MB at most).')

    @app.errorhandler(500)
    def server_error(error):
        return show_error(500, 'Something went wrong on the server. Please try again.')

    @app.cli.command('init-db')
    def init_db():
        db.create_all()
        print('Database tables created.')

    return app
