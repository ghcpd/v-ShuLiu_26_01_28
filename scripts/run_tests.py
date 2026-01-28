import subprocess
from typing import List


def run_pytest(extra_args: List[str]) -> None:
    command = ["pytest", *extra_args]
    subprocess.check_call(command)
