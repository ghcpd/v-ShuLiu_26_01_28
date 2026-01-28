from __future__ import annotations

import subprocess
from typing import Sequence


def run_pytest(*, quiet: bool, extra_args: Sequence[str] = ()) -> None:
    cmd = ["pytest"]
    if quiet:
        cmd.append("-q")
    cmd.extend(extra_args)
    subprocess.check_call(cmd)
