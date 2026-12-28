import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

pytestmark = pytest.mark.cpu


@pytest.mark.parametrize("name", ["README.md", "README-zh.md"])
def test_quick_start_calls_the_operator(tmp_path, name):
    url = os.getenv("DF_QWEN_URL")
    if not url:
        pytest.skip("Set DF_QWEN_URL to a local OpenAI-compatible model server")
    assert url.startswith(("http://127.0.0.1:", "http://localhost:"))
    text = (Path(__file__).resolve().parents[2] / name).read_text(encoding="utf-8")
    start = text.index("from dataflow.operators.core_text import PromptedGenerator")
    snippet = text[start:text.index("```", start)]
    address = "https://api.openai.com/v1/chat/completions"
    assert address in snippet
    snippet = snippet.replace(address, url + "/v1/chat/completions")
    rows = [{"problem": "What is 17 + 25?"}, {"problem": "If x = 3, compute 2x^2 + 1."}]
    (tmp_path / "input.json").write_text(json.dumps(rows))
    env = dict(os.environ, DF_API_KEY="local-test-only")
    subprocess.run([sys.executable, "-c", snippet], env=env, cwd=tmp_path, timeout=120, check=True)
    output = tmp_path / "cache/dataflow_cache_step_step1.jsonl"
    result = [json.loads(line) for line in output.read_text().splitlines()]
    assert [r["problem"] for r in result] == [r["problem"] for r in rows]
    assert all(row["solution"].strip() for row in result)
