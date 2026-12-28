import json

import pandas as pd
import pytest

from dataflow.operators.reasoning import ReasoningAnswerFormatterFilter
from dataflow.utils.storage import FileStorage

pytestmark = pytest.mark.cpu


def run_operator(tmp_path, operator, rows, index, **kwargs):
    src = tmp_path / "source.parquet"
    pd.DataFrame(rows, index=index).to_parquet(src)
    store = FileStorage(str(src), str(tmp_path), "out")
    operator.run(store.step(), **kwargs)
    data = (tmp_path / "out_step1.jsonl").read_text(encoding="utf-8")
    return [json.loads(line) for line in data.splitlines() if line.strip()]


@pytest.mark.parametrize("index", [None, [21, 34, 8, 3, 3, 9, 5, 17, 18, 19]])
def test_keep_only_well_formed_boxed_answers(tmp_path, index):
    answers = [
        r"\boxed{2}", "2", "", r"\boxed{", None, "No answer", r"\boxed{  }",
        r"Thus $\boxed{\frac{a}{b}}$.", r"\boxed{\{1,2\}}", r"\boxed{\frac{1}{2}",
    ]
    rows = [{"id": i, "generated_cot": value} for i, value in enumerate(answers)]
    kept = run_operator(tmp_path, ReasoningAnswerFormatterFilter(), rows, index)
    assert [row["id"] for row in kept] == [0, 7, 8]
