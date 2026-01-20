"""Unified test entry script.

This script discovers and runs all tests under tests/ directory.
It prefers pytest if available, otherwise falls back to unittest.

Exit codes:
    0: All tests passed
    Non-zero: Test failure or error

Usage:
    python run_tests.py
"""

import sys
import os
from pathlib import Path


def run_with_pytest() -> int:
    """Run tests using pytest.

    Returns:
        pytest exit code (0 = success, non-zero = failure)
    """
    import pytest

    # Get the project root and tests directory
    project_root = Path(__file__).parent
    tests_dir = project_root / "tests"

    # Configure pytest arguments
    args = [
        str(tests_dir),
        "-v",  # Verbose output
        "--tb=short",  # Shorter traceback format
    ]

    # Run pytest and return its exit code
    return pytest.main(args)


def run_with_unittest() -> int:
    """Run tests using unittest.

    Returns:
        0 if all tests passed, 1 if any test failed
    """
    import unittest

    # Get the project root and tests directory
    project_root = Path(__file__).parent
    tests_dir = project_root / "tests"

    # Discover and run tests
    loader = unittest.TestLoader()
    suite = loader.discover(
        start_dir=str(tests_dir),
        pattern="test_*.py",
        top_level_dir=str(project_root),
    )

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Return 0 if successful, 1 otherwise
    return 0 if result.wasSuccessful() else 1


def main() -> int:
    """Main entry point for test execution.

    Returns:
        Exit code (0 = success, non-zero = failure)
    """
    # Add project root to Python path
    project_root = Path(__file__).parent
    sys.path.insert(0, str(project_root))

    # Try pytest first, fall back to unittest
    try:
        import pytest
        print("[run_tests] Using pytest")
        return run_with_pytest()
    except ImportError:
        print("[run_tests] pytest not found, using unittest")
        return run_with_unittest()


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
