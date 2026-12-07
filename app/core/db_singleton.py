from app.extensions import db


class DatabaseConnection:

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
        return cls._instance

    def get_session(self):
        return db.session

    def get_engine(self):
        return db.engine
