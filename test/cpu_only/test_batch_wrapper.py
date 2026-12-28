import json

import pytest

from dataflow.operators.conversations import ValidationFlagFilter
from dataflow.operators.text_sft import QAStructureSampleEvaluator
from dataflow.utils.jsonl_reader import JSONLReadPolicy
from dataflow.utils.storage import BatchedFileStorage, FileStorage
from dataflow.wrapper import BatchWrapper

pytestmark = pytest.mark.cpu


def read_rows(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


@pytest.mark.parametrize("cache", [False, True])
@pytest.mark.parametrize("evaluate", [False, True])
def test_wrapped_outputs_equal_direct_outputs(tmp_path, cache, evaluate):
    source = tmp_path / "input.jsonl"
    records = [
        {"id": i, "prompt": "Q", "answer": "A" if i % 2 else ""}
        if evaluate else {"id": i, "source_valid": bool(i % 2)}
        for i in range(1, 6)
    ]
    source.write_text("".join(json.dumps(row) + "\n" for row in records))
    store = FileStorage(str(source), str(tmp_path), "p")
    control = FileStorage(str(source), str(tmp_path), "direct")
    op = QAStructureSampleEvaluator() if evaluate else ValidationFlagFilter()
    BatchWrapper(op, batch_size=2, batch_cache=cache).run(store.step())
    op.run(control.step())
    result = read_rows(tmp_path / "p_step1.jsonl")
    assert result == read_rows(tmp_path / "direct_step1.jsonl")
    if evaluate:
        assert [r["source_valid"] for r in result] == [True, False, True, False, True]
    else:
        assert [r["id"] for r in result] == [1, 3, 5]


@pytest.mark.parametrize("cache", [False, True])
def test_evaluation_preserves_source_locations_inside_outer_batches(tmp_path, cache):
    source = tmp_path / "qa.jsonl"
    source.write_text("".join(
        ("invalid\n" if i == 3 else "") +
        json.dumps({"id": i, "prompt": "Q", "answer": "A" if i % 2 else ""}) + "\n"
        for i in range(1, 9)
    ))
    store = BatchedFileStorage(
        str(source), str(tmp_path), "qa", jsonl_read_policy=JSONLReadPolicy(tmp_path / "rejects.jsonl"),
    ).step()
    store.batch_size = 3
    op = BatchWrapper(QAStructureSampleEvaluator(), batch_size=2, batch_cache=cache)
    for outer in range(3):
        store.batch_step = outer
        op.run(store)
    rows = read_rows(tmp_path / "qa_step1.jsonl")
    assert [row["id"] for row in rows] == list(range(1, 9))
    errors = [row["source_error"] for row in rows if not row["source_valid"]]
    assert [error["row"] for error in errors] == [2, 4, 6, 8]
    assert [error["source_location"]["line"] for error in errors] == [2, 5, 7, 9]
