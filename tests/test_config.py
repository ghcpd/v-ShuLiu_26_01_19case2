"""Tests for the configuration module.

This module tests:
- Environment selection via APP_ENV
- Loading configuration for dev/prod environments
- Correct values for all configuration fields
- Error handling for invalid configurations
"""

import os
import unittest
from unittest import mock

from app.config import (
    AppConfig,
    ConfigError,
    load_config,
    get_config,
    get_env,
    reset_config,
)


class TestGetEnv(unittest.TestCase):
    """Tests for the get_env() function."""
    
    def setUp(self):
        """Reset config and save original environment."""
        reset_config()
        self.original_env = os.environ.get("APP_ENV")
    
    def tearDown(self):
        """Restore original environment."""
        reset_config()
        if self.original_env is not None:
            os.environ["APP_ENV"] = self.original_env
        elif "APP_ENV" in os.environ:
            del os.environ["APP_ENV"]
    
    def test_get_env_default(self):
        """When APP_ENV is not set, default to 'dev'."""
        if "APP_ENV" in os.environ:
            del os.environ["APP_ENV"]
        self.assertEqual(get_env(), "dev")
    
    def test_get_env_dev(self):
        """When APP_ENV=dev, return 'dev'."""
        os.environ["APP_ENV"] = "dev"
        self.assertEqual(get_env(), "dev")
    
    def test_get_env_prod(self):
        """When APP_ENV=prod, return 'prod'."""
        os.environ["APP_ENV"] = "prod"
        self.assertEqual(get_env(), "prod")
    
    def test_get_env_custom(self):
        """When APP_ENV is set to custom value, return that value."""
        os.environ["APP_ENV"] = "staging"
        self.assertEqual(get_env(), "staging")


class TestLoadConfigDev(unittest.TestCase):
    """Tests for loading dev environment configuration."""
    
    def setUp(self):
        reset_config()
    
    def tearDown(self):
        reset_config()
    
    def test_load_dev_config_explicit(self):
        """Loading config with env='dev' returns dev settings."""
        config = load_config("dev", use_cache=False)
        
        self.assertEqual(config.env, "dev")
        self.assertEqual(config.api_base_url, "https://dev-api.example.com/v1")
        self.assertEqual(config.db_path, "dev_data.sqlite3")
        self.assertEqual(config.timeout_seconds, 3)
        self.assertEqual(config.max_retries, 1)
    
    def test_load_dev_config_via_env_var(self):
        """Loading config with APP_ENV=dev returns dev settings."""
        with mock.patch.dict(os.environ, {"APP_ENV": "dev"}):
            config = load_config(use_cache=False)
            
            self.assertEqual(config.env, "dev")
            self.assertEqual(config.api_base_url, "https://dev-api.example.com/v1")
            self.assertEqual(config.db_path, "dev_data.sqlite3")
            self.assertEqual(config.timeout_seconds, 3)
            self.assertEqual(config.max_retries, 1)


class TestLoadConfigProd(unittest.TestCase):
    """Tests for loading prod environment configuration."""
    
    def setUp(self):
        reset_config()
    
    def tearDown(self):
        reset_config()
    
    def test_load_prod_config_explicit(self):
        """Loading config with env='prod' returns prod settings."""
        config = load_config("prod", use_cache=False)
        
        self.assertEqual(config.env, "prod")
        self.assertEqual(config.api_base_url, "https://api.example.com/v1")
        self.assertEqual(config.db_path, "prod_data.sqlite3")
        self.assertEqual(config.timeout_seconds, 10)
        self.assertEqual(config.max_retries, 3)
    
    def test_load_prod_config_via_env_var(self):
        """Loading config with APP_ENV=prod returns prod settings."""
        with mock.patch.dict(os.environ, {"APP_ENV": "prod"}):
            config = load_config(use_cache=False)
            
            self.assertEqual(config.env, "prod")
            self.assertEqual(config.api_base_url, "https://api.example.com/v1")
            self.assertEqual(config.db_path, "prod_data.sqlite3")
            self.assertEqual(config.timeout_seconds, 10)
            self.assertEqual(config.max_retries, 3)


class TestLoadConfigUnknownEnv(unittest.TestCase):
    """Tests for loading configuration with unknown environments."""
    
    def setUp(self):
        reset_config()
    
    def tearDown(self):
        reset_config()
    
    def test_unknown_env_uses_defaults(self):
        """Unknown environment falls back to default configuration."""
        config = load_config("staging", use_cache=False)
        
        self.assertEqual(config.env, "staging")
        # Uses default values
        self.assertEqual(config.api_base_url, "https://api.example.com/v1")
        self.assertEqual(config.db_path, "data.sqlite3")
        self.assertEqual(config.timeout_seconds, 5)
        self.assertEqual(config.max_retries, 2)


