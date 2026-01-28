"""
CI test runner - delegates to the shared run_tests module with quiet mode.
"""
from run_tests import run_tests
import sys


def main() -> None:
    sys.exit(run_tests(quiet=True))


if __name__ == "__main__":
    main()
