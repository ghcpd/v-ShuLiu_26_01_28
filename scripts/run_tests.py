"""
Shared test runner script that consolidates run_tests_local.py and run_tests_ci.py.

This module provides a unified entry point for running tests both locally and in CI.
"""
import argparse
import subprocess
import sys


def run_tests(quiet: bool = False) -> int:
    """
    Run pytest with optional quiet mode.

    Args:
        quiet: If True, run pytest in quiet mode (-q flag).

    Returns:
        The exit code from pytest.
    """
    cmd = ["python", "-m", "pytest"]
    if quiet:
        cmd.append("-q")

    result = subprocess.run(cmd)
    return result.returncode


def main() -> None:
    """Entry point for the test runner."""
    parser = argparse.ArgumentParser(description="Run project tests")
    parser.add_argument(
        "-q", "--quiet",
        action="store_true",
        help="Run tests in quiet mode (useful for CI)"
    )
    parser.add_argument(
        "--ci",
        action="store_true",
        help="Alias for --quiet, intended for CI environments"
    )
    args = parser.parse_args()

    quiet_mode = args.quiet or args.ci
    exit_code = run_tests(quiet=quiet_mode)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
