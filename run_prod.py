"""Production environment entry script."""

import os

from app.main import main


if __name__ == "__main__":
    os.environ.setdefault("APP_ENV", "prod")
    main()
