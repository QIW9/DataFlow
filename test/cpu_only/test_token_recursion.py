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


@pytest.mark.parametrize("limit", [1, 2])
def test_single_character_multi_token_chunk(tmp_path, service, exchanges, limit):
    from dataflow.operators.core_text import ChunkedPromptedGenerator

    src = tmp_path / "source.txt"
    src.write_text("😀", encoding="utf-8")
    store = storage(tmp_path, [{"path": str(src)}])
    generator = ChunkedPromptedGenerator(service, max_chunk_len=limit)
    assert generator._count_tokens("😀") == 2
    if limit == 1:
        with pytest.raises(ValueError, match="single character"):
            generator.run(store.step(), "path", "out")
        assert not exchanges and not list(tmp_path.glob("*llm_output*"))
    else:
        generator.run(store.step(), "path", "out")
        assert len(exchanges) == 1 and exchanges[0][0].endswith("😀")
        assert Path(result(tmp_path)[0]["out"]).read_text() == exchanges[0][1]
    assert src.read_text(encoding="utf-8") == "😀"


def test_indivisible_character_with_an_injected_encoder():
    from dataflow.operators.core_text import ChunkedPromptedGenerator

    class Encoder:
        def encode(self, text):
            return list(text.encode("utf-8"))

    small = ChunkedPromptedGenerator(None, max_chunk_len=1, enc=Encoder())
    with pytest.raises(ValueError, match="single character"):
        small._split_recursive("é")
    exact = ChunkedPromptedGenerator(None, max_chunk_len=2, enc=Encoder())
    assert exact._split_recursive("éé") == ["é", "é"]
