"""Example third-party API client.

This module does not perform real HTTP requests; instead it returns
mocked data. Configuration is now loaded from the centralized config module.
"""

from typing import Any, Dict, List, Optional

from .config import Config, get_config


class ApiClient:
    """API client that fetches data from a third-party service.
    
    Args:
        config: Optional Config object. If not provided, configuration
                is loaded based on the APP_ENV environment variable.
    """
    
    def __init__(self, config: Optional[Config] = None) -> None:
        if config is None:
            config = get_config()
        
        self.base_url = config.api_base_url
        self.timeout = config.timeout_seconds
        self.max_retries = config.max_retries

    def fetch_items(self) -> List[Dict[str, Any]]:
        """Return mocked data as if it was fetched from a remote API."""

        # For simplicity we just return static data so tests can be
        # written without external dependencies.
        return [
            {"id": 1, "value": 42},
            {"id": 2, "value": 100},
        ]
