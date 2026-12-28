import json

import pandas as pd
import pytest

from dataflow.operators.reasoning import ReasoningAnswerGroundTruthFilter
from dataflow.utils.storage import FileStorage

pytestmark = pytest.mark.cpu


def run_operator(tmp_path, operator, rows, index, **kwargs):
    src = tmp_path / "source.parquet"
    pd.DataFrame(rows, index=index).to_parquet(src)
    store = FileStorage(str(src), str(tmp_path), "out")
    operator.run(store.step(), **kwargs)
    data = (tmp_path / "out_step1.jsonl").read_text(encoding="utf-8")
    return [json.loads(line) for line in data.splitlines() if line.strip()]


@pytest.mark.parametrize("index", [None, [21, 34], [1, 0], [3, 3]])
def test_compare_answers_on_the_same_row(tmp_path, index):
    rows = [{"id": i, "generated_cot": r"\boxed{2}", "golden_answer": str(i)} for i in (1, 2)]
    operator = ReasoningAnswerGroundTruthFilter(compare_method="exact")
    assert run_operator(tmp_path, operator, rows, index) == [rows[1]]
