from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.app import add


ROOT = Path(__file__).resolve().parents[1]


def test_add_behavior_unchanged():
    assert add(1, 2) == 3


def test_requirements_do_not_include_mock():
    requirements = (ROOT / "requirements.txt").read_text(encoding="utf-8")
    assert "mock==" not in requirements
    assert "\nmock\n" not in f"\n{requirements}\n"


def test_test_file_uses_unittest_mock():
    test_file = (ROOT / "tests" / "test_mock_usage.py").read_text(encoding="utf-8")
    assert "import mock" not in test_file
    assert "from mock" not in test_file
    assert "unittest.mock" in test_file or "from unittest" in test_file


def test_report_json_exists_and_mentions_mock():
    report_path = ROOT / "report.json"
    assert report_path.exists(), "report.json must exist"

    data = json.loads(report_path.read_text(encoding="utf-8"))
    assert "issues" in data and isinstance(data["issues"], list)
    assert any(issue.get("package") == "mock" for issue in data["issues"])


def test_auto_engineering_check_script_exists():
    assert (ROOT / "auto_engineering_check.py").exists()


@pytest.mark.parametrize("path", [".github/workflows/tests.yml", "scripts/pytest_runner.py"])
def test_expected_files_present(path: str):
    assert (ROOT / path).exists()
