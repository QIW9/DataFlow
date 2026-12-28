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


@pytest.mark.parametrize("name,first", [
    ("a.json", '{"text":"red apple", "content":"green grass"}'),
    ("a.jsonl", '{"content":"red apple", "body":"green grass"}\n'),
    ("a.json", '[{"text":"red apple"}, {"missing":"value"}]'),
])
def test_files_keep_their_text_slots(tmp_path, tokenizer, name, first):
    from dataflow.operators.knowledge_cleaning import KBCChunkGeneratorBatch

    files = [(name, first), ("b.json", '{"source":"blue sky"}'), ("c.md", "green grass")]
    rows = []
    for filename, text in files:
        path = tmp_path / filename
        path.write_text(text)
        rows.append({"text_path": str(path)})
    store = storage(tmp_path, rows)
    op = KBCChunkGeneratorBatch(tokenizer_name=tokenizer, chunk_size=16, chunk_overlap=0, min_tokens_per_chunk=1)
    op.run(store.step())
    paths = [row["chunk_path"] for row in result(tmp_path)]
    assert paths[1] == ""
    assert [json.loads(Path(path).read_text())[0]["raw_chunk"] for path in paths if path] == [
        "red apple", "green grass",
    ]
