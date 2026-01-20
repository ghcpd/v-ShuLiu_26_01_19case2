"""Example third-party API client.

This module does not perform real HTTP requests; instead it returns
mocked data. Configuration-related options such as base URL, timeout
and retry count are partly taken from ``config.py`` and partly
hard-coded here, on purpose, to simulate technical debt.
"""

import os
from typing import Any, Dict, List

from . import config as app_config


class ApiClient:
    def __init__(self) -> None:
        env = os.getenv("APP_ENV", "dev")

        # Base URL can come from both JSON config and config.py.
        # Here we first take the value from config.py and then apply
        # some environment-specific hard-coded overrides, which makes
        # the actual behavior confusing on purpose.
        base_url = app_config.API_BASE_URL
        if env == "dev":
            base_url = "https://dev-api.example.com/v1"  # hard-coded
        self.base_url = base_url

        timeout = getattr(app_config, "DEFAULT_TIMEOUT", 5)
        if env == "prod":
            timeout = 10  # another hard-coded value
        self.timeout = timeout

        self.max_retries = getattr(app_config, "DEFAULT_MAX_RETRIES", 2)

    def fetch_items(self) -> List[Dict[str, Any]]:
        """Return mocked data as if it was fetched from a remote API."""

        # For simplicity we just return static data so tests can be
        # written without external dependencies.
        return [
            {"id": 1, "value": 42},
            {"id": 2, "value": 100},
        ]
