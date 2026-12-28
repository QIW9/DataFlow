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


@pytest.mark.parametrize("grade,lo,hi", [(4, 1, 5), (8, 6, 10)])
def test_filter_uses_actual_model_reply(tmp_path, service, exchanges, grade, lo, hi):
    from dataflow.operators.core_text import PromptedFilter

    store = storage(tmp_path, [{"raw_content": "This text is good."}])
    prompt = f"Reply with the exact number {grade} only. Text: "
    PromptedFilter(service, prompt, min_score=lo, max_score=hi).run(store.step())
    actual = int(exchanges[0][1])
    assert lo <= actual <= hi
    assert [row["eval"] for row in result(tmp_path)] == [actual]


def test_invalid_reply_is_not_a_zero(tmp_path):
    from dataflow.operators.core_text import PromptedFilter

    class Replies:
        def generate_from_input(self, inputs):
            return ["0", None, "invalid", "-2", "1.5", "0 or 1", " 10 "]

    store = storage(tmp_path, [{"id": i, "raw_content": "text"} for i in range(7)])
    PromptedFilter(Replies(), min_score=-2, max_score=10).run(store.step())
    assert [(r["id"], r["eval"]) for r in result(tmp_path)] == [(0, 0), (3, -2), (6, 10)]
