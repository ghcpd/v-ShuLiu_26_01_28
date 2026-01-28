from scripts.pytest_runner import run_pytest


def main() -> None:
    # Almost identical to run_tests_local.py; this duplication is intentional
    # to expose a Chore-style clean-up opportunity.
    run_pytest(quiet=True)


if __name__ == "__main__":
    main()
