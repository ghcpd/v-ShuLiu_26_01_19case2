#!/usr/bin/env python
"""Unified test entry script.

This script discovers and runs all tests under the tests/ directory.
It prefers pytest if available, falling back to unittest otherwise.

Usage:
    python run_tests.py

Exit codes:
    0 - All tests passed
    Non-zero - One or more tests failed or an error occurred
"""

import sys
from pathlib import Path


def run_with_pytest() -> int:
    """Run tests using pytest.
    
    Returns:
        Exit code (0 = success, non-zero = failure)
    """
    import pytest
    
    tests_dir = Path(__file__).parent / "tests"
    return pytest.main([str(tests_dir), "-v"])


def run_with_unittest() -> int:
    """Run tests using unittest.
    
    Returns:
        Exit code (0 = success, non-zero = failure)
    """
    import unittest
    
    # Discover tests in the tests/ directory
    tests_dir = Path(__file__).parent / "tests"
    loader = unittest.TestLoader()
    suite = loader.discover(str(tests_dir), pattern="test_*.py")
    
    # Run the tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Return exit code based on results
    if result.wasSuccessful():
        return 0
    return 1


def main() -> int:
    """Run tests using pytest if available, otherwise unittest.
    
    Returns:
        Exit code (0 = success, non-zero = failure)
    """
    try:
        import pytest  # noqa: F401
        print("Using pytest for test discovery and execution")
        return run_with_pytest()
    except ImportError:
        print("pytest not available, falling back to unittest")
        return run_with_unittest()


if __name__ == "__main__":
    sys.exit(main())
