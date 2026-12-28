import json
import sqlite3
import threading
import time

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


@pytest.mark.parametrize("explain", [False, True])
def test_locked_database_cannot_publish_late_rows(tmp_path, database, explain):
    db = DatabaseManager("sqlite", {"root_path": str(tmp_path)})
    db.query_timeout = 0.25
    batch = db.batch_explain_queries if explain else db.batch_execute_queries
    query = [("demo", "SELECT name FROM cars")]
    assert batch(query)[0].success
    conn = sqlite3.connect(database, check_same_thread=False)
    conn.execute("BEGIN EXCLUSIVE")
    conn.execute("UPDATE cars SET name='blocked' WHERE id=1")
    release = threading.Timer(1.25, conn.rollback)
    release.start()
    try:
        start = time.monotonic()
        rows = batch(query)
        elapsed = time.monotonic() - start
        assert elapsed < 0.95
        assert len(rows) == 1 and not rows[0].success
        assert rows[0].error
    finally:
        release.join()
        conn.close()
    assert not rows[0].success
    assert batch(query)[0].success


def test_filter_drops_timed_out_query(tmp_path, database):
    from dataflow.operators.text2sql import SQLExecutionFilter

    db = DatabaseManager("sqlite", {"root_path": str(tmp_path)})
    db.query_timeout = 0.25
    store = storage(tmp_path, [{"db_id": "demo", "SQL": "SELECT * FROM cars"}])
    conn = sqlite3.connect(database, check_same_thread=False)
    conn.execute("BEGIN EXCLUSIVE")
    release = threading.Timer(1.25, conn.rollback)
    release.start()
    try:
        SQLExecutionFilter(db).run(store.step())
    finally:
        release.join()
        conn.close()
    assert result(tmp_path) == []


def test_slow_query_cannot_change_fast_result(tmp_path, database):
    db = DatabaseManager("sqlite", {"root_path": str(tmp_path)})
    db.query_timeout = 0.1
    slow = (
        "WITH RECURSIVE n(v) AS (VALUES(1) UNION ALL SELECT v + 1 FROM n WHERE v < 2000000) "
        "SELECT sum(v) FROM n"
    )
    slow_result, fast = db.batch_execute_queries([("demo", slow), ("demo", "SELECT 1 AS v")])
    assert not slow_result.success
    assert fast.success and fast.data == [{"v": 1}]
