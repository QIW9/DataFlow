import pytest

from dataflow.operators.general_text import HashDeduplicateFilter, LowercaseRefiner
from dataflow.pipeline import PipelineABC
from dataflow.utils.storage import FileStorage

pytestmark = pytest.mark.cpu


class Deduplicate(PipelineABC):
    def __init__(self, source, dest, keys):
        super().__init__()
        self.st = FileStorage(str(source), str(dest), "p")
        self.lower = LowercaseRefiner()
        self.keep = HashDeduplicateFilter()
        self.keys = keys

    def forward(self):
        self.lower.run(self.st.step(), input_key="text")
        self.keep.run(self.st.step(), input_keys=self.keys)


def test_list_keys_checked_before_any_writes(tmp_path):
    source = tmp_path / "data.jsonl"
    source.write_text('{"text":"HELLO","language":"en"}\n')
    with pytest.raises(KeyError, match="absent"):
        Deduplicate(source, tmp_path, ["text", "absent"]).compile()
    assert not (tmp_path / "p_step1.jsonl").exists()
    valid = Deduplicate(source, tmp_path, ["text", "language"])
    valid.compile()
    valid.forward()
    assert (tmp_path / "p_step2.jsonl").is_file()
