"""
Engineering check script for automated verification of PR #141 requirements.

This script:
1. Runs pytest and captures the exit code
2. Verifies requirements.txt does not list the external mock package
3. Performs static check that tests import from unittest.mock
4. Writes a log file summarizing results
5. Exits with code 0 only if all checks pass
"""
import ast
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def ensure_logs_directory() -> Path:
    """Ensure the logs directory exists and return its path."""
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)
    return logs_dir


def run_pytest() -> tuple[bool, str]:
    """
    Run pytest and return success status and output.

    Returns:
        Tuple of (success: bool, output: str)
    """
    try:
        result = subprocess.run(
            ["python", "-m", "pytest", "-v"],
            capture_output=True,
            text=True,
            timeout=120
        )
        output = result.stdout + result.stderr
        success = result.returncode == 0
        return success, output
    except subprocess.TimeoutExpired:
        return False, "ERROR: pytest timed out after 120 seconds"
    except Exception as e:
        return False, f"ERROR: Failed to run pytest: {e}"


def check_requirements_no_mock() -> tuple[bool, str]:
    """
    Check that requirements.txt does not contain the external mock package.

    Returns:
        Tuple of (success: bool, message: str)
    """
    requirements_path = Path("requirements.txt")

    if not requirements_path.exists():
        return False, "requirements.txt not found"

    content = requirements_path.read_text()
    lines = [line.strip().lower() for line in content.splitlines() if line.strip()]

    for line in lines:
        # Skip comments
        if line.startswith("#"):
            continue
        # Check for mock package (various formats)
        if line.startswith("mock==") or line.startswith("mock>=") or line == "mock":
            return False, f"requirements.txt still contains mock package: {line}"

    return True, "requirements.txt does not contain external mock package"


def check_test_imports_unittest_mock() -> tuple[bool, str]:
    """
    Perform static analysis to verify tests import from unittest.mock.

    Returns:
        Tuple of (success: bool, message: str)
    """
    test_file_path = Path("tests/test_mock_usage.py")

    if not test_file_path.exists():
        return False, "tests/test_mock_usage.py not found"

    try:
        content = test_file_path.read_text()
        tree = ast.parse(content)

        has_unittest_mock_import = False
        has_external_mock_import = False
        external_mock_details = []

        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                if node.module == "unittest.mock":
                    has_unittest_mock_import = True
                elif node.module == "mock":
                    has_external_mock_import = True
                    external_mock_details.append(f"from mock import ... at line {node.lineno}")
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name == "mock":
                        has_external_mock_import = True
                        external_mock_details.append(f"import mock at line {node.lineno}")

        if has_external_mock_import:
            return False, f"test_mock_usage.py still imports external mock: {external_mock_details}"

        if not has_unittest_mock_import:
            return False, "test_mock_usage.py does not import from unittest.mock"

        return True, "test_mock_usage.py correctly imports from unittest.mock"

    except SyntaxError as e:
        return False, f"Syntax error in test_mock_usage.py: {e}"
    except Exception as e:
        return False, f"Error analyzing test_mock_usage.py: {e}"


def check_consolidated_script_exists() -> tuple[bool, str]:
    """
    Check that the consolidated test runner script exists.

    Returns:
        Tuple of (success: bool, message: str)
    """
    script_path = Path("scripts/run_tests.py")

    if not script_path.exists():
        return False, "scripts/run_tests.py not found (test runner not consolidated)"

    # Check that old scripts are removed
    old_scripts = []
    if Path("scripts/run_tests_local.py").exists():
        old_scripts.append("run_tests_local.py")
    if Path("scripts/run_tests_ci.py").exists():
        old_scripts.append("run_tests_ci.py")

    if old_scripts:
        return False, f"Old duplicate scripts still exist: {old_scripts}"

    return True, "Test runner scripts consolidated successfully"


def check_github_workflow_exists() -> tuple[bool, str]:
    """
    Check that GitHub Actions workflow exists.

    Returns:
        Tuple of (success: bool, message: str)
    """
    workflow_path = Path(".github/workflows/tests.yml")

    if not workflow_path.exists():
        return False, ".github/workflows/tests.yml not found"

    content = workflow_path.read_text()

    # Basic sanity checks
    if "pytest" not in content:
        return False, "Workflow does not appear to run pytest"

    if "requirements.txt" not in content:
        return False, "Workflow does not appear to install from requirements.txt"

    return True, "GitHub Actions workflow exists and appears valid"


