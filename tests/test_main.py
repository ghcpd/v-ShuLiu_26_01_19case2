"""Tests for the main service entry point."""

import os
import unittest
from unittest.mock import patch, MagicMock

from app.main import main


class TestMainFunction(unittest.TestCase):
    """Tests for the main service function."""

    @patch("app.main.storage")
    @patch("app.main.ApiClient")
    def test_main_runs_with_dev_environment(self, mock_client_class, mock_storage):
        """Main should run successfully with dev environment."""
        # Setup mocks
        mock_client = MagicMock()
        mock_client.fetch_items.return_value = [{"id": 1, "value": 42}]
        mock_client_class.return_value = mock_client

        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = (1,)
        mock_conn.execute.return_value = mock_cursor
        mock_storage.open_connection.return_value.__enter__.return_value = mock_conn

        # Run main with dev environment
        with patch.dict(os.environ, {"APP_ENV": "dev"}):
            main()

        # Verify client was created and called
        mock_client_class.assert_called_once()
        mock_client.fetch_items.assert_called_once()

        # Verify storage operations were called
        mock_storage.open_connection.assert_called_once()
        mock_storage.init_schema.assert_called_once_with(mock_conn)
        mock_storage.save_items.assert_called_once()

    @patch("app.main.storage")
    @patch("app.main.ApiClient")
    def test_main_runs_with_prod_environment(self, mock_client_class, mock_storage):
        """Main should run successfully with prod environment."""
        # Setup mocks
        mock_client = MagicMock()
        mock_client.fetch_items.return_value = [{"id": 1, "value": 42}]
        mock_client_class.return_value = mock_client

        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = (1,)
        mock_conn.execute.return_value = mock_cursor
        mock_storage.open_connection.return_value.__enter__.return_value = mock_conn

        # Run main with prod environment
        with patch.dict(os.environ, {"APP_ENV": "prod"}):
            main()

        # Verify operations were performed
        mock_client_class.assert_called_once()
        mock_client.fetch_items.assert_called_once()
        mock_storage.init_schema.assert_called_once()
        mock_storage.save_items.assert_called_once()

    @patch("app.main.storage")
    @patch("app.main.ApiClient")
    def test_main_passes_config_to_client(self, mock_client_class, mock_storage):
        """Main should pass configuration to the API client."""
        # Setup mocks
        mock_client = MagicMock()
        mock_client.fetch_items.return_value = []
        mock_client_class.return_value = mock_client

        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = (0,)
        mock_conn.execute.return_value = mock_cursor
        mock_storage.open_connection.return_value.__enter__.return_value = mock_conn

        # Run main
        with patch.dict(os.environ, {"APP_ENV": "dev"}):
            main()

        # Verify client was initialized with a Config object
        self.assertEqual(mock_client_class.call_count, 1)
        call_args = mock_client_class.call_args
        config_arg = call_args[0][0]

        # Check that it's a Config object with expected properties
        self.assertEqual(config_arg.env, "dev")
        self.assertEqual(config_arg.api_base_url, "https://dev-api.example.com/v1")
        self.assertEqual(config_arg.db_path, "dev_data.sqlite3")

    @patch("app.main.storage")
    @patch("app.main.ApiClient")
    def test_main_uses_correct_db_path(self, mock_client_class, mock_storage):
        """Main should use the correct database path from configuration."""
        # Setup mocks
        mock_client = MagicMock()
        mock_client.fetch_items.return_value = []
        mock_client_class.return_value = mock_client

        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = (0,)
        mock_conn.execute.return_value = mock_cursor
        mock_storage.open_connection.return_value.__enter__.return_value = mock_conn

        # Run main with prod environment
        with patch.dict(os.environ, {"APP_ENV": "prod"}):
            main()

        # Verify storage was opened with prod db path
        mock_storage.open_connection.assert_called_once_with("prod_data.sqlite3")


if __name__ == "__main__":
    unittest.main()
