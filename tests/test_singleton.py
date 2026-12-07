from app.core.db_singleton import DatabaseConnection
from app.extensions import db


def test_database_connection_is_a_singleton():
    first = DatabaseConnection()
    second = DatabaseConnection()

    assert first is second


def test_singleton_returns_shared_flask_database_objects(app):
    with app.app_context():
        connection = DatabaseConnection()

        assert connection.get_session() is db.session
        assert connection.get_engine() is db.engine
