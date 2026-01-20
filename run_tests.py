#!/usr/bin/env python
"""Unified test entry script.

This script discovers and runs all tests under the tests/ directory.
It prefers pytest if available, otherwise falls back to unittest.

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
        Exit code (0 for success, non-zero for failure).
    """
    import pytest
    
    tests_dir = Path(__file__).parent / "tests"
    return pytest.main([str(tests_dir), "-v"])


def run_with_unittest() -> int:
    """Run tests using unittest.
    
    Returns:
        Exit code (0 for success, non-zero for failure).
    """
    import unittest
    
    # Discover all tests in the tests/ directory
    tests_dir = Path(__file__).parent / "tests"
    loader = unittest.TestLoader()
    suite = loader.discover(str(tests_dir), pattern="test_*.py")
    
    # Run tests with verbosity
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Return 0 if all tests passed, 1 otherwise
    return 0 if result.wasSuccessful() else 1


def main() -> int:
    """Main entry point for the test runner.
    
    Returns:
        Exit code (0 for success, non-zero for failure).
    """
    # Ensure the project root is in the Python path
    project_root = Path(__file__).parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))
    
    # Try pytest first, fall back to unittest
    try:
        import pytest
        print("Running tests with pytest...")
        return run_with_pytest()
    except ImportError:
        print("pytest not available, falling back to unittest...")
        return run_with_unittest()


if __name__ == "__main__":
    sys.exit(main())
