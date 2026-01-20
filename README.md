# Data Fetching Service

A Python service that fetches data from a third-party API and stores it in a local SQLite database. The service supports multiple environments (dev and prod) with centralized configuration management.

## Project Structure

```
TASK_ROOT/
├── README.md                 # This file
├── config_dev.json          # Development environment configuration
├── config_prod.json         # Production environment configuration
├── run_dev.py               # Legacy dev environment launcher
├── run_prod.py              # Legacy prod environment launcher
├── run_tests.py             # Unified test entry point
├── app/                     # Main application package
│   ├── __init__.py
│   ├── config.py            # Centralized configuration management
│   ├── main.py              # Service entry point
│   ├── client.py            # API client
│   └── storage.py           # SQLite storage layer
└── tests/                   # Test suite
    ├── __init__.py
    ├── test_config.py       # Configuration tests
    ├── test_client.py       # API client tests
    ├── test_main.py         # Main service tests
    └── test_storage.py      # Storage tests
```

## Requirements

- **Operating System**: Windows 10+
- **Python**: 3.8 or higher
- **Dependencies**: Standard library only (pytest optional for enhanced testing)

## Configuration Management

### Configuration Model

The service uses a **centralized configuration system** with the following principles:

1. **Single source of truth**: All configuration is managed through `app/config.py`
2. **Environment-based**: Separate configurations for dev and prod environments
3. **JSON files**: Environment settings stored in `config_dev.json` and `config_prod.json`
4. **Safe defaults**: Built-in defaults ensure the service works even if JSON files are missing

### Configuration Values

Each environment has the following settings:

| Setting           | Dev Default                      | Prod Default                |
|-------------------|----------------------------------|-----------------------------|
| `api_base_url`    | https://dev-api.example.com/v1  | https://api.example.com/v1  |
| `db_path`         | dev_data.sqlite3                | prod_data.sqlite3           |
| `timeout_seconds` | 3                                | 10                          |
| `max_retries`     | 1                                | 3                           |

### Environment Selection

The active environment is determined by the following priority:

1. **Explicit parameter**: Pass `env="prod"` directly to `load_config()`
2. **Environment variable**: Set `APP_ENV=prod` in your shell
3. **Default**: Falls back to `dev` if nothing is specified

### Configuration Files

- **config_dev.json**: Development environment settings
- **config_prod.json**: Production environment settings

These JSON files override the built-in defaults. If a file is missing or invalid, the service falls back to safe defaults with a warning.

## Running the Service

### Method 1: Using Environment Variable (Recommended)

```powershell
# Development environment
$env:APP_ENV = "dev"
python -m app.main

# Production environment
$env:APP_ENV = "prod"
python -m app.main
```

### Method 2: Using Legacy Scripts

```powershell
# Development
python run_dev.py

# Production
python run_prod.py
```

### Method 3: Direct Module Execution

```powershell
# With environment variable set
python -m app.main
```

## Running Tests

The project includes a unified test entry point that automatically discovers and runs all tests.

### Basic Test Execution

```powershell
python run_tests.py
```

This command:
- Discovers all tests in the `tests/` directory
- Uses pytest if available, otherwise falls back to unittest
- Returns exit code 0 for success, non-zero for failure
- Provides detailed output about test results

### Test Coverage

The test suite covers:

1. **Configuration loading** (`test_config.py`):
   - Environment selection logic (dev/prod)
   - Configuration loading from JSON files
   - Default value fallbacks
   - Error handling for invalid environments

2. **API client** (`test_client.py`):
   - Client initialization with configuration
   - Proper use of config values (URL, timeout, retries)
   - Data fetching behavior

3. **Main service** (`test_main.py`):
   - Environment switching
   - Configuration passing to components
   - Integration of client and storage

4. **Storage layer** (`test_storage.py`):
   - Database initialization
   - Data persistence
   - Connection management

### Running with Pytest (Optional)

If you have pytest installed:

