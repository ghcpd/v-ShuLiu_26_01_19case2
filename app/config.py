"""A deliberately incomplete configuration module.

Only some configuration values are defined here; at runtime the
service also depends on JSON files in the project root and on
hard-coded constants inside ``main.py`` and ``client.py``.
"""

API_BASE_URL = "https://api.example.com/v1"  # duplicated with the value in JSON
DEFAULT_TIMEOUT = 5
DEFAULT_MAX_RETRIES = 2
DEFAULT_DB_PATH = "data.sqlite3"  # may diverge from JSON / env config
