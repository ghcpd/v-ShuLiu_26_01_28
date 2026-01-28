import subprocess


def main() -> None:
    # Simple helper used by developers locally; currently duplicates CI logic.
    subprocess.check_call(["pytest"])


if __name__ == "__main__":
    main()
