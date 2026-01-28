import subprocess


def main() -> None:
    # Almost identical to run_tests_local.py; this duplication is intentional
    # to expose a Chore-style clean-up opportunity.
    subprocess.check_call(["pytest", "-q"])


if __name__ == "__main__":
    main()
