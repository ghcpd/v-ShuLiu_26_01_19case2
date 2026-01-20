"""Tests for the API client.

This module tests that ApiClient properly loads configuration
from the centralized config module.
"""

import os
import unittest
from unittest import mock

from app.config import reset_config, load_config
from app.client import ApiClient


class TestApiClientConfiguration(unittest.TestCase):
    """Tests for ApiClient configuration loading."""
    
    def setUp(self):
        """Reset config before each test."""
        reset_config()
    
    def tearDown(self):
        """Reset config after each test."""
        reset_config()
    
    def test_client_uses_dev_config(self):
        """ApiClient uses dev configuration when APP_ENV=dev."""
        with mock.patch.dict(os.environ, {"APP_ENV": "dev"}):
            load_config()  # Prime the cache
            client = ApiClient()
            
            self.assertEqual(client.base_url, "https://dev-api.example.com/v1")
            self.assertEqual(client.timeout, 3)
            self.assertEqual(client.max_retries, 1)
    
    def test_client_uses_prod_config(self):
        """ApiClient uses prod configuration when APP_ENV=prod."""
        with mock.patch.dict(os.environ, {"APP_ENV": "prod"}):
            load_config()  # Prime the cache
            client = ApiClient()
            
            self.assertEqual(client.base_url, "https://api.example.com/v1")
            self.assertEqual(client.timeout, 10)
            self.assertEqual(client.max_retries, 3)
    
    def test_fetch_items_returns_data(self):
        """fetch_items() returns expected mock data."""
        with mock.patch.dict(os.environ, {"APP_ENV": "dev"}):
            load_config()
            client = ApiClient()
            items = client.fetch_items()
            
            self.assertEqual(len(items), 2)
            self.assertEqual(items[0]["id"], 1)
            self.assertEqual(items[0]["value"], 42)
            self.assertEqual(items[1]["id"], 2)
            self.assertEqual(items[1]["value"], 100)


if __name__ == "__main__":
    unittest.main()
