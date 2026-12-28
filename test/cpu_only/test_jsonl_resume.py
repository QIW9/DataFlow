import json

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


@pytest.mark.parametrize("stream_first", [True, False])
@pytest.mark.parametrize("explicit", [True, False])
def test_resume_cross_reader_with_blank_lines(tmp_path, stream_first, explicit):
    source = tmp_path / "input.jsonl"
    source.write_text("".join(
        ("\n" if i % 3 == 1 else "") + json.dumps({"id": i, "text": "ABC"}) + "\n"
        for i in range(12)
    ))
    classes = [StreamBatchedFileStorage, BatchedFileStorage]
    if not stream_first:
        classes.reverse()
    options = {"checkpoint_dir": tmp_path / "state", "checkpoint_config": {}} if explicit else {}

    class Interrupted(LowercaseRefiner):
        pause = True

        def run(self, storage, input_key):
            if self.pause and storage.batch_step == 2:
                raise RuntimeError("stop after two commits")
            return super().run(storage, input_key=input_key)

    for attempt, cls in enumerate(classes):
        pipeline = Lower(cls(str(source), str(tmp_path), "p"))
        pipeline.lower = Interrupted()
        pipeline.lower.pause = not attempt
        pipeline.compile()
        if not attempt:
            with pytest.raises(RuntimeError, match="two commits"):
                pipeline.forward(batch_size=3, **options)
        else:
            pipeline.forward(batch_size=3, **options)
    rows = (tmp_path / "p_step1.jsonl").read_text().splitlines()
    assert [json.loads(line) for line in rows] == [{"id": i, "text": "abc"} for i in range(12)]
