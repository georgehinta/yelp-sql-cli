"""Database connection for yelp_app.py.

The app was written for Microsoft SQL Server through pymssql. That server was a
course server and is gone, so this module also lets the same code run on a
local SQLite file:

- If YELP_DB_HOST is set, connect to SQL Server with pymssql (the original setup).
- Otherwise open the SQLite file in YELP_DB_PATH (default: yelp.db next to this file).

The SQLite connection mimics the small part of pymssql the app uses:
cursor(as_dict=True), %s placeholders, the dbo. schema prefix and GETDATE().
"""

import os
import re
import sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SQLITE_PATH = os.path.join(HERE, "yelp.db")


def translate(query):
    """Turn the app's SQL Server flavoured SQL into SQLite SQL."""
    query = query.replace("%s", "?")
    query = re.sub(r"\bdbo\.", "", query)
    query = re.sub(r"(?i)\bGETDATE\(\)", "datetime('now', 'localtime')", query)
    return query


class SQLiteCursor:
    def __init__(self, cursor, as_dict):
        self._cursor = cursor
        self._as_dict = as_dict

    def execute(self, query, params=()):
        self._cursor.execute(translate(query), tuple(params))
        return self

    def _row(self, row):
        if row is None or not self._as_dict:
            return row
        return dict(row)

    def fetchone(self):
        return self._row(self._cursor.fetchone())

    def fetchall(self):
        return [self._row(r) for r in self._cursor.fetchall()]


class SQLiteConnection:
    def __init__(self, path):
        if not os.path.exists(path):
            raise FileNotFoundError(f"{path} not found. Run: python setup_db.py")
        self._conn = sqlite3.connect(path)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")

    def cursor(self, as_dict=False):
        return SQLiteCursor(self._conn.cursor(), as_dict)

    def commit(self):
        self._conn.commit()

    def close(self):
        self._conn.close()


def connect():
    if os.environ.get("YELP_DB_HOST"):
        import pymssql
        return pymssql.connect(
            host=os.environ["YELP_DB_HOST"],
            user=os.environ["YELP_DB_USER"],
            password=os.environ["YELP_DB_PASSWORD"],
            database=os.environ["YELP_DB_NAME"],
        )
    return SQLiteConnection(os.environ.get("YELP_DB_PATH", DEFAULT_SQLITE_PATH))
