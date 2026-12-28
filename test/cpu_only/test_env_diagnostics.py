import importlib.metadata
import os
import subprocess
import sys

import pytest

pytestmark = pytest.mark.cpu


@pytest.mark.parametrize("terminal", [False, True])
def test_environment_report_can_be_redirected(tmp_path, terminal):
    command = [sys.executable, "-m", "dataflow.cli", "env"]
    if terminal:
        if os.name != "posix":
            pytest.skip("Requires a POSIX pseudo-terminal")
        import pty
        master, slave = pty.openpty()
        try:
            proc = subprocess.run(command, cwd=tmp_path, stdout=slave, stderr=subprocess.PIPE, timeout=90)
            data = os.read(master, 8192).decode()
        finally:
            os.close(master)
            os.close(slave)
    else:
        proc = subprocess.run(command, cwd=tmp_path, capture_output=True, text=True, timeout=90)
        data = proc.stdout
    assert proc.returncode == 0, proc.stderr
    assert "Torchvision version: " + importlib.metadata.version("torchvision") in data
    assert "PyTorch version: " + importlib.metadata.version("torch") in data
