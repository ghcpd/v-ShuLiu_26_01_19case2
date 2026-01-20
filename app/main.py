"""Service entry point.

This module orchestrates the data fetch and storage workflow using
centralized configuration from app.config.
"""

from .client import ApiClient
from . import storage
from .config import load_config


def main() -> None:
    """Main service entry point.

    Loads configuration, fetches data from the API, and stores it in SQLite.
    The environment is determined automatically via APP_ENV environment variable.
    """
    # Load configuration for the active environment
    cfg = load_config()

    print(f"[main] running in env={cfg.env}")
    print(f"[main] config: api_base_url={cfg.api_base_url}, db_path={cfg.db_path}, "
          f"timeout={cfg.timeout_seconds}s, max_retries={cfg.max_retries}")

    # Initialize API client with configuration
    client = ApiClient(cfg)
    items = client.fetch_items()

    # Store data in database
    with storage.open_connection(cfg.db_path) as conn:
        storage.init_schema(conn)
        storage.save_items(conn, items)
        cur = conn.execute("SELECT COUNT(*) FROM items")
        count = cur.fetchone()[0]
        print(f"[main] saved {count} items")
