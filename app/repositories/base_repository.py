from app.core.db_singleton import DatabaseConnection


class BaseRepository:

    def __init__(self):
        self.db = DatabaseConnection().get_session()

    def add(self, obj):
        self.db.add(obj)

    def delete(self, obj):
        self.db.delete(obj)

    def commit(self):
        self.db.commit()

    def rollback(self):
        self.db.rollback()
