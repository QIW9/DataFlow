import csv

import pytest

from dataflow.operators.general_text import LowercaseRefiner
from dataflow.pipeline import BatchedPipelineABC
from dataflow.utils.storage import (
    BatchedFileStorage,
    StreamBatchedFileStorage,
)

pytestmark = pytest.mark.cpu


class Lower(BatchedPipelineABC):
    def __init__(self, storage):
        super().__init__()
        self.storage = storage
        self.lower = LowercaseRefiner()

    def forward(self):
        self.lower.run(self.storage.step(), input_key="text")


def test_streaming_csv_keeps_field_names_and_missing_cells(tmp_path):
    src = tmp_path / "in.jsonl"
    src.write_text(
        '{"id":1,"text":"ONE","amount":100}\n'
        '{"amount":200,"text":"TWO","id":2}\n'
        '{"text":"THREE","amount":300}\n'
    )
    job = Lower(StreamBatchedFileStorage(str(src), str(tmp_path), "p", "csv"))
    job.compile()
    job.forward(batch_size=1)
    with (tmp_path / "p_step1.csv").open(newline="") as handle:
        assert list(csv.DictReader(handle)) == [
            {"id": "1", "text": "one", "amount": "100"},
            {"id": "2", "text": "two", "amount": "200"},
            {"id": "", "text": "three", "amount": "300"},
        ]


def test_extra_column_does_not_append_an_invalid_row(tmp_path):
    store = BatchedFileStorage("in.jsonl", str(tmp_path), "p", "csv").step()
    store.write([{"id": 1}])
    path = tmp_path / "p_step1.csv"
    original = path.read_bytes()
    store.batch_step = 1
    with pytest.raises(ValueError, match="header"):
        store.write([{"id": 2, "extra": "new"}])
    assert path.read_bytes() == original
