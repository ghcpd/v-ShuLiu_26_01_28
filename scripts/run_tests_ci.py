from scripts.run_tests import run_tests


def main() -> None:
    # Delegates to shared runner with quiet flag for CI verbosity control.
    exit_code = run_tests(["-q"])
    if exit_code:
        raise SystemExit(exit_code)


if __name__ == "__main__":
    main()
