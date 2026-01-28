"""
Self-check test to verify the dependency cleanup and refactoring are correct.
"""
import os
import ast
from pathlib import Path
from unittest import mock

from src.app import add


def test_add_behavior_unchanged():
    """Verify that the add function still works correctly."""
    assert add(1, 2) == 3
    assert add(-1, 1) == 0
    assert add(0, 0) == 0


def test_unittest_mock_works():
    """Verify that unittest.mock can be imported and used correctly."""
    mock_obj = mock.Mock(return_value=42)
    assert mock_obj() == 42
    mock_obj.assert_called_once()


def test_requirements_no_external_mock():
    """Verify that requirements.txt does not contain the external mock package."""
    requirements_path = Path(__file__).parent.parent / "requirements.txt"
    with open(requirements_path, "r") as f:
        content = f.read().lower()
    
    # Ensure 'mock' is not listed as a standalone package
    lines = [line.strip() for line in content.split('\n') if line.strip() and not line.startswith('#')]
    mock_lines = [line for line in lines if line.startswith('mock')]
    
    assert len(mock_lines) == 0, f"Found 'mock' package in requirements.txt: {mock_lines}"


def test_test_file_uses_unittest_mock():
    """Verify that test_mock_usage.py imports from unittest.mock."""
    test_file_path = Path(__file__).parent / "test_mock_usage.py"
    with open(test_file_path, "r") as f:
        tree = ast.parse(f.read())
    
    # Check for 'from unittest import mock' or 'from unittest.mock import ...'
    has_unittest_import = False
    has_bare_mock_import = False
    
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            if node.module == "unittest" and any(alias.name == "mock" for alias in node.names):
                has_unittest_import = True
            elif node.module and "unittest.mock" in node.module:
                has_unittest_import = True
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "mock":
                    has_bare_mock_import = True
    
    assert has_unittest_import, "test_mock_usage.py should import from unittest.mock"
    assert not has_bare_mock_import, "test_mock_usage.py should not import bare 'mock' package"


def test_shared_test_runner_exists():
    """Verify that the shared test runner script exists."""
    runner_path = Path(__file__).parent.parent / "scripts" / "run_tests.py"
    assert runner_path.exists(), "scripts/run_tests.py should exist"


def test_github_workflow_exists():
    """Verify that the GitHub Actions workflow file exists."""
    workflow_path = Path(__file__).parent.parent / ".github" / "workflows" / "tests.yml"
    assert workflow_path.exists(), ".github/workflows/tests.yml should exist"
