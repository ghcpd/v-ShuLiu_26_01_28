from scripts.run_tests import run


def main() -> None:
    # CI helper delegates to shared runner with quiet flag for compact output.
    run(["-q"])


if __name__ == "__main__":
    main()
