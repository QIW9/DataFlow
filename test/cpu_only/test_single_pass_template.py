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


@pytest.mark.parametrize("policy", ["raise", "empty"])
@pytest.mark.parametrize("bind_missing", [False, True])
def test_unbound_placeholder_is_checked_before_serving(tmp_path, service, exchanges, policy, bind_missing):
    from dataflow.operators.core_text import FormatStrPromptedGenerator
    from dataflow.prompts.core_text import FormatStrPrompt

    prompt = FormatStrPrompt("Title {a}. Body {b}", on_missing=policy)
    store = storage(tmp_path, [{"title": "Hello"}])
    generator = FormatStrPromptedGenerator(service, prompt_template=prompt)
    bindings = {"a": "title"}
    if bind_missing:
        bindings["b"] = "absent"
    if policy == "raise":
        with pytest.raises(KeyError):
            generator.run(store.step(), **bindings)
        assert not exchanges and not (tmp_path / "out_step1.jsonl").exists()
    else:
        generator.run(store.step(), **bindings)
        assert [p for p, _ in exchanges] == ["Title Hello. Body "]


def test_inserted_values_are_not_reparsed(tmp_path, service, exchanges):
    from dataflow.operators.core_text import FormatStrPromptedGenerator
    from dataflow.prompts.core_text import FormatStrPrompt

    prompt = FormatStrPrompt("{a} | {b}")
    store = storage(tmp_path, [{"title": "literal {b}", "text": "literal {a}"}])
    generator = FormatStrPromptedGenerator(service, prompt_template=prompt)
    generator.run(store.step(), a="title", b="text")
    assert [p for p, _ in exchanges] == ["literal {b} | literal {a}"]
    assert result(tmp_path)[0]["generated_content"] == exchanges[0][1]


def test_json_examples_and_repeated_named_fields_are_preserved():
    from dataflow.prompts.core_text import FormatStrPrompt

    template = FormatStrPrompt('{"result": 42} — {name} {name}')
    assert template.build_prompt({"name"}, name=r"\n") == '{"result": 42} — \\n \\n'
