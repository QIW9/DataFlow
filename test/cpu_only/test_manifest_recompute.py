import json

import pytest

from dataflow.operators.general_text import WordNumberFilter
from dataflow.pipeline import BatchedPipelineABC
from dataflow.utils.storage import (
    BatchedFileStorage,
    FileStorage,
    StreamBatchedFileStorage,
)

pytestmark = pytest.mark.cpu


class Words(BatchedPipelineABC):
    def __init__(self, storage, minimum):
        super().__init__()
        self.storage = storage
        self.lower = WordNumberFilter(min_words=minimum, max_words=100)

    def forward(self):
        self.lower.run(self.storage.step(), input_key="text")


@pytest.mark.parametrize("cls", [FileStorage, BatchedFileStorage, StreamBatchedFileStorage])
def test_legacy_rerun_cannot_invalidate_committed_output(tmp_path, cls):
    src = tmp_path / "input.jsonl"
    src.write_text('{"id":1,"text":"a"}\n{"id":2,"text":"elephant hello world"}\n')

    def run(minimum, resume, prefix="p"):
        task = Words(cls(str(src), str(tmp_path), prefix), minimum)
        task.compile()
        task.forward(batch_size=None if cls is FileStorage else 1, resume_from_last=resume)

    run(2, True)
    path = tmp_path / "p_step1.jsonl"
    original = path.read_bytes()
    with pytest.raises(ValueError, match="checkpoint"):
        run(1, False)
    run(1, False, "fresh")
    assert len((tmp_path / "fresh_step1.jsonl").read_text().splitlines()) == 2
    run(2, True)
    assert path.read_bytes() == original
    assert json.loads(original)["id"] == 2
