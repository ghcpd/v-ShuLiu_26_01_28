"""
Engineering check script that validates all fixes are correct.
Runs pytest and performs static checks on the codebase.
"""
import os
import subprocess
import sys
from pathlib import Path
from datetime import datetime


def check_tests_pass() -> tuple[bool, str]:
    """Run pytest and check if tests pass."""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-v"],
            capture_output=True,
            text=True,
            cwd=Path(__file__).parent
        )
        success = result.returncode == 0
        message = f"Tests {'PASSED' if success else 'FAILED'} (exit code: {result.returncode})"
        if not success:
            message += f"\nStderr: {result.stderr[:200] if result.stderr else 'None'}"
        return success, message
    except Exception as e:
        return False, f"Error running tests: {str(e)}"


def check_requirements_no_mock() -> tuple[bool, str]:
    """Verify requirements.txt doesn't list external mock package."""
    requirements_path = Path(__file__).parent / "requirements.txt"
    
    if not requirements_path.exists():
        return False, "requirements.txt not found"
    
    with open(requirements_path, "r") as f:
        content = f.read().lower()
    
    lines = [line.strip() for line in content.split('\n') if line.strip() and not line.startswith('#')]
    mock_lines = [line for line in lines if line.startswith('mock')]
    
    if mock_lines:
        return False, f"Found 'mock' package in requirements.txt: {mock_lines}"
    
    return True, "requirements.txt correctly excludes external mock package"


def check_imports_use_unittest_mock() -> tuple[bool, str]:
    """Check that test files use unittest.mock instead of external mock."""
    test_file = Path(__file__).parent / "tests" / "test_mock_usage.py"
    
    if not test_file.exists():
        return False, "tests/test_mock_usage.py not found"
    
    with open(test_file, "r") as f:
        content = f.read()
    
    # Check for bad imports
    if content.startswith("import mock") or "\nimport mock" in content:
        return False, "test_mock_usage.py still imports bare 'mock' package"
    
    # Check for good imports
    if "from unittest import mock" in content or "from unittest.mock import" in content:
        return True, "test_mock_usage.py correctly uses unittest.mock"
    
    return False, "test_mock_usage.py doesn't import unittest.mock"


def write_log(checks: list[tuple[str, bool, str]]) -> None:
    """Write engineering check log file."""
    log_dir = Path(__file__).parent / "logs"
    log_dir.mkdir(exist_ok=True)
    
    log_path = log_dir / "engineering_check.log"
    
    with open(log_path, "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write(f"Engineering Check Log - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 80 + "\n\n")
        
        all_passed = True
        for check_name, success, message in checks:
            status = "✓ PASS" if success else "✗ FAIL"
            f.write(f"[{status}] {check_name}\n")
            f.write(f"  {message}\n\n")
            if not success:
                all_passed = False
        
        f.write("=" * 80 + "\n")
        if all_passed:
            f.write("OVERALL RESULT: ALL CHECKS PASSED ✓\n")
        else:
            f.write("OVERALL RESULT: SOME CHECKS FAILED ✗\n")
        f.write("=" * 80 + "\n")
    
    print(f"Engineering check log written to: {log_path}")


def main() -> int:
    """Run all engineering checks and return exit code."""
    print("Running engineering checks...")
    print("-" * 80)
    
    checks = [
        ("Tests Pass", *check_tests_pass()),
        ("Requirements Clean", *check_requirements_no_mock()),
        ("Imports Correct", *check_imports_use_unittest_mock()),
    ]
    
    # Print results
    all_passed = True
    for check_name, success, message in checks:
        status = "✓" if success else "✗"
        print(f"{status} {check_name}: {message}")
        if not success:
            all_passed = False
    
    print("-" * 80)
    
    # Write log
    write_log(checks)
    
    if all_passed:
        print("All checks passed!")
        return 0
    else:
        print("Some checks failed. See logs/engineering_check.log for details.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
