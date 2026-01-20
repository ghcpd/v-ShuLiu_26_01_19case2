"""Unified test entry point.

Prefers pytest if installed, otherwise falls back to unittest discovery.
"""

import sys
from pathlib import Path


def _run_with_unittest(tests_path: Path) -> int:
    import unittest

    loader = unittest.TestLoader()
    suite = loader.discover(str(tests_path))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1


def _run_with_pytest(tests_path: Path) -> int:
    import pytest

    return pytest.main([str(tests_path)])


def main() -> None:
    tests_path = Path(__file__).parent / "tests"

    try:
        import pytest  # type: ignore  # noqa: F401
    except ImportError:
        exit_code = _run_with_unittest(tests_path)
    else:
        exit_code = _run_with_pytest(tests_path)

    sys.exit(exit_code)
if __name__ == "__main__":
    main()
