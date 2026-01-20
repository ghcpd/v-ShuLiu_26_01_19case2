"""Service entry point.

This module is the main entry point for the data service. It loads
configuration from the centralized config module, fetches data using
the API client, and stores it in the database.
"""

from .client import ApiClient
from .config import get_config
from . import storage


def main() -> None:
    """Run the data service.
    
    Loads configuration based on APP_ENV environment variable (defaults to "dev"),
    fetches data from the API, and saves it to the database.
    """
    config = get_config()
    
    client = ApiClient(config)
    items = client.fetch_items()

    print(f"[main] running in env={config.env}, db_path={config.db_path}, "
          f"api_base_url={config.api_base_url}")

    with storage.open_connection(config.db_path) as conn:
        storage.init_schema(conn)
        storage.save_items(conn, items)
        cur = conn.execute("SELECT COUNT(*) FROM items")
        count = cur.fetchone()[0]
        print(f"[main] saved {count} items")
