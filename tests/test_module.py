"""Test __main__ module execution."""

import subprocess
import sys


def test_module_execution():
    result = subprocess.run(
        [sys.executable, "-m", "fileflow", "--version"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert "fileflow" in result.stdout
