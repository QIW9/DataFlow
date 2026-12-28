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


@pytest.mark.parametrize("name", ["SQLExecutionFilter", "SQLExecutabilityFilter"])
@pytest.mark.parametrize("bad", [None, 12, "", "not a query"])
def test_bad_sql_cell_does_not_abort_valid_rows(tmp_path, database, name, bad):
    from dataflow.operators import text2sql

    db = DatabaseManager("sqlite", {"root_path": str(tmp_path)})
    rows = [
        {"id": i, "db_id": "demo", "SQL": sql}
        for i, sql in enumerate(["SELECT name FROM cars", bad, "SELECT id FROM cars"])
    ]
    store = storage(tmp_path, rows)
    getattr(text2sql, name)(db).run(store.step())
    assert result(tmp_path) == [rows[0], rows[2]]
