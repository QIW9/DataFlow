import json

import pytest

from dataflow.operators.general_text import LowercaseRefiner, RemoveExtraSpacesRefiner
from dataflow.utils.storage import LazyFileStorage

pytestmark = pytest.mark.cpu


def test_each_lazy_step_keeps_its_own_snapshot(tmp_path):
    src = tmp_path / "in.jsonl"
    src.write_text('{"text":"HELLO   WORLD","labels":["a"]}\n')
    st = LazyFileStorage(str(src), str(tmp_path), "p", save_on_exit=False, flush_all_steps=True)
    LowercaseRefiner().run(st.step(), input_key="text")
    RemoveExtraSpacesRefiner().run(st.step(), input_key="text")
    st.flush_all()
    steps = [json.loads((tmp_path / f"p_step{i}.jsonl").read_text()) for i in (1, 2)]
    assert [r["text"] for r in steps] == ["hello   world", "hello world"]
    assert st.reset().step().read("dict")[0]["text"] == "HELLO   WORLD"


def test_mutating_a_nested_read_does_not_change_cache(tmp_path):
    src = tmp_path / "in.jsonl"
    src.write_text('{"labels":[{"value":"before"}]}\n')
    step = LazyFileStorage(str(src), str(tmp_path), save_on_exit=False).step()
    step.read("dict")[0]["labels"][0]["value"] = "after"
    assert step.read("dict")[0]["labels"][0]["value"] == "before"
