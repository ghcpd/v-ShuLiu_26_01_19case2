"""Centralized configuration module.

This module provides a single, well-defined way to load and access configuration.
All configuration values are consolidated here, eliminating duplication across
JSON files and hard-coded constants in other modules.

Environment Selection:
    1. APP_ENV environment variable (highest priority)
    2. Defaults to "dev" if not set

Usage:
    from app.config import load_config, get_config
    
    # Load config for a specific environment
    cfg = load_config("dev")
    
    # Or get the config based on APP_ENV
    cfg = get_config()
    
    # Access values
    print(cfg.api_base_url)
    print(cfg.db_path)
"""

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass(frozen=True)
class Config:
    """Immutable configuration object holding all service settings."""
    
    env: str
    api_base_url: str
    db_path: str
    timeout_seconds: int
    max_retries: int


# Default configurations per environment
# These match the original effective behavior from the scattered sources
_DEFAULTS = {
    "dev": Config(
        env="dev",
        api_base_url="https://dev-api.example.com/v1",
        db_path="dev_data.sqlite3",
        timeout_seconds=3,
        max_retries=1,
    ),
    "prod": Config(
        env="prod",
        api_base_url="https://api.example.com/v1",
        db_path="prod_data.sqlite3",
        timeout_seconds=10,
        max_retries=3,
    ),
}

# Fallback defaults for unknown environments
_FALLBACK_DEFAULTS = {
    "api_base_url": "https://api.example.com/v1",
    "db_path": "data.sqlite3",
    "timeout_seconds": 5,
    "max_retries": 2,
}


def _get_project_root() -> Path:
    """Return the project root directory (parent of app/)."""
    return Path(__file__).resolve().parents[1]


def _load_json_config(env: str) -> dict:
    """Load environment-specific JSON config file if it exists.
    
    Args:
        env: Environment name (e.g., "dev", "prod")
        
    Returns:
        Dictionary with config values, or empty dict if file doesn't exist.
    """
    config_path = _get_project_root() / f"config_{env}.json"
    if not config_path.is_file():
        return {}
    
    with config_path.open(encoding="utf-8") as f:
        return json.load(f)


def load_config(env: str) -> Config:
    """Load configuration for the specified environment.
    
    Resolution order (later overrides earlier):
        1. Built-in defaults for the environment
        2. JSON config file (config_{env}.json) if present
    
    Args:
        env: Environment name (e.g., "dev", "prod")
        
    Returns:
        Config object with all settings resolved.
        
    Raises:
        ValueError: If env is empty or None.
    """
    if not env:
        raise ValueError("Environment name cannot be empty")
    
    # Start with defaults
    if env in _DEFAULTS:
        defaults = _DEFAULTS[env]
        base_values = {
            "env": defaults.env,
            "api_base_url": defaults.api_base_url,
            "db_path": defaults.db_path,
            "timeout_seconds": defaults.timeout_seconds,
            "max_retries": defaults.max_retries,
        }
    else:
        # Unknown environment: use fallback defaults
        base_values = {
            "env": env,
            "api_base_url": _FALLBACK_DEFAULTS["api_base_url"],
            "db_path": _FALLBACK_DEFAULTS["db_path"],
            "timeout_seconds": _FALLBACK_DEFAULTS["timeout_seconds"],
            "max_retries": _FALLBACK_DEFAULTS["max_retries"],
        }
    
    # Override with JSON config if available
    json_config = _load_json_config(env)
    for key in ["api_base_url", "db_path", "timeout_seconds", "max_retries"]:
        if key in json_config:
            base_values[key] = json_config[key]
    
    return Config(**base_values)


def get_current_env() -> str:
    """Get the current environment from APP_ENV, defaulting to 'dev'."""
    return os.getenv("APP_ENV", "dev")


def get_config(env: Optional[str] = None) -> Config:
    """Get configuration for the current or specified environment.
    
    Args:
        env: Optional environment name. If not provided, uses APP_ENV
             environment variable (defaults to "dev").
             
    Returns:
        Config object with all settings resolved.
    """
    if env is None:
        env = get_current_env()
    return load_config(env)


# Legacy compatibility aliases (deprecated, will be removed in future versions)
# These maintain backward compatibility with code that imported constants directly
API_BASE_URL = "https://api.example.com/v1"
DEFAULT_TIMEOUT = 5
DEFAULT_MAX_RETRIES = 2
DEFAULT_DB_PATH = "data.sqlite3"
