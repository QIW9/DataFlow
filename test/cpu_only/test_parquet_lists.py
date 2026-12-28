import json

import pandas as pd
import pytest

from dataflow.operators.conversations import (
    ConversationStructureSampleEvaluator, ShareGPTStructureSampleEvaluator, ValidationFlagFilter,
)
from dataflow.operators.text_sft import AlpacaStructureSampleEvaluator
from dataflow.utils.storage import FileStorage, LazyFileStorage

pytestmark = pytest.mark.cpu


@pytest.mark.parametrize("cls", [FileStorage, LazyFileStorage])
@pytest.mark.parametrize("kind", ["messages", "conversations", "history"])
def test_list_cells_reach_the_actual_validator(tmp_path, kind, cls):
    pytest.importorskip("pyarrow")
    cases = {
        "messages": (ConversationStructureSampleEvaluator, "conversation_valid", [
            {"role": "user", "content": "Q"}, {"role": "assistant", "content": "A"},
        ]),
        "conversations": (ShareGPTStructureSampleEvaluator, "source_valid", [
            {"from": "human", "value": "Q"}, {"from": "gpt", "value": "A"},
        ]),
        "history": (AlpacaStructureSampleEvaluator, "source_valid", [["Q", "A"]]),
    }
    evaluator, flag, cell = cases[kind]
    bad = [["missing"]] if kind == "history" else cell[:1]
    rows = [{"id": i, "instruction": "X", "output": "Y", kind: value}
            for i, value in enumerate([cell, bad, cell], 1)]
    src = tmp_path / "sample.parquet"
    pd.DataFrame(rows).to_parquet(src)
    options = {"save_on_exit": False} if cls is LazyFileStorage else {}
    storage = cls(str(src), str(tmp_path), "out", **options)
    params = {"input_history_key": "history"} if kind == "history" else {}
    evaluator().run(storage.step(), **params)
    ValidationFlagFilter().run(storage.step(), input_key=flag)
    if options:
        storage.flush_all()
    kept = (tmp_path / "out_step2.jsonl").read_text().splitlines()
    assert [json.loads(line)["id"] for line in kept] == [1, 3]
