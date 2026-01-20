"""Service entry point.

This module initializes the application by loading configuration
from the centralized config module and orchestrating the data
fetch and storage operations.
"""

from .client import ApiClient
from . import storage
from .config import load_config, get_config


def main() -> None:
    """Main entry point for the service."""
    # Load configuration from centralized config module
    config = load_config()
    env = config.env
    db_path = config.db_path

    # Create client (it will use the same config)
    client = ApiClient()
    items = client.fetch_items()

    print(f"[main] running in env={env}, db_path={db_path}, base_url={config.api_base_url}")

    with storage.open_connection(db_path) as conn:
        storage.init_schema(conn)
        storage.save_items(conn, items)
        cur = conn.execute("SELECT COUNT(*) FROM items")
        count = cur.fetchone()[0]
        print(f"[main] saved {count} items")
