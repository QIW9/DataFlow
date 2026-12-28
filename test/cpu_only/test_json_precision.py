import json

import pytest

from dataflow.operators.general_text import LowercaseRefiner
from dataflow.pipeline import BatchedPipelineABC
from dataflow.utils.storage import BatchedFileStorage, FileStorage, LazyFileStorage, StreamBatchedFileStorage

pytestmark = pytest.mark.cpu


class Lower(BatchedPipelineABC):
    def __init__(self, storage):
        super().__init__()
        self.storage = storage
        self.lower = LowercaseRefiner()

    def forward(self):
        self.lower.run(self.storage.step(), input_key="text")


@pytest.mark.parametrize("cls,fmt", [
    (FileStorage, "json"), (FileStorage, "jsonl"), (LazyFileStorage, "jsonl"),
    (BatchedFileStorage, "jsonl"), (StreamBatchedFileStorage, "jsonl"),
])
def test_float_round_trip_after_lowercasing(tmp_path, cls, fmt):
    values = [1.23e-11, 0.1234567890123, 0.1, -5.7e-14]
    src = tmp_path / "in.jsonl"
    src.write_text("".join(json.dumps({"text": "A", "weight": v}) + "\n" for v in values))
    kwargs = {"save_on_exit": False} if cls is LazyFileStorage else {}
    store = cls(str(src), str(tmp_path), "p", fmt, **kwargs)
    job = Lower(store)
    job.compile()
    job.forward(batch_size=2 if issubclass(cls, BatchedFileStorage) else None)
    if cls is LazyFileStorage:
        store.flush_all()
    data = (tmp_path / ("p_step1." + fmt)).read_text()
    rows = json.loads(data) if fmt == "json" else [json.loads(line) for line in data.splitlines()]
    assert rows == [{"text": "a", "weight": x} for x in values]


@pytest.mark.parametrize("fmt", ["jsonl", "json"])
def test_nested_weights_and_missing_values(tmp_path, fmt):
    row = {"url": "示例/a", "weights": [1e-11, 1.2345678901234567, float("nan"), float("inf")]}
    store = FileStorage(str(tmp_path / "input.jsonl"), str(tmp_path), "nested", fmt).step()
    store.write([row])
    record = json.loads((tmp_path / ("nested_step1." + fmt)).read_text())
    if fmt == "json":
        record, = record
    assert record == {"url": "示例/a", "weights": [1e-11, 1.2345678901234567, None, None]}


@pytest.mark.parametrize("cls,fmt", [
    (FileStorage, "json"), (FileStorage, "jsonl"), (LazyFileStorage, "jsonl"),
    (BatchedFileStorage, "jsonl"), (StreamBatchedFileStorage, "jsonl"),
])
@pytest.mark.parametrize("as_frame", [False, True])
def test_pandas_missing_weights_are_null_without_coercing_text(tmp_path, cls, fmt, as_frame):
    import pandas as pd

    rows = [
        {"value": pd.NA, "weights": [1.23e-11, {"missing": pd.NaT}]},
        {"value": pd.NaT, "weights": [pd.NA, 0.1234567890123]},
        {"value": "<NA>", "weights": ["NaT", "nan"]},
    ]
    opts = {"save_on_exit": False} if cls is LazyFileStorage else {}
    store = cls(str(tmp_path / "input.jsonl"), str(tmp_path), "p", fmt, **opts).step()
    store.write(pd.DataFrame(rows, dtype=object) if as_frame else rows)
    if cls is LazyFileStorage:
        store.flush_all()
    data = (tmp_path / ("p_step1." + fmt)).read_text()
    result = json.loads(data) if fmt == "json" else [json.loads(s) for s in data.splitlines()]
    assert result == [
        {"value": None, "weights": [1.23e-11, {"missing": None}]},
        {"value": None, "weights": [None, 0.1234567890123]},
        {"value": "<NA>", "weights": ["NaT", "nan"]},
    ]
