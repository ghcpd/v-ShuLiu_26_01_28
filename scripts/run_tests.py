import subprocess
from typing import Iterable, List, Optional


def run_tests(pytest_args: Optional[Iterable[str]] = None) -> int:
    """Run pytest with optional arguments.

    Returns the exit code from pytest. Uses `python -m pytest` for consistency
    across environments.
    """

    args: List[str] = ["python", "-m", "pytest"]
    if pytest_args:
        args.extend(pytest_args)
    return subprocess.call(args)


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(run_tests())