def write_log(logs_dir: Path, results: dict) -> str:
    """
    Write engineering check log file.

    Args:
        logs_dir: Directory for log files
        results: Dictionary of check results

    Returns:
        Path to the log file as string
    """
    log_path = logs_dir / "engineering_check.log"

    with open(log_path, "w") as f:
        f.write("=" * 60 + "\n")
        f.write("Engineering Check Log\n")
        f.write(f"Generated: {datetime.now().isoformat()}\n")
        f.write("=" * 60 + "\n\n")

        all_passed = True

        # Test results
        f.write("## Pytest Results\n")
        f.write("-" * 40 + "\n")
        if results["pytest"]["success"]:
            f.write("Status: PASSED\n")
        else:
            f.write("Status: FAILED\n")
            all_passed = False
        f.write(f"Details:\n{results['pytest']['output'][:2000]}\n\n")

        # Dependency check
        f.write("## Dependency Check (no external mock)\n")
        f.write("-" * 40 + "\n")
        if results["requirements"]["success"]:
            f.write("Status: PASSED\n")
        else:
            f.write("Status: FAILED\n")
            all_passed = False
        f.write(f"Details: {results['requirements']['message']}\n\n")

        # Import check
        f.write("## Import Check (unittest.mock usage)\n")
        f.write("-" * 40 + "\n")
        if results["imports"]["success"]:
            f.write("Status: PASSED\n")
        else:
            f.write("Status: FAILED\n")
            all_passed = False
        f.write(f"Details: {results['imports']['message']}\n\n")

        # Script consolidation check
        f.write("## Script Consolidation Check\n")
        f.write("-" * 40 + "\n")
        if results["scripts"]["success"]:
            f.write("Status: PASSED\n")
        else:
            f.write("Status: FAILED\n")
            all_passed = False
        f.write(f"Details: {results['scripts']['message']}\n\n")

        # Workflow check
        f.write("## GitHub Workflow Check\n")
        f.write("-" * 40 + "\n")
        if results["workflow"]["success"]:
            f.write("Status: PASSED\n")
        else:
            f.write("Status: FAILED\n")
            all_passed = False
        f.write(f"Details: {results['workflow']['message']}\n\n")

        # Summary
        f.write("=" * 60 + "\n")
        f.write("SUMMARY\n")
        f.write("=" * 60 + "\n")
        if all_passed:
            f.write("All checks PASSED. The implementation meets PR #141 requirements.\n")
        else:
            f.write("Some checks FAILED. Please review the details above.\n")

    return str(log_path)


def main() -> int:
    """
    Main entry point for the engineering check.

    Returns:
        Exit code (0 if all checks pass, non-zero otherwise)
    """
    print("Running engineering checks...")
    print("=" * 50)

    # Ensure we're in the project root
    if not Path("requirements.txt").exists():
        print("ERROR: requirements.txt not found. Are you in the project root?")
        return 1

    logs_dir = ensure_logs_directory()

    results = {}

    # Run all checks
    print("\n[1/5] Running pytest...")
    pytest_success, pytest_output = run_pytest()
    results["pytest"] = {"success": pytest_success, "output": pytest_output}
    print(f"      {'PASSED' if pytest_success else 'FAILED'}")

    print("\n[2/5] Checking requirements.txt for external mock...")
    req_success, req_message = check_requirements_no_mock()
    results["requirements"] = {"success": req_success, "message": req_message}
    print(f"      {'PASSED' if req_success else 'FAILED'}: {req_message}")

    print("\n[3/5] Checking test imports use unittest.mock...")
    import_success, import_message = check_test_imports_unittest_mock()
    results["imports"] = {"success": import_success, "message": import_message}
    print(f"      {'PASSED' if import_success else 'FAILED'}: {import_message}")

    print("\n[4/5] Checking script consolidation...")
    script_success, script_message = check_consolidated_script_exists()
    results["scripts"] = {"success": script_success, "message": script_message}
    print(f"      {'PASSED' if script_success else 'FAILED'}: {script_message}")

    print("\n[5/5] Checking GitHub workflow...")
    workflow_success, workflow_message = check_github_workflow_exists()
    results["workflow"] = {"success": workflow_success, "message": workflow_message}
    print(f"      {'PASSED' if workflow_success else 'FAILED'}: {workflow_message}")

    # Write log file
    log_path = write_log(logs_dir, results)
    print(f"\nLog written to: {log_path}")

    # Determine overall result
    all_passed = all([
        results["pytest"]["success"],
        results["requirements"]["success"],
        results["imports"]["success"],
        results["scripts"]["success"],
        results["workflow"]["success"],
    ])

    print("\n" + "=" * 50)
    if all_passed:
        print("ALL CHECKS PASSED")
        return 0
    else:
        print("SOME CHECKS FAILED - see log for details")
        return 1


if __name__ == "__main__":
    sys.exit(main())
