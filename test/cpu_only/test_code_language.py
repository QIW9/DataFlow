import json

import pytest

from dataflow.operators.code import CodeLengthSampleEvaluator, CodeLengthSampleFilter
from dataflow.utils.storage import FileStorage

pytestmark = pytest.mark.cpu


def run_operator(tmp_path, operator, rows, **kwargs):
    src = tmp_path / "source.jsonl"
    src.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    store = FileStorage(str(src), str(tmp_path), "out")
    operator.run(store.step(), **kwargs)
    data = (tmp_path / "out_step1.jsonl").read_text(encoding="utf-8")
    return [json.loads(line) for line in data.splitlines() if line.strip()]


@pytest.mark.parametrize("key", ["lines", "custom", "sample"])
def test_language_controls_length_thresholds(tmp_path, key):
    rows = [{"id": i, "language": lang, key: ["a" * 1101]} for i, lang in enumerate(["Python", "HTML"])]
    if key == "sample":
        for row in rows:
            row[key] = {"language": row["language"], "lines": row[key]}
            row["language"] = "Python"
    scored = run_operator(tmp_path, CodeLengthSampleEvaluator(), rows, input_key=key)
    assert [row["CodeLengthScore"] for row in scored] == [0, 1]
    kept = run_operator(tmp_path, CodeLengthSampleFilter(min_score=1, max_score=1), rows, input_key=key)
    assert [row["id"] for row in kept] == [1]
