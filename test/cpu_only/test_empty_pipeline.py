import json

import pytest

from dataflow.operators.conversations import ValidationFlagFilter
from dataflow.operators.text_sft import QAMessagesGenerator, QAStructureSampleEvaluator
from dataflow.pipeline import BatchedPipelineABC
from dataflow.utils.storage import BatchedFileStorage, FileStorage, StreamBatchedFileStorage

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


@pytest.mark.parametrize("cls", [FileStorage, BatchedFileStorage, StreamBatchedFileStorage])
@pytest.mark.parametrize("resume", [False, True])
def test_empty_stage_is_published_even_on_rerun(tmp_path, cls, resume):
    source = tmp_path / "source.jsonl"
    source.write_text('{"prompt":"Q","answer":""}\n' * 4)
    final = tmp_path / "p_step3.jsonl"
    if not resume:
        final.write_text('{"id":"stale"}\n')
    job = Prepare(cls(str(source), str(tmp_path), "p"))
    job.compile()
    job.forward(batch_size=None if cls is FileStorage else 2, resume_from_last=resume)
    assert not final.read_bytes().strip()
    if resume:
        state = json.loads((tmp_path / ".dataflow_checkpoint/manifest.json").read_text())
        assert state["step"] == 3


def test_missing_field_in_source_still_fails(tmp_path):
    source = tmp_path / "source.jsonl"
    source.write_text('{"prompt":"Q"}\n')
    job = Prepare(FileStorage(str(source), str(tmp_path), "p"))
    with pytest.raises(KeyError, match="answer"):
        job.compile()
