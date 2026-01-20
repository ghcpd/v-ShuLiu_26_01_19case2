"""Service entry point (example)."""

import argparse
from typing import Optional

from .client import ApiClient
from . import storage
from . import config as app_config


def main(cli_env: Optional[str] = None) -> None:
    env = app_config.resolve_env(cli_env)
    cfg = app_config.load_config(env)

    client = ApiClient(cfg)
    items = client.fetch_items()

    print(
        f"[main] running in env={env}, db_path={cfg.db_path}, "
        f"base_url={cfg.api_base_url}, timeout={cfg.timeout_seconds}, retries={cfg.max_retries}"
    )

    with storage.open_connection(cfg.db_path) as conn:
        storage.init_schema(conn)
        storage.save_items(conn, items)
        cur = conn.execute("SELECT COUNT(*) FROM items")
        count = cur.fetchone()[0]
        print(f"[main] saved {count} items")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the data ingestion service.")
    parser.add_argument("--env", choices=app_config.SUPPORTED_ENVS, help="Target environment (dev/prod)")
    args = parser.parse_args()
    main(args.env)
