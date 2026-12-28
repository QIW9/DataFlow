import json

import pytest

from dataflow.operators.general_text import WordNumberFilter
from dataflow.pipeline import BatchedPipelineABC
from dataflow.utils.storage import (
    BatchedFileStorage,
    FileStorage,
    LazyFileStorage,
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


@pytest.mark.parametrize("resume", [True, False])
def test_switch_to_lazy_storage_cannot_replace_checkpoint_file(tmp_path, resume):
    src = tmp_path / "input.jsonl"
    src.write_text('{"id":1,"text":"a"}\n{"id":2,"text":"elephant hello world"}\n')
    initial = Words(FileStorage(str(src), str(tmp_path), "p"), 2)
    initial.compile()
    initial.forward()
    original = (tmp_path / "p_step1.jsonl").read_bytes()
    lazy = LazyFileStorage(str(src), str(tmp_path), "p", save_on_exit=False)
    job = Words(lazy, 1)
    job.compile()
    with pytest.raises(ValueError, match="checkpoint"):
        job.forward(resume_from_last=resume)
    lazy.flush_all()
    assert (tmp_path / "p_step1.jsonl").read_bytes() == original


def test_recompute_cannot_overwrite_a_hard_link_to_a_committed_file(tmp_path):
    import os

    src = tmp_path / "input.jsonl"
    src.write_text('{"id":1,"text":"a"}\n{"id":2,"text":"elephant hello world"}\n')
    initial = Words(FileStorage(str(src), str(tmp_path), "p"), 2)
    initial.compile()
    initial.forward()
    output = tmp_path / "p_step1.jsonl"
    original = output.read_bytes()
    try:
        os.link(output, tmp_path / "other_step1.jsonl")
    except OSError:
        pytest.skip("This filesystem does not allow hard links")
    rerun = Words(FileStorage(str(src), str(tmp_path), "other"), 1)
    rerun.compile()
    with pytest.raises(ValueError, match="checkpoint"):
        rerun.forward(resume_from_last=False)
    assert output.read_bytes() == original
