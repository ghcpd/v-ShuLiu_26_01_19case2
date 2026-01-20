"""Centralized configuration module.

This module provides a single, unified way to load and access configuration.
All configuration values are defined here with environment-specific overrides.

Environment selection:
    1. APP_ENV environment variable (preferred)
    2. Defaults to 'dev' if not set

Supported environments: 'dev', 'prod'
"""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


class ConfigError(Exception):
    """Raised when configuration is invalid or missing required values."""
    pass


@dataclass(frozen=True)
class AppConfig:
    """Immutable application configuration."""
    env: str
    api_base_url: str
    db_path: str
    timeout_seconds: int
    max_retries: int

    def __post_init__(self):
        """Validate configuration values."""
        if not self.env:
            raise ConfigError("Environment (env) cannot be empty")
        if not self.api_base_url:
            raise ConfigError("API base URL cannot be empty")
        if not self.db_path:
            raise ConfigError("Database path cannot be empty")
        if self.timeout_seconds <= 0:
            raise ConfigError("Timeout must be positive")
        if self.max_retries < 0:
            raise ConfigError("Max retries cannot be negative")


# Environment-specific configuration defaults
# These preserve the original effective values from the scattered sources
_ENV_CONFIGS = {
    "dev": {
        "api_base_url": "https://dev-api.example.com/v1",
        "db_path": "dev_data.sqlite3",
        "timeout_seconds": 3,
        "max_retries": 1,
    },
    "prod": {
        "api_base_url": "https://api.example.com/v1",
        "db_path": "prod_data.sqlite3",
        "timeout_seconds": 10,
        "max_retries": 3,
    },
}

# Default configuration (used as fallback for unknown environments)
_DEFAULT_CONFIG = {
    "api_base_url": "https://api.example.com/v1",
    "db_path": "data.sqlite3",
    "timeout_seconds": 5,
    "max_retries": 2,
}

# Module-level cached configuration
_current_config: Optional[AppConfig] = None


def get_env() -> str:
    """Get the current environment from APP_ENV, defaulting to 'dev'."""
    return os.environ.get("APP_ENV", "dev")


def load_config(env: Optional[str] = None, *, use_cache: bool = True) -> AppConfig:
    """Load configuration for the specified environment.
    
    Args:
        env: Environment name ('dev', 'prod'). If None, uses APP_ENV or 'dev'.
        use_cache: If True, returns cached config if available for same env.
    
    Returns:
        AppConfig instance with all configuration values.
    
    Raises:
        ConfigError: If configuration is invalid.
    """
    global _current_config
    
    if env is None:
        env = get_env()
    
    # Return cached config if environment matches
    if use_cache and _current_config is not None and _current_config.env == env:
        return _current_config
    
    # Get environment-specific config or default
    env_config = _ENV_CONFIGS.get(env, _DEFAULT_CONFIG)
    
    config = AppConfig(
        env=env,
        api_base_url=env_config["api_base_url"],
        db_path=env_config["db_path"],
        timeout_seconds=env_config["timeout_seconds"],
        max_retries=env_config["max_retries"],
    )
    
    if use_cache:
        _current_config = config
    
    return config


def get_config() -> AppConfig:
    """Get the current configuration, loading it if necessary.
    
    This is a convenience function that returns the cached config
    or loads it from the current APP_ENV environment.
    
    Returns:
        AppConfig instance.
    """
    global _current_config
    if _current_config is None:
        return load_config()
    return _current_config


def reset_config() -> None:
    """Reset the cached configuration. Useful for testing."""
    global _current_config
    _current_config = None


# Legacy compatibility constants (deprecated, use load_config() instead)
# These are kept for backward compatibility but should not be used
API_BASE_URL = "https://api.example.com/v1"
DEFAULT_TIMEOUT = 5
DEFAULT_MAX_RETRIES = 2
DEFAULT_DB_PATH = "data.sqlite3"
