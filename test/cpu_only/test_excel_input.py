import pandas as pd
import pytest

from dataflow.operators.general_text import LowercaseRefiner
from dataflow.utils.storage import FileStorage

pytestmark = pytest.mark.cpu


@pytest.mark.parametrize("extension", ["xlsx", "csv", "jsonl"])
def test_excel_input_is_independent_of_cache_format(tmp_path, extension):
    pytest.importorskip("openpyxl")
    path = tmp_path / "input.xlsx"
    pd.DataFrame({"text": ["ABC", "DEF"]}).to_excel(path, index=False)
    storage = FileStorage(str(path), str(tmp_path), "p", extension)
    LowercaseRefiner().run(storage.step(), input_key="text")
    assert storage.step().read("dict") == [{"text": "abc"}, {"text": "def"}]
