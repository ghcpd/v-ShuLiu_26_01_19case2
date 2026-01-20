"""Tests for the API client module.

These tests verify the client uses configuration correctly.
"""

import sys
import unittest
from unittest import mock

# Add project root to path for imports
sys.path.insert(0, str(__file__).rsplit("tests", 1)[0])

from app.client import ApiClient
from app.config import Config, load_config


class TestApiClientConfiguration(unittest.TestCase):
    """Tests for API client configuration handling."""

    def test_client_with_dev_config(self):
        """Client should use dev configuration values."""
        config = load_config("dev")
        client = ApiClient(config)
        
        self.assertEqual(client.base_url, "https://dev-api.example.com/v1")
        self.assertEqual(client.timeout, 3)
        self.assertEqual(client.max_retries, 1)

    def test_client_with_prod_config(self):
        """Client should use prod configuration values."""
        config = load_config("prod")
        client = ApiClient(config)
        
        self.assertEqual(client.base_url, "https://api.example.com/v1")
        self.assertEqual(client.timeout, 10)
        self.assertEqual(client.max_retries, 3)

    def test_client_with_custom_config(self):
        """Client should accept custom Config objects."""
        custom_config = Config(
            env="test",
            api_base_url="https://test-api.example.com",
            db_path="test.db",
            timeout_seconds=15,
            max_retries=5,
        )
        client = ApiClient(custom_config)
        
        self.assertEqual(client.base_url, "https://test-api.example.com")
        self.assertEqual(client.timeout, 15)
        self.assertEqual(client.max_retries, 5)

    def test_client_without_config_uses_env_var(self):
        """Client without config should use APP_ENV."""
        with mock.patch.dict("os.environ", {"APP_ENV": "prod"}):
            client = ApiClient()
            self.assertEqual(client.base_url, "https://api.example.com/v1")
            self.assertEqual(client.timeout, 10)
            self.assertEqual(client.max_retries, 3)


class TestApiClientFunctionality(unittest.TestCase):
    """Tests for API client functionality."""

    def test_fetch_items_returns_list(self):
        """fetch_items should return a list."""
        config = load_config("dev")
        client = ApiClient(config)
        items = client.fetch_items()
        
        self.assertIsInstance(items, list)

    def test_fetch_items_returns_expected_data(self):
        """fetch_items should return the mocked data."""
        config = load_config("dev")
        client = ApiClient(config)
        items = client.fetch_items()
        
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["id"], 1)
        self.assertEqual(items[0]["value"], 42)
        self.assertEqual(items[1]["id"], 2)
        self.assertEqual(items[1]["value"], 100)


if __name__ == "__main__":
    unittest.main()
