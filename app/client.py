"""Example third-party API client using centralized config."""

from typing import Any, Dict, List

from .config import AppConfig


class ApiClient:
    def __init__(self, cfg: AppConfig) -> None:
        self.base_url = cfg.api_base_url
        self.timeout = cfg.timeout_seconds
        self.max_retries = cfg.max_retries

    def fetch_items(self) -> List[Dict[str, Any]]:
        """Return mocked data as if it was fetched from a remote API."""

        # For simplicity we just return static data so tests can be
        # written without external dependencies.
        return [
            {"id": 1, "value": 42},
            {"id": 2, "value": 100},
        ]
