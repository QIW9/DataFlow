import json
import os
import signal
import subprocess
import sys
import time

import pytest

pytestmark = pytest.mark.cpu


@pytest.mark.skipif(os.name != "posix", reason="POSIX signal semantics")
@pytest.mark.parametrize("terminate", [True, False])
def test_lazy_writers_share_a_shutdown_hook(tmp_path, terminate):
    src = tmp_path / "input.jsonl"
    src.write_text('{"text":"HELLO"}\n')
    script = """
from pathlib import Path
import sys
import time
from dataflow.utils.storage import LazyFileStorage
from dataflow.operators.general_text import LowercaseRefiner

directory = Path(sys.argv[1])
stores = [LazyFileStorage(str(directory / 'input.jsonl'), str(directory), str(i)) for i in range(3)]
for storage in stores:
    LowercaseRefiner().run(storage.step(), input_key='text')
del storage, stores
(directory / 'ready').touch()
if sys.argv[2] == 'wait':
    for _ in range(1500):
        time.sleep(0.02)
"""
    child = subprocess.Popen([sys.executable, "-c", script, str(tmp_path), "wait" if terminate else "exit"])
    try:
        deadline = time.monotonic() + 25
        while not (tmp_path / "ready").exists():
            assert child.poll() is None and time.monotonic() < deadline
            time.sleep(0.02)
        if terminate:
            child.terminate()
        assert child.wait(timeout=15) == (-signal.SIGTERM if terminate else 0)
    finally:
        if child.poll() is None:
            child.kill()
            child.wait()
    files = sorted(tmp_path.glob("*_step1.jsonl"))
    assert [json.loads(p.read_text()) for p in files] == [{"text": "hello"}] * 3
