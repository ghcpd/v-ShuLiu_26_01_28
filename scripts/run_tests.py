"""
Shared test runner for both local and CI environments.
Consolidates logic from run_tests_local.py and run_tests_ci.py.
"""
import subprocess
import sys
from pathlib import Path


def run_tests(quiet: bool = False) -> int:
    """
    Run pytest with optional quiet mode.
    
    Args:
        quiet: If True, run pytest with -q flag for quieter output
        
    Returns:
        Exit code from pytest
    """
    # Determine the project root (parent of scripts directory)
    project_root = Path(__file__).parent.parent
    
    cmd = [sys.executable, "-m", "pytest"]
    if quiet:
        cmd.append("-q")
    
    return subprocess.call(cmd, cwd=project_root)


def main() -> None:
    # Check if quiet mode is requested via command line
    quiet = "--quiet" in sys.argv or "-q" in sys.argv
    sys.exit(run_tests(quiet=quiet))


if __name__ == "__main__":
    main()
