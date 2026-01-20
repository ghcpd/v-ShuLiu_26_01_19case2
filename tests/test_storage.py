"""Tests for the storage module."""

import unittest

from app import storage


class TestStorage(unittest.TestCase):
    """Tests for the storage module."""
    
    def test_open_connection(self):
        """open_connection() returns a usable connection."""
        with storage.open_connection("test.db") as conn:
            self.assertIsNotNone(conn)
            # Verify we can execute queries
            cur = conn.execute("SELECT 1")
            self.assertEqual(cur.fetchone()[0], 1)
    
    def test_init_schema_creates_table(self):
        """init_schema() creates the items table."""
        with storage.open_connection("test.db") as conn:
            storage.init_schema(conn)
            
            # Verify table exists
            cur = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='items'"
            )
            self.assertEqual(cur.fetchone()[0], "items")
    
    def test_save_items(self):
        """save_items() inserts items into the database."""
        items = [
            {"id": 1, "value": 42},
            {"id": 2, "value": 100},
        ]
        
        with storage.open_connection("test.db") as conn:
            storage.init_schema(conn)
            storage.save_items(conn, items)
            
            # Verify items were inserted
            cur = conn.execute("SELECT COUNT(*) FROM items")
            self.assertEqual(cur.fetchone()[0], 2)
            
            # Verify values
            cur = conn.execute("SELECT id, value FROM items ORDER BY id")
            rows = cur.fetchall()
            self.assertEqual(rows[0], (1, 42))
            self.assertEqual(rows[1], (2, 100))
    
    def test_save_empty_items(self):
        """save_items() handles empty list gracefully."""
        with storage.open_connection("test.db") as conn:
            storage.init_schema(conn)
            storage.save_items(conn, [])
            
            cur = conn.execute("SELECT COUNT(*) FROM items")
            self.assertEqual(cur.fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
