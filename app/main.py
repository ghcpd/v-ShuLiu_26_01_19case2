"""Service entry point (example)."""

import json
import os
from pathlib import Path

from .client import ApiClient
from . import storage
from . import config as app_config


def _load_json_config(env: str) -> dict:
    """Load a JSON config file from the repository root if it exists."""

    base_dir = Path(__file__).resolve().parents[2]
    filename = f"config_{env}.json"
    path = base_dir / filename
    if not path.is_file():
        return {}
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def main() -> None:
    env = os.getenv("APP_ENV", "dev")

    # 1. Read part of the configuration from JSON (if it exists)
    json_cfg = _load_json_config(env)

    # 2. Then read another part of the defaults from app.config
    base_url_from_config = getattr(app_config, "API_BASE_URL", "https://api.example.com/v1")

    # 3. Finally apply some hard-coded overrides here
    if env == "dev":
        db_path = json_cfg.get("db_path") or "dev_data.sqlite3"
    elif env == "prod":
        db_path = json_cfg.get("db_path") or "prod_data.sqlite3"
    else:
        db_path = getattr(app_config, "DEFAULT_DB_PATH", "data.sqlite3")

    client = ApiClient()
    items = client.fetch_items()

    print(f"[main] running in env={env}, db_path={db_path}, base_url_from_config={base_url_from_config}")

    with storage.open_connection(db_path) as conn:
        storage.init_schema(conn)
        storage.save_items(conn, items)
        cur = conn.execute("SELECT COUNT(*) FROM items")
        count = cur.fetchone()[0]
        print(f"[main] saved {count} items")
