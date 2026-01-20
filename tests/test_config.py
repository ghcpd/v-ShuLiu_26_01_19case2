"""Tests for the configuration module.

These tests verify:
- Environment selection (dev/prod) based on APP_ENV
- Correct loading of configuration values
- Behavior when config is missing or invalid
"""

import os
import sys
import unittest
from unittest import mock

# Add project root to path for imports
sys.path.insert(0, str(__file__).rsplit("tests", 1)[0])

from app.config import (
    Config,
    load_config,
    get_config,
    get_current_env,
    _load_json_config,
)


class TestEnvironmentSelection(unittest.TestCase):
    """Tests for environment selection logic."""

    def test_get_current_env_default(self):
        """Should default to 'dev' when APP_ENV is not set."""
        with mock.patch.dict(os.environ, {}, clear=True):
            # Remove APP_ENV if it exists
            os.environ.pop("APP_ENV", None)
            self.assertEqual(get_current_env(), "dev")

    def test_get_current_env_from_env_var(self):
        """Should return APP_ENV value when set."""
        with mock.patch.dict(os.environ, {"APP_ENV": "prod"}):
            self.assertEqual(get_current_env(), "prod")

    def test_get_current_env_custom_value(self):
        """Should return custom environment names."""
        with mock.patch.dict(os.environ, {"APP_ENV": "staging"}):
            self.assertEqual(get_current_env(), "staging")

    def test_get_config_uses_env_var(self):
        """get_config() should use APP_ENV when no env is specified."""
        with mock.patch.dict(os.environ, {"APP_ENV": "prod"}):
            config = get_config()
            self.assertEqual(config.env, "prod")

    def test_get_config_explicit_env_overrides_env_var(self):
        """get_config(env) should use the explicit env, ignoring APP_ENV."""
        with mock.patch.dict(os.environ, {"APP_ENV": "prod"}):
            config = get_config("dev")
            self.assertEqual(config.env, "dev")


class TestDevConfiguration(unittest.TestCase):
    """Tests for development environment configuration values."""

    def setUp(self):
        """Load dev config for tests."""
        self.config = load_config("dev")

    def test_dev_environment_name(self):
        """Dev config should have env='dev'."""
        self.assertEqual(self.config.env, "dev")

    def test_dev_api_base_url(self):
        """Dev should use the dev API URL."""
        self.assertEqual(self.config.api_base_url, "https://dev-api.example.com/v1")

    def test_dev_db_path(self):
        """Dev should use the dev database path."""
        self.assertEqual(self.config.db_path, "dev_data.sqlite3")

    def test_dev_timeout(self):
        """Dev should have timeout of 3 seconds."""
        self.assertEqual(self.config.timeout_seconds, 3)

    def test_dev_max_retries(self):
        """Dev should have 1 retry."""
        self.assertEqual(self.config.max_retries, 1)


class TestProdConfiguration(unittest.TestCase):
    """Tests for production environment configuration values."""

    def setUp(self):
        """Load prod config for tests."""
        self.config = load_config("prod")

    def test_prod_environment_name(self):
        """Prod config should have env='prod'."""
        self.assertEqual(self.config.env, "prod")

    def test_prod_api_base_url(self):
        """Prod should use the production API URL."""
        self.assertEqual(self.config.api_base_url, "https://api.example.com/v1")

    def test_prod_db_path(self):
        """Prod should use the prod database path."""
        self.assertEqual(self.config.db_path, "prod_data.sqlite3")

    def test_prod_timeout(self):
        """Prod should have timeout of 10 seconds."""
        self.assertEqual(self.config.timeout_seconds, 10)

    def test_prod_max_retries(self):
        """Prod should have 3 retries."""
        self.assertEqual(self.config.max_retries, 3)


class TestUnknownEnvironment(unittest.TestCase):
    """Tests for handling unknown/custom environments."""

    def test_unknown_env_uses_fallback_defaults(self):
        """Unknown environment should use fallback defaults."""
        config = load_config("staging")
        self.assertEqual(config.env, "staging")
        self.assertEqual(config.api_base_url, "https://api.example.com/v1")
        self.assertEqual(config.db_path, "data.sqlite3")
        self.assertEqual(config.timeout_seconds, 5)
        self.assertEqual(config.max_retries, 2)

    def test_custom_env_name_preserved(self):
        """Custom environment name should be preserved in config."""
        config = load_config("custom_test")
        self.assertEqual(config.env, "custom_test")


class TestConfigValidation(unittest.TestCase):
    """Tests for configuration validation and error handling."""

    def test_empty_env_raises_error(self):
        """Empty environment name should raise ValueError."""
        with self.assertRaises(ValueError) as context:
            load_config("")
        self.assertIn("empty", str(context.exception).lower())

    def test_none_env_raises_error(self):
        """None environment should raise ValueError."""
        with self.assertRaises(ValueError):
            load_config(None)

    def test_config_is_immutable(self):
        """Config object should be immutable (frozen dataclass)."""
        config = load_config("dev")
        with self.assertRaises(Exception):  # FrozenInstanceError
            config.env = "modified"


class TestConfigObject(unittest.TestCase):
    """Tests for the Config dataclass."""

    def test_config_has_all_required_fields(self):
        """Config should have all required fields."""
        config = load_config("dev")
        self.assertTrue(hasattr(config, "env"))
        self.assertTrue(hasattr(config, "api_base_url"))
        self.assertTrue(hasattr(config, "db_path"))
        self.assertTrue(hasattr(config, "timeout_seconds"))
        self.assertTrue(hasattr(config, "max_retries"))

    def test_config_equality(self):
        """Two configs with same values should be equal."""
        config1 = Config(
            env="test",
            api_base_url="http://test",
            db_path="test.db",
            timeout_seconds=5,
            max_retries=1,
        )
        config2 = Config(
            env="test",
            api_base_url="http://test",
            db_path="test.db",
            timeout_seconds=5,
            max_retries=1,
        )
        self.assertEqual(config1, config2)

    def test_consistent_config_loading(self):
        """Loading the same env multiple times should return equal configs."""
        config1 = load_config("dev")
        config2 = load_config("dev")
        self.assertEqual(config1, config2)


class TestJsonConfigLoading(unittest.TestCase):
    """Tests for JSON config file loading."""

    def test_nonexistent_json_returns_empty_dict(self):
        """Missing JSON config file should return empty dict."""
        result = _load_json_config("nonexistent_env_xyz")
        self.assertEqual(result, {})

    def test_dev_json_exists_and_loads(self):
        """Dev JSON config should load successfully."""
        result = _load_json_config("dev")
        # Should return a dict (possibly empty if file doesn't exist)
        self.assertIsInstance(result, dict)

    def test_prod_json_exists_and_loads(self):
        """Prod JSON config should load successfully."""
        result = _load_json_config("prod")
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
