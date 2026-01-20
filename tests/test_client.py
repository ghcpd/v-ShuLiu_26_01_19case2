"""Tests for API client functionality."""

import unittest
from unittest.mock import MagicMock

from app.client import ApiClient
from app.config import Config


class TestApiClient(unittest.TestCase):
    """Tests for the ApiClient class."""

    def test_client_initializes_with_config(self):
        """ApiClient should initialize with configuration values."""
        cfg = Config(
            env="dev",
            api_base_url="https://test-api.example.com/v2",
            db_path="test.db",
            timeout_seconds=7,
            max_retries=5,
        )

        client = ApiClient(cfg)

        self.assertEqual(client.base_url, "https://test-api.example.com/v2")
        self.assertEqual(client.timeout, 7)
        self.assertEqual(client.max_retries, 5)

    def test_client_uses_dev_config(self):
        """ApiClient with dev config should have dev settings."""
        from app.config import load_config

        cfg = load_config("dev")
        client = ApiClient(cfg)

        self.assertEqual(client.base_url, "https://dev-api.example.com/v1")
        self.assertEqual(client.timeout, 3)
        self.assertEqual(client.max_retries, 1)

    def test_client_uses_prod_config(self):
        """ApiClient with prod config should have prod settings."""
        from app.config import load_config

        cfg = load_config("prod")
        client = ApiClient(cfg)

        self.assertEqual(client.base_url, "https://api.example.com/v1")
        self.assertEqual(client.timeout, 10)
        self.assertEqual(client.max_retries, 3)

    def test_fetch_items_returns_data(self):
        """fetch_items should return a list of items."""
        cfg = Config(
            env="dev",
            api_base_url="https://test.example.com",
            db_path="test.db",
            timeout_seconds=5,
            max_retries=2,
        )
        client = ApiClient(cfg)

        items = client.fetch_items()

        self.assertIsInstance(items, list)
        self.assertGreater(len(items), 0)
        # Verify structure of items
        for item in items:
            self.assertIn("id", item)
            self.assertIn("value", item)

    def test_fetch_items_returns_consistent_data(self):
        """fetch_items should return consistent mocked data."""
        cfg = Config(
            env="dev",
            api_base_url="https://test.example.com",
            db_path="test.db",
            timeout_seconds=5,
            max_retries=2,
        )
        client = ApiClient(cfg)

        items1 = client.fetch_items()
        items2 = client.fetch_items()

        # Should return the same data structure each time
        self.assertEqual(len(items1), len(items2))


if __name__ == "__main__":
    unittest.main()
