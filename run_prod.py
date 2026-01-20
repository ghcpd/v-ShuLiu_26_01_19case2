"""Production environment entry script.

Sets APP_ENV=prod and runs the main service.
This is the recommended way to run the service in production mode.

Usage:
    python run_prod.py
    
Alternatively, set APP_ENV manually:
    set APP_ENV=prod
    python -m app.main
"""

import os

from app.main import main


if __name__ == "__main__":
    os.environ["APP_ENV"] = "prod"
    main()
