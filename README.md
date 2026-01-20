# Data ingestion service

Small Python example that fetches mock items from a third-party API client and stores them in SQLite (in-memory by default for testing). The focus is a predictable, testable configuration model across dev and prod.

## Configuration model
- Supported environments: `dev`, `prod`.
- Single source of truth: `app/config.py` exposes `AppConfig` plus `resolve_env()` and `load_config()`.
- Defaults are embedded per environment and mirror the prior effective behavior:
  - dev: base URL `https://dev-api.example.com/v1`, DB `dev_data.sqlite3`, timeout 5s, retries 2.
  - prod: base URL `https://api.example.com/v1`, DB `prod_data.sqlite3`, timeout 10s, retries 2.
- Optional overrides live in `config_<env>.json`; only known keys are merged. Invalid shapes or types raise `ValueError`; missing files fall back to defaults.

### Choosing the environment
- Precedence: CLI `--env` argument ➜ `APP_ENV` environment variable ➜ default `dev`.
- Helpers `resolve_env()` / `load_config()` implement this rule so callers stay consistent.

### Running the service
- Dev: `python run_dev.py` (sets `APP_ENV=dev`), or `python -m app.main --env dev`.
- Prod: `python run_prod.py` (sets `APP_ENV=prod`), or `python -m app.main --env prod`.
- Main entry prints the active env and config values for quick verification.

## Tests
- Unified runner: `python run_tests.py` (prefers pytest if installed, otherwise unittest discovery). Exit code reflects pass/fail.

## File map
- `app/config.py`: Central config dataclass, defaults, env resolution, validation.
- `app/main.py`: Service entry; loads config, runs client, writes results.
- `app/client.py`: Mock API client consuming `AppConfig`.
- `app/storage.py`: SQLite helpers (in-memory connection by design).
- `config_dev.json`, `config_prod.json`: Optional environment overrides aligned with defaults.
- `run_dev.py`, `run_prod.py`: Convenience launchers.
- `run_tests.py`: Unified test entry.
- `tests/`: Configuration-focused tests.
