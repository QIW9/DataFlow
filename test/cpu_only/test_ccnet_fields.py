import json

import pytest

from dataflow.operators.text_pt import CCNetDeduplicateFilter
from dataflow.utils.storage import FileStorage

pytestmark = pytest.mark.cpu


def run_operator(tmp_path, operator, rows, **kwargs):
    src = tmp_path / "source.jsonl"
    src.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    store = FileStorage(str(src), str(tmp_path), "out")
    operator.run(store.step(), **kwargs)
    data = (tmp_path / "out_step1.jsonl").read_text(encoding="utf-8")
    return [json.loads(line) for line in data.splitlines() if line.strip()]


def test_ccnet_preserves_embedded_delimiters(tmp_path):
    pairs = [("alpha", "beta\nb:\ngamma"), ("alpha\nb:\nbeta", "gamma")]
    rows = [{"id": i, "a": a, "b": b} for i, (a, b) in enumerate(pairs + pairs)]
    data = run_operator(tmp_path, CCNetDeduplicateFilter(), rows, input_keys=["a", "b"])
    assert [row["id"] for row in data] == [0, 1]
