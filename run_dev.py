"""Development environment entry script (legacy version).

This script simply sets an environment variable and then calls ``app.main.main``.
Part of the environment selection logic is still scattered inside the application code.
"""

import os

from app.main import main


if __name__ == "__main__":
    os.environ.setdefault("APP_ENV", "dev")
    main()
