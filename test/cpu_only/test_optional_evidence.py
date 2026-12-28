import json
import sqlite3

import pytest

from dataflow.utils.storage import FileStorage
from dataflow.utils.text2sql.database_manager import DatabaseManager

pytestmark = pytest.mark.cpu


@pytest.fixture
def database(tmp_path):
    path = tmp_path / "demo.sqlite"
    conn = sqlite3.connect(path)
    conn.executescript("""
        CREATE TABLE cars(id INTEGER PRIMARY KEY, name TEXT);
        INSERT INTO cars VALUES (1, 'A'), (2, 'B');
    """)
    conn.close()
    return path


def storage(tmp_path, rows):
    src = tmp_path / "input.jsonl"
    src.write_text("".join(json.dumps(row) + "\n" for row in rows))
    return FileStorage(str(src), str(tmp_path), "out")


def result(tmp_path):
    data = (tmp_path / "out_step1.jsonl").read_text()
    return [json.loads(line) for line in data.splitlines() if line.strip()]


@pytest.mark.parametrize("include", [False, True])
def test_compilation_and_direct_execution_match(tmp_path, database, include):
    from dataflow.operators.text2sql import Text2SQLPromptGenerator
    from dataflow.pipeline import PipelineABC

    db = DatabaseManager("sqlite", {"root_path": str(tmp_path)})
    rows = [{"question": "List the cars", "db_id": "demo"}]
    if include:
        rows[0]["evidence"] = "Use car names"
    direct = storage(tmp_path, rows)
    Text2SQLPromptGenerator(db).run(direct.step())
    expected = result(tmp_path)
    (tmp_path / "out_step1.jsonl").unlink()

    class Ask(PipelineABC):
        def __init__(self, store):
            super().__init__()
            self.store = store
            self.ask = Text2SQLPromptGenerator(db)

        def forward(self):
            self.ask.run(self.store.step())

    task = Ask(storage(tmp_path, rows))
    task.compile()
    task.forward()
    assert result(tmp_path) == expected
    assert ("Use car names" in expected[0]["prompt"]) == include
    with pytest.raises(KeyError, match="question"):
        Ask(storage(tmp_path, [{"db_id": "demo"}])).compile()
