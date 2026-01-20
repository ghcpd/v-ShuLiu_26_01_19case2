"""Example third-party API client.

This module does not perform real HTTP requests; instead it returns
mocked data. Configuration values are provided via the Config object.
"""

from typing import Any, Dict, List, TYPE_CHECKING

if TYPE_CHECKING:
    from .config import Config


class ApiClient:
    """API client for fetching data from a third-party service.

    In a real implementation, this would use the provided configuration
    (base_url, timeout, max_retries) to make HTTP requests.
    """

    def __init__(self, config: "Config") -> None:
        """Initialize the API client with configuration.

        Args:
            config: Configuration object with API settings
        """
        self.base_url = config.api_base_url
        self.timeout = config.timeout_seconds
        self.max_retries = config.max_retries

    def fetch_items(self) -> List[Dict[str, Any]]:
        """Return mocked data as if it was fetched from a remote API.

        In a real implementation, this would make HTTP requests to
        self.base_url with self.timeout and self.max_retries.

        Returns:
            List of item dictionaries
        """
        # For simplicity we just return static data so tests can be
        # written without external dependencies.
        return [
            {"id": 1, "value": 42},
            {"id": 2, "value": 100},
        ]
