"""
Self-check tests that verify the implementation of the PR #141 requirements.

These tests ensure:
1. Tests use unittest.mock from the standard library (not external mock package)
2. requirements.txt does not reference the external mock package
3. Required helper files exist
4. Core functionality (add function) still works correctly
"""
import ast
import os
from pathlib import Path

import pytest

from src.app import add


class TestDependencyCleanup:
    """Tests to verify dependency cleanup was done correctly."""

    def test_requirements_does_not_contain_mock(self):
        """Verify that requirements.txt does not list the external mock package."""
        requirements_path = Path("requirements.txt")
        assert requirements_path.exists(), "requirements.txt should exist"

        content = requirements_path.read_text()
        lines = [line.strip().lower() for line in content.splitlines() if line.strip()]

        for line in lines:
            # Check that no line starts with 'mock' (the package name)
            assert not line.startswith("mock=="), (
                f"requirements.txt should not contain 'mock' package, found: {line}"
            )
            assert not line.startswith("mock>="), (
                f"requirements.txt should not contain 'mock' package, found: {line}"
            )
            assert line != "mock", (
                f"requirements.txt should not contain 'mock' package"
            )

    def test_test_file_uses_unittest_mock(self):
        """Verify that test_mock_usage.py imports from unittest.mock."""
        test_file_path = Path("tests/test_mock_usage.py")
        assert test_file_path.exists(), "tests/test_mock_usage.py should exist"

        content = test_file_path.read_text()

        # Parse the AST to check imports properly
        tree = ast.parse(content)

        has_unittest_mock_import = False
        has_external_mock_import = False

        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                if node.module == "unittest.mock":
                    has_unittest_mock_import = True
                elif node.module == "mock":
                    has_external_mock_import = True
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name == "mock":
                        has_external_mock_import = True

        assert has_unittest_mock_import, (
            "test_mock_usage.py should import from unittest.mock"
        )
        assert not has_external_mock_import, (
            "test_mock_usage.py should NOT import external mock package"
        )


class TestRequiredFilesExist:
    """Tests to verify required files and structure exist."""

    def test_consolidated_run_tests_script_exists(self):
        """Verify consolidated test runner script exists."""
        script_path = Path("scripts/run_tests.py")
        assert script_path.exists(), "scripts/run_tests.py should exist"

    def test_old_duplicate_scripts_removed(self):
        """Verify old duplicate scripts have been removed."""
        local_script = Path("scripts/run_tests_local.py")
        ci_script = Path("scripts/run_tests_ci.py")

        assert not local_script.exists(), (
            "scripts/run_tests_local.py should be removed (consolidated)"
        )
        assert not ci_script.exists(), (
            "scripts/run_tests_ci.py should be removed (consolidated)"
        )

    def test_github_workflow_exists(self):
        """Verify GitHub Actions workflow file exists."""
        workflow_path = Path(".github/workflows/tests.yml")
        assert workflow_path.exists(), ".github/workflows/tests.yml should exist"

    def test_report_json_exists(self):
        """Verify report.json file exists with correct structure."""
        import json

        report_path = Path("report.json")
        assert report_path.exists(), "report.json should exist"

        content = report_path.read_text()
        data = json.loads(content)

        assert "issues" in data, "report.json should have 'issues' key"
        assert len(data["issues"]) >= 1, "report.json should have at least one issue"

        # Check first issue is about mock package
        mock_issue = data["issues"][0]
        assert mock_issue["package"] == "mock", "First issue should be about mock package"
        assert mock_issue["original_version"] == "5.1.0", "Original version should be 5.1.0"


class TestCoreFunctionality:
    """Tests to verify core functionality still works."""

    def test_add_function_basic(self):
        """Verify add function works with basic inputs."""
        assert add(1, 2) == 3
        assert add(0, 0) == 0
        assert add(-1, 1) == 0

    def test_add_function_with_larger_numbers(self):
        """Verify add function works with larger numbers."""
        assert add(100, 200) == 300
        assert add(-50, -50) == -100

    def test_add_function_type_hints(self):
        """Verify add function has proper type hints."""
        import inspect
        sig = inspect.signature(add)

        # Check parameters have type hints
        for param_name, param in sig.parameters.items():
            assert param.annotation != inspect.Parameter.empty, (
                f"Parameter '{param_name}' should have type annotation"
            )

        # Check return type hint
        assert sig.return_annotation != inspect.Signature.empty, (
            "add function should have return type annotation"
        )