class TestConfigCaching(unittest.TestCase):
    """Tests for configuration caching behavior."""
    
    def setUp(self):
        reset_config()
    
    def tearDown(self):
        reset_config()
    
    def test_config_is_cached(self):
        """Subsequent calls return the same cached config."""
        config1 = load_config("dev")
        config2 = load_config("dev")
        
        self.assertIs(config1, config2)
    
    def test_cache_bypass(self):
        """use_cache=False bypasses the cache."""
        config1 = load_config("dev")
        config2 = load_config("dev", use_cache=False)
        
        # Different objects but same values
        self.assertIsNot(config1, config2)
        self.assertEqual(config1.env, config2.env)
    
    def test_get_config_uses_cache(self):
        """get_config() returns cached config."""
        config1 = load_config("dev")
        config2 = get_config()
        
        self.assertIs(config1, config2)
    
    def test_reset_clears_cache(self):
        """reset_config() clears the cached config."""
        load_config("dev")
        reset_config()
        
        # After reset, loading should create new config
        with mock.patch.dict(os.environ, {"APP_ENV": "prod"}):
            config = get_config()
            self.assertEqual(config.env, "prod")


class TestAppConfigValidation(unittest.TestCase):
    """Tests for AppConfig validation."""
    
    def test_valid_config(self):
        """Valid configuration creates successfully."""
        config = AppConfig(
            env="test",
            api_base_url="https://test.example.com",
            db_path="test.sqlite3",
            timeout_seconds=5,
            max_retries=3,
        )
        self.assertEqual(config.env, "test")
    
    def test_empty_env_raises_error(self):
        """Empty environment raises ConfigError."""
        with self.assertRaises(ConfigError) as ctx:
            AppConfig(
                env="",
                api_base_url="https://test.example.com",
                db_path="test.sqlite3",
                timeout_seconds=5,
                max_retries=3,
            )
        self.assertIn("env", str(ctx.exception).lower())
    
    def test_empty_api_url_raises_error(self):
        """Empty API URL raises ConfigError."""
        with self.assertRaises(ConfigError) as ctx:
            AppConfig(
                env="test",
                api_base_url="",
                db_path="test.sqlite3",
                timeout_seconds=5,
                max_retries=3,
            )
        self.assertIn("api", str(ctx.exception).lower())
    
    def test_empty_db_path_raises_error(self):
        """Empty database path raises ConfigError."""
        with self.assertRaises(ConfigError) as ctx:
            AppConfig(
                env="test",
                api_base_url="https://test.example.com",
                db_path="",
                timeout_seconds=5,
                max_retries=3,
            )
        self.assertIn("database", str(ctx.exception).lower())
    
    def test_zero_timeout_raises_error(self):
        """Zero timeout raises ConfigError."""
        with self.assertRaises(ConfigError) as ctx:
            AppConfig(
                env="test",
                api_base_url="https://test.example.com",
                db_path="test.sqlite3",
                timeout_seconds=0,
                max_retries=3,
            )
        self.assertIn("timeout", str(ctx.exception).lower())
    
    def test_negative_timeout_raises_error(self):
        """Negative timeout raises ConfigError."""
        with self.assertRaises(ConfigError) as ctx:
            AppConfig(
                env="test",
                api_base_url="https://test.example.com",
                db_path="test.sqlite3",
                timeout_seconds=-1,
                max_retries=3,
            )
        self.assertIn("timeout", str(ctx.exception).lower())
    
    def test_negative_retries_raises_error(self):
        """Negative max_retries raises ConfigError."""
        with self.assertRaises(ConfigError) as ctx:
            AppConfig(
                env="test",
                api_base_url="https://test.example.com",
                db_path="test.sqlite3",
                timeout_seconds=5,
                max_retries=-1,
            )
        self.assertIn("retries", str(ctx.exception).lower())
    
    def test_zero_retries_is_valid(self):
        """Zero max_retries is valid (no retries)."""
        config = AppConfig(
            env="test",
            api_base_url="https://test.example.com",
            db_path="test.sqlite3",
            timeout_seconds=5,
            max_retries=0,
        )
        self.assertEqual(config.max_retries, 0)


class TestConfigImmutability(unittest.TestCase):
    """Tests for configuration immutability."""
    
    def test_config_is_frozen(self):
        """AppConfig instances are immutable."""
        config = AppConfig(
            env="test",
            api_base_url="https://test.example.com",
            db_path="test.sqlite3",
            timeout_seconds=5,
            max_retries=3,
        )
        
        with self.assertRaises(Exception):  # FrozenInstanceError
            config.env = "changed"


if __name__ == "__main__":
    unittest.main()
