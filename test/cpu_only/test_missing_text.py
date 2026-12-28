import json
import os
from pathlib import Path

import pytest

from dataflow.utils.storage import FileStorage

pytestmark = pytest.mark.cpu


def storage(tmp_path, rows):
    source = tmp_path / "input.jsonl"
    source.write_text("".join(json.dumps(row) + "\n" for row in rows))
    return FileStorage(str(source), str(tmp_path), "out")


def result(tmp_path):
    lines = (tmp_path / "out_step1.jsonl").read_text().splitlines()
    return [json.loads(line) for line in lines if line.strip()]


@pytest.fixture
def service(monkeypatch):
    from dataflow.serving import APILLMServing_request

    url = os.getenv("DF_QWEN_URL")
    if not url:
        pytest.skip("Set DF_QWEN_URL to a local OpenAI-compatible Qwen server")
    assert url.startswith(("http://127.0.0.1:", "http://localhost:"))
    monkeypatch.setenv("DF_API_KEY", "local-test-only")
    client = APILLMServing_request(
        api_url=url.rstrip("/") + "/v1/chat/completions",
        model_name="Qwen2.5-0.5B-Instruct", max_workers=1, max_retries=1,
        record_results=True, max_tokens=16,
    )
    try:
        yield client
    finally:
        client.cleanup()



@pytest.fixture
def exchanges(service):
    log = []

    def capture(response, **kwargs):
        prompt = json.loads(response.request.body)["messages"][-1]["content"]
        answer = response.json()["choices"][0]["message"]["content"]
        log.append((prompt, answer))

    service.session.hooks["response"].append(capture)
    return log


@pytest.mark.parametrize("fmt", ["jsonl", "csv"])
@pytest.mark.parametrize("refine", [True, False])
def test_missing_cells_are_not_prompts(tmp_path, service, exchanges, fmt, refine):
    from dataflow.operators.core_text import PromptedGenerator, PromptedRefiner

    if fmt == "csv":
        src = tmp_path / "input.csv"
        src.write_text("id,raw_content\n1,Hello\n2,\n3,Bye\n")
        store = FileStorage(str(src), str(tmp_path), "out")
    else:
        store = storage(tmp_path, [
            {"id": 1, "raw_content": "Hello"}, {"id": 2}, {"id": 3, "raw_content": "Bye"},
        ])
    if refine:
        PromptedRefiner(service, system_prompt="Repeat: ").run(store.step())
    else:
        PromptedGenerator(service).run(store.step())
    prefix = "Repeat: " if refine else ""
    assert [p for p, _ in exchanges] == [prefix + "Hello", prefix + "Bye"]
    rows = result(tmp_path)
    assert [r["id"] for r in rows] == [1, 2, 3]
    assert rows[1]["raw_content"] is None
    key = "raw_content" if refine else "generated_content"
    assert [rows[i][key] for i in [0, 2]] == [a for _, a in exchanges]
    if not refine:
        assert rows[1][key] == ""


def test_literal_nan_is_user_text(tmp_path, service, exchanges):
    from dataflow.operators.core_text import PromptedGenerator

    store = storage(tmp_path, [{"raw_content": "nan"}, {"raw_content": ""}])
    PromptedGenerator(service).run(store.step())
    assert [p for p, _ in exchanges] == ["nan"]
