"""Compare documented SQLite DDL with the schema created by the ORM.

This does not prove behavioral correctness, migration safety or compatibility with
other database engines. Compare each independently-created in-memory database.
"""
import sqlite3
from pathlib import Path

import pytest

from app.extensions import db

SCHEMA = Path(__file__).resolve().parents[1] / 'database' / 'schema.sql'


@pytest.fixture
def documented_database():
    connection = sqlite3.connect(':memory:')
    connection.executescript(SCHEMA.read_text(encoding='utf-8'))
    yield connection
    connection.close()


def tables(cursor):
    return sorted(row[0] for row in cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
    ))


def column_details(cursor, table):
    # cid is presentation order; the rest covers name, type, nullability,
    # server default and primary-key ordinal.
    return [tuple(row[1:6]) for row in cursor.execute(f'PRAGMA table_info("{table}")')]


def foreign_keys(cursor, table):
    # Ignore SQLite's unstable local FK id and sequence for these single-column FKs.
    return sorted(tuple(row[2:8]) for row in cursor.execute(f'PRAGMA foreign_key_list("{table}")'))


def unique_indexes(cursor, table):
    # Index names differ for implicit constraints, so compare their columns.
    indexes = [row[1] for row in cursor.execute(f'PRAGMA index_list("{table}")') if row[2]]
    return sorted(tuple(row[2] for row in cursor.execute(f'PRAGMA index_info("{index}")'))
                  for index in indexes)


def test_sqlite_schema_matches_documented_tables_columns_foreign_keys_and_uniqueness(app, documented_database):
    documented = documented_database.cursor()
    with db.engine.connect() as connection:
        raw = connection.connection.cursor()
        names = tables(documented)
        assert names == tables(raw)
        for table in names:
            assert column_details(documented, table) == column_details(raw, table), table
            assert foreign_keys(documented, table) == foreign_keys(raw, table), table
            assert unique_indexes(documented, table) == unique_indexes(raw, table), table
