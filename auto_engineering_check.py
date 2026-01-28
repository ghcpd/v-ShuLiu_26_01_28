import sys
import subprocess
from pathlib import Path
from typing import Tuple

ROOT = Path(__file__).resolve().parent
LOGS_DIR = ROOT / "logs"
LOG_FILE = LOGS_DIR / "engineering_check.log"


def run_pytest() -> Tuple[bool, str]:
    cmd = [sys.executable, "-m", "pytest"]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    output = proc.stdout + "\n" + proc.stderr
    return proc.returncode == 0, output


def check_requirements() -> Tuple[bool, str]:
    req_path = ROOT / "requirements.txt"
    if not req_path.exists():
        return False, "requirements.txt not found"
    content = req_path.read_text().lower()
    if "\nmock" in content or "mock==" in content or " mock" in content:
        return False, "requirements.txt references external 'mock'"
    return True, "requirements.txt is clean (no external 'mock')"


def static_check_tests() -> Tuple[bool, str]:
    test_path = ROOT / "tests" / "test_mock_usage.py"
    if not test_path.exists():
        return False, "tests/test_mock_usage.py not found"
    content = test_path.read_text()
    if "from unittest import mock" in content or "import unittest.mock" in content:
        return True, "tests/test_mock_usage.py uses unittest.mock"
    return False, "tests/test_mock_usage.py does not use unittest.mock"


def main() -> int:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    tests_ok, tests_output = run_pytest()
    reqs_ok, reqs_msg = check_requirements()
    static_ok, static_msg = static_check_tests()

    all_ok = tests_ok and reqs_ok and static_ok

    lines = [
        "Auto Engineering Check",
        f"tests_ok: {tests_ok}",
        f"requirements_ok: {reqs_ok} - {reqs_msg}",
        f"static_check_ok: {static_ok} - {static_msg}",
        "\n--- Pytest Output ---\n",
        tests_output,
    ]

    LOG_FILE.write_text("\n".join(lines))

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
