import json

import pytest

from dataflow.operators.conversations import ValidationFlagFilter
from dataflow.operators.text_sft import QAStructureSampleEvaluator
from dataflow.utils.storage import FileStorage
from dataflow.wrapper import BatchWrapper

pytestmark = pytest.mark.cpu


@pytest.mark.parametrize("cache", [False, True])
@pytest.mark.parametrize("evaluate", [False, True])
def test_wrapped_outputs_equal_direct_outputs(tmp_path, cache, evaluate):
    source = tmp_path / "input.jsonl"
    records = [
        {"id": i, "prompt": "Q", "answer": "A" if i % 2 else ""}
        if evaluate else {"id": i, "source_valid": bool(i % 2)}
        for i in range(1, 6)
    ]
    source.write_text("".join(json.dumps(row) + "\n" for row in records))
    store = FileStorage(str(source), str(tmp_path), "p")
    op = QAStructureSampleEvaluator() if evaluate else ValidationFlagFilter()
    BatchWrapper(op, batch_size=2, batch_cache=cache).run(store.step())
    result = store.step().read("dict")
    if evaluate:
        assert [r["source_valid"] for r in result] == [True, False, True, False, True]
    else:
        assert [r["id"] for r in result] == [1, 3, 5]
