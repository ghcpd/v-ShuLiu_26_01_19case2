"""Production environment entry script.

Sets APP_ENV=prod and runs the service.
Configuration is loaded from app.config based on the environment.
"""

import os

from app.main import main


if __name__ == "__main__":
    os.environ["APP_ENV"] = "prod"
    main()
