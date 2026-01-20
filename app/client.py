"""Third-party API client.

This module provides the ApiClient class for fetching data from
external APIs. Configuration is loaded from the centralized
config module.
"""

from typing import Any, Dict, List

from .config import get_config


class ApiClient:
    """Client for interacting with the external API."""
    
    def __init__(self) -> None:
        """Initialize the client with configuration from centralized config."""
        config = get_config()
        self.base_url = config.api_base_url
        self.timeout = config.timeout_seconds
        self.max_retries = config.max_retries

    def fetch_items(self) -> List[Dict[str, Any]]:
        """Return mocked data as if it was fetched from a remote API.
        
        For simplicity we just return static data so tests can be
        written without external dependencies.
        """
        return [
            {"id": 1, "value": 42},
            {"id": 2, "value": 100},
        ]
