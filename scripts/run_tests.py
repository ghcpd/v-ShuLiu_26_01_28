import subprocess
import sys
from typing import Sequence


def run(pytest_args: Sequence[str] | None = None) -> None:
    args = list(pytest_args or [])
    cmd = [sys.executable, "-m", "pytest", *args]
    subprocess.check_call(cmd)


def main(argv: Sequence[str] | None = None) -> None:
    argv = list(argv or sys.argv[1:])
    run(argv)


if __name__ == "__main__":
    main()
