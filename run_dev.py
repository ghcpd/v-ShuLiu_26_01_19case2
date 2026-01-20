"""Development environment entry script.

Sets APP_ENV=dev and runs the main service.
This is the recommended way to run the service in development mode.

Usage:
    python run_dev.py
    
Alternatively, set APP_ENV manually:
    set APP_ENV=dev
    python -m app.main
"""

import os

from app.main import main


if __name__ == "__main__":
    os.environ["APP_ENV"] = "dev"
    main()
