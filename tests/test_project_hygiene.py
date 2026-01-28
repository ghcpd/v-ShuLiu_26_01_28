from pathlib import Path


def test_requirements_do_not_include_mock() -> None:
    requirements_path = Path(__file__).resolve().parents[1] / "requirements.txt"
    requirements = requirements_path.read_text(encoding="utf-8")
    lowered = requirements.lower()
    assert "mock==" not in lowered
    assert "mock" not in [line.strip().split("==")[0] for line in lowered.splitlines() if line.strip()]


def test_tests_use_unittest_mock() -> None:
    test_path = Path(__file__).resolve().parent / "test_mock_usage.py"
    contents = test_path.read_text(encoding="utf-8")
    assert "unittest.mock" in contents or "from unittest import mock" in contents
    lines = [line.strip() for line in contents.splitlines() if line.strip()]
    assert not any(
        line == "import mock" or line.startswith("from mock import") for line in lines
    )
