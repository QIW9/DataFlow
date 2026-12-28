import json

import pytest

from dataflow.operators.conversations import ValidationFlagFilter
from dataflow.operators.text_sft import QAMessagesGenerator, QAStructureSampleEvaluator
from dataflow.pipeline import BatchedPipelineABC
from dataflow.utils.storage import StreamBatchedFileStorage

pytestmark = pytest.mark.cpu


class Prepare(BatchedPipelineABC):
    def __init__(self, storage):
        super().__init__()
        self.storage = storage
        self.check = QAStructureSampleEvaluator()
        self.keep = ValidationFlagFilter()
        self.convert = QAMessagesGenerator()

    def forward(self):
        self.check.run(self.storage.step())
        self.keep.run(self.storage.step())
        self.convert.run(self.storage.step())


@pytest.mark.parametrize("missing", [0, 1, 2])
@pytest.mark.parametrize("size", [1, 3])
def test_missing_value_is_local_to_one_record(tmp_path, missing, size):
    src = tmp_path / "source.jsonl"
    records = [{"id": i, "prompt": "Q", "answer": "A"} for i in range(3)]
    del records[missing]["answer"]
    src.write_text("".join(json.dumps(r) + "\n" for r in records))
    job = Prepare(StreamBatchedFileStorage(str(src), str(tmp_path), "p"))
    job.compile()
    job.forward(batch_size=size)
    out = (tmp_path / "p_step3.jsonl").read_text().splitlines()
    assert [json.loads(s)["id"] for s in out] == [i for i in range(3) if i != missing]


def test_sparse_numeric_json_keys_stay_strings(tmp_path):
    source = tmp_path / "numbers.jsonl"
    source.write_text('{"1":"first"}\n{"2":"second"}\n')
    storage = StreamBatchedFileStorage(str(source), str(tmp_path), "n").step()
    storage.batch_size = 1
    first, second = storage.iter_chunks()
    assert first.columns.tolist() == second.columns.tolist() == ["1", "2"]
    assert first.at[0, "1"] == "first"
    assert second.at[0, "2"] == "second"
