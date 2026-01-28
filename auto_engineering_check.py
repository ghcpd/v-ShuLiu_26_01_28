from __future__ import annotations

import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parent


@dataclass(frozen=True)
class CheckResult:
    ok: bool
    details: str


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def run_pytest() -> CheckResult:
    completed = subprocess.run([sys.executable, "-m", "pytest"], cwd=ROOT)
    if completed.returncode == 0:
        return CheckResult(True, "pytest exited with code 0")
    return CheckResult(False, f"pytest exited with code {completed.returncode}")


def check_requirements_no_mock(requirements_path: Path) -> CheckResult:
    if not requirements_path.exists():
        return CheckResult(False, "requirements.txt not found")

    text = _read_text(requirements_path)
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        name = re.split(r"[<=>\[]", stripped, maxsplit=1)[0].strip()
        if name.lower() == "mock":
            return CheckResult(False, "requirements.txt lists external 'mock' dependency")

    return CheckResult(True, "requirements.txt does not list external 'mock'")


def check_tests_import_unittest_mock(test_path: Path) -> CheckResult:
    if not test_path.exists():
        return CheckResult(False, "tests/test_mock_usage.py not found")

    text = _read_text(test_path)

    # Light static checks: ensure we aren't importing the third-party 'mock' package.
    if re.search(r"^\s*import\s+mock\b", text, flags=re.MULTILINE):
        return CheckResult(False, "tests/test_mock_usage.py imports 'mock'")
    if re.search(r"^\s*from\s+mock\s+import\b", text, flags=re.MULTILINE):
        return CheckResult(False, "tests/test_mock_usage.py imports from 'mock'")

    if "unittest.mock" not in text and "from unittest" not in text:
        return CheckResult(False, "tests/test_mock_usage.py does not appear to use unittest.mock")

    return CheckResult(True, "tests/test_mock_usage.py uses unittest.mock")


def write_log(results: dict[str, CheckResult], log_path: Path) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)

    lines: list[str] = []
    overall_ok = all(r.ok for r in results.values())
    lines.append(f"overall_ok={overall_ok}")

    for name, result in results.items():
        lines.append(f"{name}.ok={result.ok}")
        lines.append(f"{name}.details={result.details}")

    log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    results: dict[str, CheckResult] = {}

    results["pytest"] = run_pytest()
    results["requirements"] = check_requirements_no_mock(ROOT / "requirements.txt")
    results["test_imports"] = check_tests_import_unittest_mock(ROOT / "tests" / "test_mock_usage.py")

    log_path = ROOT / "logs" / "engineering_check.log"
    write_log(results, log_path)

    return 0 if all(r.ok for r in results.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
