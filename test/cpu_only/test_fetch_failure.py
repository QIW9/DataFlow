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


def test_failed_fetch_does_not_publish_training_text(tmp_path, tokenizer):
    import threading
    from functools import partial
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
    from dataflow.operators.knowledge_cleaning import FileOrURLToMarkdownConverterLocal, KBCChunkGeneratorBatch

    path = tmp_path / "article.html"
    write_article(path, "green")
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(tmp_path))) as site:
        worker = threading.Thread(target=site.serve_forever, daemon=True)
        worker.start()
        try:
            url = f"http://127.0.0.1:{site.server_port}/missing.html"
            store = storage(tmp_path, [{"source": url}, {"source": str(path)}])
            converter = FileOrURLToMarkdownConverterLocal(intermediate_dir=str(tmp_path / "md"))
            converter.run(store.step())
        finally:
            site.shutdown()
            worker.join()
    op = KBCChunkGeneratorBatch(tokenizer_name=tokenizer, chunk_size=256, chunk_overlap=0, min_tokens_per_chunk=1)
    op.run(store.step())
    bad, good = result(tmp_path, step=2)
    assert bad["text_path"] == bad["chunk_path"] == ""
    assert "green" in Path(good["chunk_path"]).read_text()
    assert not (tmp_path / "md" / "url_0.md").exists()


def test_empty_local_html_leaves_no_markdown(tmp_path):
    from dataflow.operators.knowledge_cleaning import FileOrURLToMarkdownConverterLocal

    path = tmp_path / "empty.html"
    path.write_text("<html><body></body></html>", encoding="utf-8")
    store = storage(tmp_path, [{"source": str(path)}])
    output = tmp_path / "markdown"
    FileOrURLToMarkdownConverterLocal(intermediate_dir=str(output)).run(store.step())
    assert result(tmp_path)[0]["text_path"] == ""
    assert not (output / "empty.md").exists()
