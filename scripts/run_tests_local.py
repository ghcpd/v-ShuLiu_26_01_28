from scripts.pytest_runner import run_pytest


def main() -> None:
    # Simple helper used by developers locally; currently duplicates CI logic.
    run_pytest(quiet=False)


if __name__ == "__main__":
    main()
