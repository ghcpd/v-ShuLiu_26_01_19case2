# Data Service

A small Python service that pulls data from a third-party API and writes it into a local SQLite database.

## Requirements

- Python 3.8+
- Windows 10+ (also compatible with other platforms)

## Project Structure

```
├── app/
│   ├── __init__.py
│   ├── config.py      # Centralized configuration module
│   ├── main.py        # Service entry point
│   ├── client.py      # API client
│   └── storage.py     # SQLite storage layer
├── tests/
│   ├── __init__.py
│   ├── test_config.py # Configuration tests
│   ├── test_client.py # Client tests
│   └── test_storage.py# Storage tests
├── config_dev.json    # Development environment overrides (optional)
├── config_prod.json   # Production environment overrides (optional)
├── run_dev.py         # Run service in dev mode
├── run_prod.py        # Run service in prod mode
├── run_tests.py       # Unified test entry script
└── README.md
```

## Configuration

### Overview

Configuration is centralized in `app/config.py`. The module provides:

- `Config` - Immutable dataclass holding all settings
- `load_config(env)` - Load config for a specific environment
- `get_config(env=None)` - Get config (uses `APP_ENV` if env not specified)
- `get_current_env()` - Get the current environment name

### Configuration Values

| Setting | Description | Dev Default | Prod Default |
|---------|-------------|-------------|--------------|
| `api_base_url` | Base URL for the API | `https://dev-api.example.com/v1` | `https://api.example.com/v1` |
| `db_path` | SQLite database file path | `dev_data.sqlite3` | `prod_data.sqlite3` |
| `timeout_seconds` | API request timeout | 3 | 10 |
| `max_retries` | Maximum retry attempts | 1 | 3 |

### Environment Selection

The environment is determined by the `APP_ENV` environment variable:

1. If `APP_ENV` is set, that value is used
2. If `APP_ENV` is not set, defaults to `"dev"`

### Configuration Resolution Order

When loading configuration, values are resolved in this order (later overrides earlier):

1. **Built-in defaults** - Hardcoded defaults for known environments (dev/prod)
2. **JSON config file** - `config_{env}.json` in project root (if present)

### Adding a New Environment

To add a new environment (e.g., "staging"):

1. Optionally add defaults to `_DEFAULTS` in `app/config.py`
2. Optionally create `config_staging.json` in the project root
3. Set `APP_ENV=staging` when running

Unknown environments use fallback defaults.

## Running the Service

### Development Mode

```bash
python run_dev.py
```

Or manually:

```bash
set APP_ENV=dev
python -m app.main
```

### Production Mode

```bash
python run_prod.py
```

Or manually:

```bash
set APP_ENV=prod
python -m app.main
```

### Custom Environment

```bash
set APP_ENV=staging
python -m app.main
```

## Running Tests

### Using the Unified Test Script

```bash
python run_tests.py
```

This script:
- Discovers all tests under `tests/`
- Uses pytest if available, otherwise falls back to unittest
- Returns exit code 0 for success, non-zero for failure

### Direct pytest (if installed)

```bash
pytest tests/ -v
```

### Direct unittest

```bash
python -m unittest discover -s tests -v
```

## Configuration in Code

### Using Configuration

```python
from app.config import get_config, load_config

# Get config based on APP_ENV (or "dev" if not set)
config = get_config()

# Get config for a specific environment
dev_config = load_config("dev")
prod_config = load_config("prod")

# Access values
print(config.api_base_url)
print(config.db_path)
print(config.timeout_seconds)
print(config.max_retries)
```

### Injecting Configuration

The `ApiClient` class accepts an optional `Config` object:

```python
from app.client import ApiClient
from app.config import load_config

# Use default (from APP_ENV)
client = ApiClient()

# Use specific config
config = load_config("dev")
client = ApiClient(config)
```

## Testing

The test suite covers:

- **Environment selection** - Verifies `APP_ENV` handling and defaults
- **Configuration values** - Ensures dev/prod have correct settings
- **Validation** - Tests error handling for invalid input
- **Integration** - Verifies client and storage use config correctly

Run all tests with:

```bash
python run_tests.py
```
