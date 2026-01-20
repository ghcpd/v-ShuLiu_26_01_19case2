"""Central configuration loading for the service.

This module consolidates environment selection, JSON-based overrides
and defaults so that dev/prod stay predictable and testable.
"""

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Mapping, Optional


SUPPORTED_ENVS = ("dev", "prod")
CONFIG_FILENAME_TEMPLATE = "config_{env}.json"

DEFAULTS: Mapping[str, Mapping[str, Any]] = {
	"dev": {
		"api_base_url": "https://dev-api.example.com/v1",
		"db_path": "dev_data.sqlite3",
		"timeout_seconds": 5,
		"max_retries": 2,
	},
	"prod": {
		"api_base_url": "https://api.example.com/v1",
		"db_path": "prod_data.sqlite3",
		"timeout_seconds": 10,
		"max_retries": 2,
	},
}


@dataclass(frozen=True)
class AppConfig:
	env: str
	api_base_url: str
	db_path: str
	timeout_seconds: int
	max_retries: int


def resolve_env(cli_env: Optional[str] = None, env_var: str = "APP_ENV", default: str = "dev") -> str:
	"""Determine the active environment from CLI hint or environment variable."""

	candidate = cli_env or os.getenv(env_var, default)
	env = candidate.strip().lower()
	if env not in SUPPORTED_ENVS:
		allowed = ", ".join(SUPPORTED_ENVS)
		raise ValueError(f"Unsupported environment '{env}'. Expected one of: {allowed}.")
	return env


def _base_dir(base_dir: Optional[Path]) -> Path:
	return Path(base_dir).resolve() if base_dir else Path(__file__).resolve().parents[1]


def _read_json(path: Path) -> Dict[str, Any]:
	with path.open(encoding="utf-8") as handle:
		data = json.load(handle)
	if not isinstance(data, dict):
		raise ValueError(f"Config file {path} must contain a JSON object.")
	return data


def _merge(defaults: Mapping[str, Any], overrides: Mapping[str, Any]) -> Dict[str, Any]:
	allowed_keys = set(defaults.keys())
	merged = dict(defaults)
	for key, value in overrides.items():
		if key in allowed_keys:
			merged[key] = value
	return merged


def _validate(data: Mapping[str, Any], env: str) -> None:
	if not isinstance(data.get("api_base_url"), str) or not data["api_base_url"]:
		raise ValueError(f"Invalid api_base_url for env '{env}'.")
	if not isinstance(data.get("db_path"), str) or not data["db_path"]:
		raise ValueError(f"Invalid db_path for env '{env}'.")
	if not isinstance(data.get("timeout_seconds"), int) or data["timeout_seconds"] <= 0:
		raise ValueError(f"Invalid timeout_seconds for env '{env}'.")
	if not isinstance(data.get("max_retries"), int) or data["max_retries"] < 0:
		raise ValueError(f"Invalid max_retries for env '{env}'.")


def load_config(env: Optional[str] = None, base_dir: Optional[Path] = None) -> AppConfig:
	"""Load configuration for the given environment.

	Order of precedence:
	1) Environment provided via CLI argument (``env``) or ``APP_ENV``.
	2) JSON overrides in ``config_<env>.json`` if present.
	3) Built-in defaults per environment.
	"""

	resolved_env = resolve_env(env)
	defaults = DEFAULTS[resolved_env]

	path = _base_dir(base_dir) / CONFIG_FILENAME_TEMPLATE.format(env=resolved_env)
	if path.is_file():
		file_data = _read_json(path)
		merged = _merge(defaults, file_data)
	else:
		merged = dict(defaults)

	_validate(merged, resolved_env)
	return AppConfig(env=resolved_env, **merged)
