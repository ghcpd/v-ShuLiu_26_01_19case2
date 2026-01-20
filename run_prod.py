"""Production environment entry script (legacy version)."""

import os

from app.main import main


if __name__ == "__main__":
    os.environ.setdefault("APP_ENV", "prod")
    main()
