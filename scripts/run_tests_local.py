from scripts.run_tests import run_tests


def main() -> None:
    # Simple helper used by developers locally; now delegates to shared runner.
    exit_code = run_tests()
    if exit_code:
        raise SystemExit(exit_code)


if __name__ == "__main__":
    main()
