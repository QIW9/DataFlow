import json

import pytest

from dataflow.operators.general_text import SentenceNumberFilter
from dataflow.utils.storage import FileStorage

pytestmark = pytest.mark.cpu


def run_operator(tmp_path, operator, rows, **kwargs):
    src = tmp_path / "source.jsonl"
    src.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    store = FileStorage(str(src), str(tmp_path), "out")
    operator.run(store.step(), **kwargs)
    data = (tmp_path / "out_step1.jsonl").read_text(encoding="utf-8")
    return [json.loads(line) for line in data.splitlines() if line.strip()]


def test_sentence_threshold_treats_cjk_and_ascii_endings_equally(tmp_path):
    texts = ["甲。乙！丙？", "甲.乙!丙?", "One. Two! Three?", "单句。", "甲！？乙。", "甲。乙!丙？"]
    rows = [{"text": text} for text in texts]
    data = run_operator(tmp_path, SentenceNumberFilter(max_sentences=3), rows, input_key="text")
    assert [row["text"] for row in data] == texts[:3] + [texts[5]]
