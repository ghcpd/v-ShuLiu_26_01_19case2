"""Centralized configuration management.

This module provides a single source of truth for all configuration
values. Configuration is loaded from JSON files based on the active
environment (dev/prod), which can be specified via the APP_ENV
environment variable or as a function argument.

Environment selection priority:
1. Explicit env parameter to load_config()
2. APP_ENV environment variable
3. Default: 'dev'

Configuration files:
- config_dev.json: Development environment settings
- config_prod.json: Production environment settings
"""

import json
import os
from pathlib import Path
from typing import Optional


class Config:
    """Configuration container with all service settings."""

    def __init__(
        self,
        env: str,
        api_base_url: str,
        db_path: str,
        timeout_seconds: int,
        max_retries: int,
    ):
        self.env = env
        self.api_base_url = api_base_url
        self.db_path = db_path
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries

    def __repr__(self) -> str:
        return (
            f"Config(env={self.env!r}, api_base_url={self.api_base_url!r}, "
            f"db_path={self.db_path!r}, timeout_seconds={self.timeout_seconds}, "
            f"max_retries={self.max_retries})"
        )


# Default values used when config file is missing or incomplete
_DEFAULTS = {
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


def get_active_env(env: Optional[str] = None) -> str:
    """Determine the active environment.

    Priority:
    1. Explicit env parameter
    2. APP_ENV environment variable
    3. Default: 'dev'

    Args:
        env: Optional explicit environment name

    Returns:
        The active environment name ('dev' or 'prod')
    """
    if env is not None:
        return env
    return os.getenv("APP_ENV", "dev")


def load_config(env: Optional[str] = None) -> Config:
    """Load configuration for the specified environment.

    This function loads configuration from JSON files in the project root,
    falling back to default values if the file doesn't exist or is incomplete.

    Args:
        env: Environment name ('dev' or 'prod'). If None, determined by
             get_active_env().

    Returns:
        Config object with all settings for the specified environment.

    Raises:
        ValueError: If the environment name is not recognized.
    """
    active_env = get_active_env(env)

    if active_env not in _DEFAULTS:
        raise ValueError(
            f"Unknown environment: {active_env!r}. "
            f"Valid options: {list(_DEFAULTS.keys())}"
        )

    # Start with defaults for this environment
    config_dict = _DEFAULTS[active_env].copy()

    # Try to load from JSON file and merge
    config_file = _find_config_file(active_env)
    if config_file and config_file.is_file():
        try:
            with config_file.open(encoding="utf-8") as f:
                file_config = json.load(f)
                # Update with values from file (file takes precedence)
                for key in ["api_base_url", "db_path", "timeout_seconds", "max_retries"]:
                    if key in file_config:
                        config_dict[key] = file_config[key]
        except (json.JSONDecodeError, IOError) as e:
            # Log warning but continue with defaults
            print(f"[config] Warning: Could not load {config_file}: {e}")

    return Config(
        env=active_env,
        api_base_url=config_dict["api_base_url"],
        db_path=config_dict["db_path"],
        timeout_seconds=config_dict["timeout_seconds"],
        max_retries=config_dict["max_retries"],
    )


def _find_config_file(env: str) -> Optional[Path]:
    """Find the configuration file for the given environment.

    Looks for config_{env}.json in the project root.

    Args:
        env: Environment name

    Returns:
        Path to config file, or None if not found
    """
    # Project root is two levels up from this file (app/config.py -> root)
    project_root = Path(__file__).resolve().parent.parent
    config_file = project_root / f"config_{env}.json"
    return config_file if config_file.exists() else None
