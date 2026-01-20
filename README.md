# Data Sync Service

A Python service that fetches data from a third-party API and stores it in a SQLite database.

## Project Structure

```
.
├── README.md               # This file
├── run_dev.py              # Run service in dev environment
├── run_prod.py             # Run service in prod environment
├── run_tests.py            # Unified test runner
├── config_dev.json         # (Legacy) Dev config - now obsolete
├── config_prod.json        # (Legacy) Prod config - now obsolete
├── app/
│   ├── __init__.py
│   ├── config.py           # Centralized configuration module
│   ├── main.py             # Service entry point
│   ├── client.py           # API client
│   └── storage.py          # SQLite storage layer
└── tests/
    ├── __init__.py
    ├── test_config.py      # Configuration tests
    ├── test_client.py      # API client tests
    └── test_storage.py     # Storage layer tests
```

## Configuration

### Overview

All configuration is centralized in `app/config.py`. The module provides:

- **`AppConfig`**: An immutable dataclass holding all configuration values
- **`load_config(env)`**: Load configuration for a specific environment
- **`get_config()`**: Get the current (cached) configuration
- **`get_env()`**: Get the current environment name
- **`reset_config()`**: Clear the cached configuration (useful for testing)

### Configuration Values

| Setting | Dev | Prod | Default |
|---------|-----|------|---------|
| `api_base_url` | `https://dev-api.example.com/v1` | `https://api.example.com/v1` | `https://api.example.com/v1` |
| `db_path` | `dev_data.sqlite3` | `prod_data.sqlite3` | `data.sqlite3` |
| `timeout_seconds` | 3 | 10 | 5 |
| `max_retries` | 1 | 3 | 2 |

### Environment Selection

The environment is determined by the `APP_ENV` environment variable:

- **`APP_ENV=dev`** — Development environment (default if not set)
- **`APP_ENV=prod`** — Production environment
- Any other value — Falls back to default configuration

### How Configuration Works

1. Set the `APP_ENV` environment variable (or use the entry scripts)
2. Call `load_config()` or `get_config()` to load configuration
3. Configuration is cached after first load for performance
4. Use `reset_config()` to clear the cache (e.g., between tests)

## Running the Service

### Development

```bash
python run_dev.py
```

Or manually:

```bash
# Windows PowerShell
$env:APP_ENV = "dev"
python -m app.main

# Windows CMD
set APP_ENV=dev
python -m app.main

# Linux/macOS
APP_ENV=dev python -m app.main
```

### Production

```bash
python run_prod.py
```

Or manually:

```bash
# Windows PowerShell
$env:APP_ENV = "prod"
python -m app.main

# Windows CMD
set APP_ENV=prod
python -m app.main

# Linux/macOS
APP_ENV=prod python -m app.main
```

## Running Tests

Use the unified test runner:

```bash
python run_tests.py
```

This script:
- Discovers all tests under `tests/`
- Uses **pytest** if available, otherwise falls back to **unittest**
- Returns exit code 0 if all tests pass, non-zero otherwise

### Test Categories

- **`test_config.py`**: Tests for configuration loading and validation
  - Environment selection (`APP_ENV`)
  - Loading dev/prod configurations
  - Unknown environment handling
  - Configuration caching
  - Validation (empty values, invalid numbers)
  - Immutability

- **`test_client.py`**: Tests for the API client
  - Configuration loading from centralized config
  - Data fetching

- **`test_storage.py`**: Tests for the storage layer
  - Database connection
  - Schema initialization
  - Data persistence

## Legacy Files

The following files are kept for reference but are no longer used:

- `config_dev.json` — Configuration values are now in `app/config.py`
- `config_prod.json` — Configuration values are now in `app/config.py`

These files can be safely removed. Their values have been consolidated into the centralized `app/config.py` module.

## Requirements

- Python 3.8+
- No external dependencies for the core service
- Optional: `pytest` for enhanced test output
