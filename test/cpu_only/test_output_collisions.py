import json
import os
from pathlib import Path

import pytest

from dataflow.utils.storage import FileStorage

pytestmark = pytest.mark.cpu


@pytest.fixture
def tokenizer(tmp_path):
    path = Path(os.getenv("DF_ASSETS", "")) / "minilm"
    if path.is_dir():
        return str(path)
    from transformers import BertTokenizerFast

    vocab = tmp_path / "vocab.txt"
    vocab.write_text("[PAD]\n[UNK]\n[CLS]\n[SEP]\n[MASK]\nred\napple\nblue\nsky\ngreen\ngrass\n")
    target = tmp_path / "tokenizer"
    BertTokenizerFast(vocab_file=str(vocab)).save_pretrained(target)
    return str(target)


def storage(tmp_path, rows):
    src = tmp_path / "source.jsonl"
    src.write_text("".join(json.dumps(row) + "\n" for row in rows))
    return FileStorage(str(src), str(tmp_path), "out")


def result(tmp_path, step=1):
    data = (tmp_path / f"out_step{step}.jsonl").read_text(encoding="utf-8")
    return [json.loads(line) for line in data.splitlines() if line.strip()]


def write_article(path, color):
    path.parent.mkdir(exist_ok=True)
    path.write_text(
        f"<html><body><article><h1>A walk on the {color} hills</h1>"
        f"<p>Last summer we walked into the mountains. They were all {color} in the sunlight. "
        f"Our visit was memorable and we saw the {color} hills again the following day.</p>"
        f"<p>There are many kinds of trees. The cliffs along this {color} route offer a gentle "
        "ascent past the forest.</p></article></body></html>"
    )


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



def test_chunk_files_with_identical_stems(tmp_path, tokenizer):
    from dataflow.operators.knowledge_cleaning import KBCChunkGeneratorBatch

    paths = [tmp_path / "book.txt", tmp_path / "book.md"]
    for path, text in zip(paths, ["red apple", "blue sky"]):
        path.write_text(text)
    store = storage(tmp_path, [{"text_path": str(p)} for p in paths])
    op = KBCChunkGeneratorBatch(tokenizer_name=tokenizer, chunk_size=16, chunk_overlap=0, min_tokens_per_chunk=1)
    op.run(store.step())
    outputs = [Path(row["chunk_path"]) for row in result(tmp_path)]
    assert [json.loads(p.read_text())[0]["raw_chunk"] for p in outputs] == ["red apple", "blue sky"]
    assert len(set(outputs)) == 2


def test_articles_in_different_directories(tmp_path):
    from dataflow.operators.knowledge_cleaning import FileOrURLToMarkdownConverterLocal

    colors = ["green", "blue"]
    files = [tmp_path / color / "article.html" for color in colors]
    for path, color in zip(files, colors):
        write_article(path, color)
    store = storage(tmp_path, [{"source": str(p)} for p in files])
    converter = FileOrURLToMarkdownConverterLocal(intermediate_dir=str(tmp_path / "md"))
    converter.run(store.step())
    outputs = [Path(row["text_path"]) for row in result(tmp_path)]
    assert all(color in path.read_text() for color, path in zip(colors, outputs))
    assert len(set(outputs)) == 2


def test_merged_pdfs_with_duplicate_names(tmp_path):
    from pypdf import PdfReader, PdfWriter
    from dataflow.operators.pdf2vqa import PDF_Merger

    rows = []
    for i in (1, 2):
        path = tmp_path / f"p{i}.pdf"
        pdf = PdfWriter()
        for _ in range(i):
            pdf.add_blank_page(width=200 + i, height=300)
        pdf.write(str(path))
        pdf.close()
        rows.append({"name": "book", "files": [str(path)]})
    store = storage(tmp_path, rows)
    merger = PDF_Merger(str(tmp_path / "pdfs"))
    merger.run(store.step(), "files", "name", "merged")
    paths = [row["merged"] for row in result(tmp_path)]
    assert [[page.mediabox.width for page in PdfReader(p).pages] for p in paths] == [[201], [202, 202]]


def test_generated_documents_have_distinct_paths(tmp_path, service):
    from dataflow.operators.core_text import ChunkedPromptedGenerator

    files = [tmp_path / "book.txt", tmp_path / "book.md"]
    for path, letter in zip(files, "AB"):
        path.write_text("Reply only with the capital letter " + letter + ".")
    store = storage(tmp_path, [{"path": str(p)} for p in files])
    generator = ChunkedPromptedGenerator(service, system_prompt="Follow the instruction.")
    generator.run(store.step(), "path", "out")
    paths = [Path(row["out"]) for row in result(tmp_path)]
    assert len(set(paths)) == len(files)
    assert all(p.read_text().strip() for p in paths)
