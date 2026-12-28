import json

import pytest

from dataflow.operators.general_text import NgramHashDeduplicateFilter
from dataflow.utils.storage import FileStorage

pytestmark = pytest.mark.cpu


def run_operator(tmp_path, operator, rows, **kwargs):
    src = tmp_path / "source.jsonl"
    src.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    store = FileStorage(str(src), str(tmp_path), "out")
    operator.run(store.step(), **kwargs)
    data = (tmp_path / "out_step1.jsonl").read_text(encoding="utf-8")
    return [json.loads(line) for line in data.splitlines() if line.strip()]


@pytest.mark.parametrize("n", [3, 5])
def test_short_texts_use_whole_values(tmp_path, n):
    texts = ["好", "坏", "红", "绿", "A", "AB", "CD", "好", "ABCDE", "A", "ABCDE"]
    rows = [{"id": i, "text": t} for i, t in enumerate(texts)]
    data = run_operator(tmp_path, NgramHashDeduplicateFilter(n_gram=n), rows, input_key="text")
    assert [row["id"] for row in data] == [0, 1, 2, 3, 4, 5, 6, 8]
