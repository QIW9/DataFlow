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



@pytest.mark.parametrize("record", [True, False])
def test_http_failure_keeps_the_batch_retryable(tmp_path, service, record):
    from dataflow.operators.core_text import PromptedRefiner
    from dataflow.pipeline import BatchedPipelineABC

    class Refine(BatchedPipelineABC):
        def __init__(self):
            super().__init__()
            self.store = FileStorage(str(tmp_path / "input.jsonl"), str(tmp_path), "out")
            self.op = PromptedRefiner(service, system_prompt="Repeat: ")

        def forward(self):
            self.op.run(self.store.step())

    source = tmp_path / "input.jsonl"
    data = '{"raw_content":"Blue cheese"}\n'
    source.write_text(data)
    url = service.api_url
    service.api_url = os.environ["DF_QWEN_URL"].rstrip("/") + "/health"
    service.record_results = record
    job = Refine()
    job.compile()
    with pytest.raises(RuntimeError, match="Refinement failed"):
        job.forward(batch_size=None)
    manifest = tmp_path / ".dataflow_checkpoint" / "manifest.json"
    assert json.loads(manifest.read_text())["step"] == 0
    assert not (tmp_path / "out_step1.jsonl").exists()
    if record:
        assert service.last_results[0]["status"] == "failed"

    service.api_url = url
    job = Refine()
    job.compile()
    job.forward(batch_size=None)
    assert result(tmp_path)[0]["raw_content"].strip()
    assert json.loads(manifest.read_text())["step"] == 1
    assert source.read_text() == data


@pytest.mark.parametrize("value", [None, "", "  "])
def test_invalid_reply_leaves_a_valid_sibling_unpublished(tmp_path, value):
    from dataflow.operators.core_text import PromptedRefiner

    class Replies:
        def generate_from_input(self, prompts):
            return ["valid", value]

    store = storage(tmp_path, [{"raw_content": "A"}, {"raw_content": "B"}])
    with pytest.raises(RuntimeError, match="Refinement failed"):
        PromptedRefiner(Replies()).run(store.step())
    assert not (tmp_path / "out_step1.jsonl").exists()
