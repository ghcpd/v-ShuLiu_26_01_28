from pathlib import Path

import tests.test_mock_usage as tmu

from src.app import add


ROOT = Path(__file__).resolve().parents[1]


def test_unittest_mock_module():
    assert getattr(tmu, "mock").__name__ == "unittest.mock"


def test_requirements_does_not_contain_mock():
    req = (ROOT / "requirements.txt").read_text()
    assert "mock" not in req.lower(), "requirements.txt should not reference external 'mock'"


def test_add_function():
    assert add(2, 3) == 5