```powershell
# Install pytest
pip install pytest

# Run tests with pytest directly
pytest tests/ -v

# Run with coverage
pip install pytest-cov
pytest tests/ --cov=app --cov-report=term-missing
```

### Running with Coverage

```powershell
# Install coverage
pip install coverage

# Run tests with coverage
coverage run -m pytest tests/
coverage report
coverage html  # Generate HTML report
```

## Development Workflow

### Adding a New Environment

To add a new environment (e.g., "staging"):

1. **Create configuration file**: `config_staging.json`
   ```json
   {
     "env": "staging",
     "api_base_url": "https://staging-api.example.com/v1",
     "db_path": "staging_data.sqlite3",
     "timeout_seconds": 5,
     "max_retries": 2
   }
   ```

2. **Update `app/config.py`**: Add defaults to `_DEFAULTS` dict
   ```python
   _DEFAULTS = {
       "dev": {...},
       "prod": {...},
       "staging": {
           "api_base_url": "https://staging-api.example.com/v1",
           "db_path": "staging_data.sqlite3",
           "timeout_seconds": 5,
           "max_retries": 2,
       },
   }
   ```

3. **Run with new environment**:
   ```powershell
   $env:APP_ENV = "staging"
   python -m app.main
   ```

### Modifying Configuration

To change configuration values:

1. **Edit the appropriate JSON file** (`config_dev.json` or `config_prod.json`)
2. **Update `_DEFAULTS` in `app/config.py`** if changing default values
3. **Run tests** to ensure changes don't break existing behavior:
   ```powershell
   python run_tests.py
   ```

## Architecture

### Configuration Flow

```
run_tests.py or run_dev.py/run_prod.py
    ↓
Sets APP_ENV environment variable
    ↓
app.main.main()
    ↓
app.config.load_config()
    ├─→ Reads APP_ENV
    ├─→ Loads config_{env}.json (if exists)
    ├─→ Merges with defaults
    └─→ Returns Config object
    ↓
Creates ApiClient(config)
    ↓
Fetches data using config.api_base_url, config.timeout_seconds, config.max_retries
    ↓
Stores to SQLite using config.db_path
```

### Key Design Decisions

1. **Centralized Configuration**: All config logic in `app/config.py` eliminates duplication
2. **Immutable Config Object**: Config class provides clear interface for all settings
3. **Graceful Degradation**: Missing or invalid JSON files fall back to safe defaults
4. **Environment Variable Control**: Standard `APP_ENV` variable for environment selection
5. **Dependency Injection**: Config object passed to components, making testing easier

## Troubleshooting

### Issue: Tests fail with import errors

**Solution**: Ensure you're running from the project root:
```powershell
cd path\to\TASK_ROOT
python run_tests.py
```

### Issue: Wrong environment is being used

**Solution**: Check your `APP_ENV` environment variable:
```powershell
# Check current value
echo $env:APP_ENV

# Clear it if needed
Remove-Item Env:\APP_ENV

# Set explicitly
$env:APP_ENV = "dev"
```

### Issue: Configuration changes not taking effect

**Solution**: 
1. Verify you edited the correct JSON file (`config_dev.json` or `config_prod.json`)
2. Check for JSON syntax errors (use `python -m json.tool < config_dev.json`)
3. Restart the service after configuration changes

## Migration from Old Configuration

The previous configuration system had:
- Scattered settings across multiple files
- Hard-coded values in `main.py` and `client.py`
- Inconsistent environment selection
- Duplicate configuration definitions

The new system:
- **Centralizes** all configuration in `app/config.py`
- **Eliminates** hard-coded values from business logic
- **Standardizes** environment selection via `APP_ENV`
- **Preserves** all original behavior (dev and prod work identically)

### Compatibility

The legacy `run_dev.py` and `run_prod.py` scripts still work but are no longer necessary. They simply set `APP_ENV` and call `main()`. You can use them for backward compatibility or migrate to setting `APP_ENV` directly.

## License

This is an internal service. All rights reserved.
