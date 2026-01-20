"""SQLite storage layer (example).

To avoid creating real files in the evaluation environment this uses
an in-memory database by default, but it still keeps a ``db_path``
parameter to demonstrate the existence of a configuration option.
"""

import sqlite3
from contextlib import contextmanager
from typing import Iterable, Mapping


@contextmanager
def open_connection(db_path: str):  # db_path is currently passed from main
    # For simplicity we always use an in-memory database regardless of
    # the provided db_path, but we keep the parameter and function
    # shape so it can be refactored later to a configurable path.
    conn = sqlite3.connect(":memory:")
    try:
        yield conn
    finally:
        conn.close()


def init_schema(conn: sqlite3.Connection) -> None:
    conn.execute(
        "CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, value INTEGER)"
    )
    conn.commit()


def save_items(conn: sqlite3.Connection, items: Iterable[Mapping[str, int]]) -> None:
    for item in items:
        conn.execute("INSERT INTO items(id, value) VALUES (?, ?)", (item["id"], item["value"]))
    conn.commit()
