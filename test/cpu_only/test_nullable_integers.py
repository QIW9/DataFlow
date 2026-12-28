import json

import pytest

from dataflow.operators.general_text import LowercaseRefiner
from dataflow.pipeline import BatchedPipelineABC
from dataflow.utils.jsonl_reader import JSONLReadPolicy
from dataflow.utils.storage import BatchedFileStorage, FileStorage, LazyFileStorage, StreamBatchedFileStorage

pytestmark = pytest.mark.cpu


class Lower(BatchedPipelineABC):
    def __init__(self, storage):
        super().__init__()
        self.storage = storage
        self.lower = LowercaseRefiner()

    def forward(self):
        self.lower.run(self.storage.step(), input_key="text")


@pytest.mark.parametrize("cls", [FileStorage, LazyFileStorage, BatchedFileStorage, StreamBatchedFileStorage])
@pytest.mark.parametrize("policy", [False, True])
def test_numeric_ids_survive_a_text_only_pipeline(tmp_path, cls, policy):
    ids = [2**53 + 1, 2**53, None, -(2**53 + 3)]
    source = tmp_path / "in.jsonl"
    source.write_text("".join(json.dumps({"id": i, "text": "X"}) + "\n" for i in ids))
    opts = {"save_on_exit": False} if cls is LazyFileStorage else {}
    if policy:
        opts["jsonl_read_policy"] = JSONLReadPolicy(tmp_path / "errors.jsonl")
    store = cls(str(source), str(tmp_path), "p", **opts)
    task = Lower(store)
    task.compile()
    task.forward(batch_size=4 if issubclass(cls, BatchedFileStorage) else None)
    if cls is LazyFileStorage:
        store.flush_all()
    result = [json.loads(s) for s in (tmp_path / "p_step1.jsonl").read_text().splitlines()]
    assert result == [{"id": i, "text": "x"} for i in ids]
    assert all(v["id"] is None or type(v["id"]) is int for v in result)


@pytest.mark.parametrize("cls", [FileStorage, LazyFileStorage])
def test_json_array_with_sparse_integer_ids(tmp_path, cls):
    path = tmp_path / "array.json"
    rows = [{"id": 2**53 + 1}, {"id": 2**53}, {"id": None}, {"id": 10}]
    path.write_text(json.dumps(rows))
    kwargs = {"save_on_exit": False} if cls is LazyFileStorage else {}
    store = cls(str(path), str(tmp_path), "array", "json", **kwargs).step()
    frame = store.read("dataframe")
    assert frame["id"].tolist() == [row["id"] for row in rows]
    store.write(frame)
    if cls is LazyFileStorage:
        store.flush_all()
    assert json.loads((tmp_path / "array_step1.json").read_text()) == rows
