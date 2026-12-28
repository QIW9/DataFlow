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


def test_default_matches_explicit_instance(tmp_path, service, exchanges):
    from dataflow.operators.core_text import FormatStrPromptedGenerator
    from dataflow.prompts.core_text import FormatStrPrompt

    default = FormatStrPromptedGenerator(service)
    assert default.prompt_template is not FormatStrPromptedGenerator(service).prompt_template
    explicit = FormatStrPromptedGenerator(service, prompt_template=FormatStrPrompt())
    for generator in [default, explicit]:
        store = storage(tmp_path, [{"text": "world"}])
        generator.run(store.step(), input_text="text")
        assert result(tmp_path)[0]["generated_content"] == exchanges[-1][1]
    assert [p for p, _ in exchanges] == ["world", "world"]


def test_default_prompt_isolated_without_a_server():
    from dataflow.operators.core_text import FormatStrPromptedGenerator
    from dataflow.prompts.core_text import FormatStrPrompt

    first = FormatStrPromptedGenerator(None)
    second = FormatStrPromptedGenerator(None, prompt_template=None)
    assert isinstance(first.prompt_template, FormatStrPrompt)
    assert isinstance(second.prompt_template, FormatStrPrompt)
    assert first.prompt_template is not second.prompt_template
