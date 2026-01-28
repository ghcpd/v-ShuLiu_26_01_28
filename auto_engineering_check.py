import logging
import re
import subprocess
import sys
from pathlib import Path
from typing import List, Tuple

LOG_DIR = Path("logs")
LOG_FILE = LOG_DIR / "engineering_check.log"
REQUIREMENTS_FILE = Path("requirements.txt")
TEST_FILE = Path("tests") / "test_mock_usage.py"


def ensure_log_dir() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)


def setup_logging() -> logging.Logger:
    ensure_log_dir()
    logger = logging.getLogger("engineering_check")
    logger.setLevel(logging.INFO)
    # Avoid duplicate handlers on repeated runs
    if not logger.handlers:
        fh = logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8")
        formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
        fh.setFormatter(formatter)
        logger.addHandler(fh)
    return logger


def run_pytest(logger: logging.Logger) -> Tuple[int, str, str]:
    logger.info("Running pytest...")
    result = subprocess.run([sys.executable, "-m", "pytest"], capture_output=True, text=True)
    logger.info("Pytest exit code: %s", result.returncode)
    if result.stdout:
        logger.info("Pytest stdout:\n%s", result.stdout)
    if result.stderr:
        logger.warning("Pytest stderr:\n%s", result.stderr)
    return result.returncode, result.stdout, result.stderr


def iter_requirements_lines(path: Path):
    for line in path.read_text().splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        yield stripped


def check_requirements_no_mock(logger: logging.Logger) -> List[str]:
    logger.info("Checking requirements for external 'mock' dependency...")
    if not REQUIREMENTS_FILE.exists():
        msg = f"Missing requirements file: {REQUIREMENTS_FILE}"
        logger.error(msg)
        return [msg]
    offending = [ln for ln in iter_requirements_lines(REQUIREMENTS_FILE) if re.match(r"^mock(==|$)", ln, flags=re.IGNORECASE)]
    if offending:
        msg = f"Found unexpected mock dependency lines: {offending}"
        logger.error(msg)
        return [msg]
    logger.info("No external 'mock' dependency found.")
    return []


def check_test_imports_unittest_mock(logger: logging.Logger) -> List[str]:
    logger.info("Checking that tests import unittest.mock...")
    if not TEST_FILE.exists():
        msg = f"Missing test file: {TEST_FILE}"
        logger.error(msg)
        return [msg]
    content = TEST_FILE.read_text()
    pattern = re.compile(r"from\s+unittest\s+import\s+mock|import\s+unittest\.mock", re.MULTILINE)
    if not pattern.search(content):
        msg = f"{TEST_FILE} does not import unittest.mock"
        logger.error(msg)
        return [msg]
    logger.info("tests/test_mock_usage.py imports unittest.mock as expected.")
    return []


def main() -> int:
    logger = setup_logging()
    failures: List[str] = []

    # 1) Run tests
    pytest_code, _, _ = run_pytest(logger)
    if pytest_code != 0:
        failures.append(f"pytest failed with exit code {pytest_code}")

    # 2) Check requirements
    failures.extend(check_requirements_no_mock(logger))

    # 3) Static import check
    failures.extend(check_test_imports_unittest_mock(logger))

    if failures:
        logger.error("Engineering check FAILED:")
        for f in failures:
            logger.error(" - %s", f)
        return 1

    logger.info("Engineering check PASSED: tests green, dependencies consistent, imports correct.")
    return 0


if __name__ == "main":  # pragma: no cover
    # Typo guard; main should run via __main__ below
    raise SystemExit(main())


if __name__ == "__main__":
    raise SystemExit(main())
