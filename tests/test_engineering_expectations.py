from pathlib import Path
import re

from src.app import add


def _iter_requirements_lines(path: Path):
    for line in path.read_text().splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        yield stripped


def test_requirements_does_not_depend_on_external_mock():
    req_path = Path("requirements.txt")
    assert req_path.exists(), "requirements.txt should exist"
    offending = [ln for ln in _iter_requirements_lines(req_path) if re.match(r"^mock(==|$)", ln, flags=re.IGNORECASE)]
    assert not offending, f"Found unexpected mock dependency lines: {offending}"


def test_test_mock_usage_imports_unittest_mock():
    test_file = Path("tests/test_mock_usage.py")
    content = test_file.read_text()
    # Accept either `from unittest import mock` or `import unittest.mock as mock` style imports
    pattern = re.compile(r"from\s+unittest\s+import\s+mock|import\s+unittest\.mock", re.MULTILINE)
    assert pattern.search(content), "tests/test_mock_usage.py should import unittest.mock"


def test_add_function_still_works():
    assert add(1, 2) == 3
    assert add(-1, 1) == 0
