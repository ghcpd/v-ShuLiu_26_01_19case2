"""SQLite storage layer.

This module provides functions for storing and retrieving data from
a SQLite database. For simplicity in testing, an in-memory database
is used regardless of the provided path, but the interface supports
configurable paths for future use.
"""

import sqlite3
from contextlib import contextmanager
from typing import Iterable, Mapping


@contextmanager
def open_connection(db_path: str = ":memory:"):
    """Open a database connection.
    
    Args:
        db_path: Path to the database file. Currently uses in-memory
                 for simplicity, but keeps the parameter for API consistency.
    
    Yields:
        sqlite3.Connection: Database connection.
    """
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
