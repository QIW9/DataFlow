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


@pytest.mark.parametrize("collision", ["result", "outcomes", "state", "link", "hardlink"])
def test_ledger_path_conflicts_precede_all_side_effects(tmp_path, collision, service, exchanges):
    from dataflow.utils.jsonl_reader import JSONLReadPolicy
    from dataflow.utils.record_execution import RecordedGenerationRunner

    source = tmp_path / "in.jsonl"
    source.write_text('{"text":"hello"}\nbroken\n{"text":"bye"}\n')
    output = tmp_path / "out.jsonl"
    output.write_text("previous")
    state = tmp_path / "ledger"
    errors = {
        "result": output, "outcomes": tmp_path / "out.outcomes.jsonl",
        "state": state / "identity.json", "link": tmp_path / "alias", "hardlink": tmp_path / "alias",
    }[collision]
    if collision == "link":
        errors.symlink_to(output)
    if collision == "hardlink":
        os.link(output, errors)
    runner = RecordedGenerationRunner(service, state, {"version": 1})
    with pytest.raises(ValueError, match="Read error ledger"):
        runner.run(source, output, input_key="text", read_policy=JSONLReadPolicy(errors))
    assert not exchanges
    assert output.read_text() == "previous"
    assert not state.exists()


def test_distinct_ledger_retains_bad_line(tmp_path, service, exchanges):
    from dataflow.utils.jsonl_reader import JSONLReadPolicy
    from dataflow.utils.record_execution import RecordedGenerationRunner

    source = tmp_path / "in.jsonl"
    source.write_text('{"text":"hello"}\nbroken\n{"text":"bye"}\n')
    output = tmp_path / "out.jsonl"
    errors = tmp_path / "bad.jsonl"
    runner = RecordedGenerationRunner(service, tmp_path / "ledger", {"version": 1})
    runner.run(source, output, input_key="text", read_policy=JSONLReadPolicy(errors))
    assert len(exchanges) == len(output.read_text().splitlines()) == 2
    assert json.loads(errors.read_text())["line"] == 2
