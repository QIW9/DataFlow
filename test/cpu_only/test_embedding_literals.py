import json
import os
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


def test_lembed_matches_native_sqlite_text(tmp_path, database, monkeypatch):
    pytest.importorskip("sqlite_vec")
    from dataflow.operators.text2sql import SQLExecutionFilter
    from dataflow.serving import APILLMServing_request

    url = os.getenv("DF_QWEN_URL")
    if not url:
        pytest.skip("Set DF_QWEN_URL to a local server with /v1/embeddings")
    assert url.startswith(("http://127.0.0.1:", "http://localhost:"))
    monkeypatch.setenv("DF_API_KEY", "local-test-only")
    service = APILLMServing_request(
        api_url=url + "/v1/embeddings", model_name="all-MiniLM-L6-v2",
        max_workers=1, max_retries=1, record_results=True,
    )
    conn = sqlite3.connect(database)
    try:
        examples = ["red car", "children's car", "O'Brien visits", "rock 'n' roll"]
        queries = []
        conn.execute("CREATE TABLE expected(id INTEGER PRIMARY KEY, embedding TEXT)")
        for i, text in enumerate(examples):
            literal = "'" + text.replace("'", "''") + "'"
            native = conn.execute(f"SELECT {literal}").fetchone()[0]
            vector, = service.generate_embedding_from_input([native])
            assert len(vector) == 384
            conn.execute("INSERT INTO expected VALUES (?, ?)", (i, json.dumps(vector)))
            query = f"SELECT vec_distance_L2(lembed('mini', {literal}), embedding) AS d FROM expected WHERE id={i}"
            queries.append({"db_id": "demo", "SQL": query})
        conn.commit()
        db = DatabaseManager("sqlite-vec", {"root_path": str(tmp_path), "enable_lembed": False}, service)
        SQLExecutionFilter(db).run(storage(tmp_path, queries).step())
        actual = result(tmp_path)
        assert len(actual) == len(examples)
        rows = db.batch_execute_queries([("demo", row["SQL"]) for row in actual])
        assert [r.data[0]["d"] for r in rows] == [0.0] * len(examples)
        assert set(db._embedding_cache) == set(examples)
        comment = "SELECT 1 -- lembed('mini', 'ignored')"
        assert db._preprocess_sql_for_execution(comment) == comment
    finally:
        conn.close()
        service.cleanup()
