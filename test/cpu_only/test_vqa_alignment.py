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


def test_blank_image_path_preserves_positions(tmp_path, monkeypatch):
    from dataflow.operators.core_vision import PromptedVQAGenerator
    from dataflow.serving import APIVLMServing_openai

    url = os.getenv("DF_VLM_URL")
    if not url:
        pytest.skip("Set DF_VLM_URL to a local OpenAI-compatible vision server with /v1")
    assert url.startswith(("http://127.0.0.1:", "http://localhost:"))
    monkeypatch.setenv("DF_API_KEY", "local-test-only")
    client = APIVLMServing_openai(api_url=url, model_name="SmolVLM", max_workers=1)
    try:
        generator = PromptedVQAGenerator(client, "Describe the image in detail.")
        images = Path(__file__).resolve().parents[2] / "dataflow/example/VQA/pdfimages"
        paths = [str(images / "page_0.jpg"), str(images / "page_2.jpg")]
        control = storage(tmp_path, [{"raw_content": path} for path in paths])
        generator.run(control.step())
        first, last = [row["generated_content"] for row in result(tmp_path)]
        assert first and last
        store = storage(tmp_path, [{"raw_content": path} for path in [paths[0], "", paths[1]]])
        generator.run(store.step())
        assert [r["generated_content"] for r in result(tmp_path)] == [first, "", last]
    finally:
        client.cleanup()


def test_all_empty_images_do_not_request_generation(tmp_path):
    from dataflow.operators.core_vision import PromptedVQAGenerator

    store = storage(tmp_path, [{"raw_content": value} for value in ("", None, "   ")])
    PromptedVQAGenerator(None).run(store.step())
    assert [r["generated_content"] for r in result(tmp_path)] == ["", "", ""]
