from scripts.run_tests import run_pytest


def main() -> None:
    # Thin wrapper for CI usage.
    run_pytest(["-q"])


if __name__ == "__main__":
    main()
