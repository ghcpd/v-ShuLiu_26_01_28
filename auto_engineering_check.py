from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import List


ROOT = Path(__file__).resolve().parent


def _requirements_has_mock(requirements_text: str) -> bool:
    for line in requirements_text.splitlines():
        cleaned = line.strip()
        if not cleaned or cleaned.startswith("#"):
            continue
        package = cleaned.split("==")[0].strip().lower()
        if package == "mock":
            return True
    return False


def _tests_import_unittest_mock(test_text: str) -> bool:
    has_stdlib_import = "unittest.mock" in test_text or "from unittest import mock" in test_text
    lines = [line.strip() for line in test_text.splitlines() if line.strip()]
    has_external_mock = any(
        line == "import mock" or line.startswith("from mock import") for line in lines
    )
    return has_stdlib_import and not has_external_mock


def _run_pytest() -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "pytest"],
        text=True,
        capture_output=True,
    )


def main() -> int:
    requirements_path = ROOT / "requirements.txt"
    test_path = ROOT / "tests" / "test_mock_usage.py"
    logs_dir = ROOT / "logs"
    logs_dir.mkdir(exist_ok=True)
    log_path = logs_dir / "engineering_check.log"

    problems: List[str] = []

    pytest_result = _run_pytest()
    tests_passed = pytest_result.returncode == 0
    if not tests_passed:
        problems.append("pytest returned non-zero exit code")

    requirements_text = requirements_path.read_text(encoding="utf-8")
    if _requirements_has_mock(requirements_text):
        problems.append("requirements.txt lists external mock package")

    test_text = test_path.read_text(encoding="utf-8")
    if not _tests_import_unittest_mock(test_text):
        problems.append("tests/test_mock_usage.py does not import unittest.mock")

    with log_path.open("w", encoding="utf-8") as handle:
        handle.write("Engineering check summary\n")
        handle.write(f"Tests passed: {tests_passed}\n")
        handle.write(
            f"Dependency declarations consistent: {not _requirements_has_mock(requirements_text)}\n"
        )
        handle.write(
            f"Test imports consistent: {_tests_import_unittest_mock(test_text)}\n"
        )
        if problems:
            handle.write("Problems detected:\n")
            for problem in problems:
                handle.write(f"- {problem}\n")
        else:
            handle.write("No problems detected.\n")

    return 0 if not problems else 1


if __name__ == "__main__":
    raise SystemExit(main())
