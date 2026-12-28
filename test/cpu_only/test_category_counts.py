import json

import pytest

from dataflow.operators.reasoning import ReasoningCategoryDatasetEvaluator
from dataflow.utils.storage import FileStorage

pytestmark = pytest.mark.cpu


@pytest.mark.parametrize("keys", [("primary_category", "secondary_category"), ("subject", "topic")])
def test_category_counts_are_scoped_to_each_primary(tmp_path, keys):
    primary, secondary = keys
    subject = "Algebra and Number Theory"
    topic = "Linear Algebra and Group Theory"
    rows = [{primary: subject, secondary: topic}] * 2
    rows.append({primary: "Arithmetic", secondary: topic})
    src = tmp_path / "categories.jsonl"
    src.write_text("".join(json.dumps(row) + "\n" for row in rows))
    store = FileStorage(str(src), str(tmp_path), "result")
    result = ReasoningCategoryDatasetEvaluator().run(store.step(), primary, secondary)
    assert result == {subject: {"primary_num": 2, topic: 2}, "Arithmetic": {"primary_num": 1}}
