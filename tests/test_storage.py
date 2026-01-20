"""Tests for the storage module."""

import sys
import unittest

# Add project root to path for imports
sys.path.insert(0, str(__file__).rsplit("tests", 1)[0])

from app import storage


class TestStorage(unittest.TestCase):
    """Tests for storage functionality."""

    def test_open_connection_returns_connection(self):
        """open_connection should return a usable connection."""
        with storage.open_connection("test.db") as conn:
            self.assertIsNotNone(conn)
            # Should be able to execute queries
            cur = conn.execute("SELECT 1")
            self.assertEqual(cur.fetchone()[0], 1)

    def test_init_schema_creates_table(self):
        """init_schema should create the items table."""
        with storage.open_connection("test.db") as conn:
            storage.init_schema(conn)
            # Verify table exists
            cur = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='items'"
            )
            self.assertEqual(cur.fetchone()[0], "items")

    def test_save_items_stores_data(self):
        """save_items should store items in the database."""
        items = [
            {"id": 1, "value": 100},
            {"id": 2, "value": 200},
        ]
        
        with storage.open_connection("test.db") as conn:
            storage.init_schema(conn)
            storage.save_items(conn, items)
            
            cur = conn.execute("SELECT COUNT(*) FROM items")
            count = cur.fetchone()[0]
            self.assertEqual(count, 2)

    def test_save_items_stores_correct_values(self):
        """save_items should store the correct values."""
        items = [{"id": 42, "value": 999}]
        
        with storage.open_connection("test.db") as conn:
            storage.init_schema(conn)
            storage.save_items(conn, items)
            
            cur = conn.execute("SELECT id, value FROM items WHERE id=42")
            row = cur.fetchone()
            self.assertEqual(row[0], 42)
            self.assertEqual(row[1], 999)


if __name__ == "__main__":
    unittest.main()
