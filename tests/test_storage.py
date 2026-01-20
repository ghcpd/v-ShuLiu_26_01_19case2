"""Tests for storage functionality."""

import unittest
import sqlite3

from app import storage


class TestStorage(unittest.TestCase):
    """Tests for the storage module."""

    def test_open_connection_creates_connection(self):
        """open_connection should create a valid SQLite connection."""
        with storage.open_connection("test.db") as conn:
            self.assertIsInstance(conn, sqlite3.Connection)

    def test_init_schema_creates_table(self):
        """init_schema should create the items table."""
        with storage.open_connection(":memory:") as conn:
            storage.init_schema(conn)

            # Verify table exists
            cursor = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='items'"
            )
            result = cursor.fetchone()
            self.assertIsNotNone(result)
            self.assertEqual(result[0], "items")

    def test_save_items_stores_data(self):
        """save_items should store items in the database."""
        with storage.open_connection(":memory:") as conn:
            storage.init_schema(conn)

            items = [
                {"id": 1, "value": 42},
                {"id": 2, "value": 100},
            ]
            storage.save_items(conn, items)

            # Verify items were saved
            cursor = conn.execute("SELECT id, value FROM items ORDER BY id")
            results = cursor.fetchall()

            self.assertEqual(len(results), 2)
            self.assertEqual(results[0], (1, 42))
            self.assertEqual(results[1], (2, 100))

    def test_save_empty_items_list(self):
        """save_items should handle empty list without error."""
        with storage.open_connection(":memory:") as conn:
            storage.init_schema(conn)
            storage.save_items(conn, [])

            # Verify no items were saved
            cursor = conn.execute("SELECT COUNT(*) FROM items")
            count = cursor.fetchone()[0]
            self.assertEqual(count, 0)

    def test_multiple_save_operations(self):
        """Multiple save operations should accumulate data."""
        with storage.open_connection(":memory:") as conn:
            storage.init_schema(conn)

            # Save first batch
            storage.save_items(conn, [{"id": 1, "value": 10}])

            # Save second batch
            storage.save_items(conn, [{"id": 2, "value": 20}])

            # Verify both batches were saved
            cursor = conn.execute("SELECT COUNT(*) FROM items")
            count = cursor.fetchone()[0]
            self.assertEqual(count, 2)


if __name__ == "__main__":
    unittest.main()
