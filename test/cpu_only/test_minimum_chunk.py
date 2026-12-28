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


@pytest.mark.parametrize("batch", [False, True])
@pytest.mark.parametrize("minimum,expected", [(1, 1), (2, 1), (10, 0)])
def test_token_minimum_includes_short_documents(tmp_path, tokenizer, batch, minimum, expected):
    from dataflow.operators.knowledge_cleaning import KBCChunkGenerator, KBCChunkGeneratorBatch

    path = tmp_path / "doc.txt"
    path.write_text("red apple")
    store = storage(tmp_path, [{"text_path": str(path)}])
    cls = KBCChunkGeneratorBatch if batch else KBCChunkGenerator
    op = cls(tokenizer_name=tokenizer, chunk_size=16, chunk_overlap=0, min_tokens_per_chunk=minimum)
    op.run(store.step())
    rows = result(tmp_path)
    chunks = json.loads(Path(rows[0]["chunk_path"]).read_text()) if batch else rows
    assert [chunk["raw_chunk"] for chunk in chunks] == ["red apple"] * expected
