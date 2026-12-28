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


def test_quoted_sqlite_schema_prompts_and_replay(tmp_path, database):
    from dataflow.operators.text2sql import Text2SQLPromptGenerator

    with sqlite3.connect(database) as conn:
        conn.executescript("""
            CREATE TABLE "sales details"("product code" TEXT, price REAL);
            INSERT INTO "sales details" VALUES ('p100', 12.5);
            CREATE TABLE "order"(item TEXT);
            INSERT INTO "order" VALUES ('pine');
            CREATE TABLE "a""b"("select" TEXT, "c""d" TEXT REFERENCES "order"(item));
            INSERT INTO "a""b" VALUES ('O''Brien', 'pine');
        """)
    conn.close()
    db = DatabaseManager("sqlite", {"root_path": str(tmp_path)})
    store = storage(tmp_path, [{"db_id": "demo", "question": "Which products are available?"}])
    Text2SQLPromptGenerator(db).run(store.step())
    prompt = result(tmp_path)[0]["prompt"]
    for field in ["product code", "price:", "item:", 'c"d']:
        assert field in prompt
    ddl, inserts = db.get_create_statements_and_insert_statements("demo")
    replay = sqlite3.connect(":memory:")
    try:
        for statement in ddl + inserts:
            replay.execute(statement)
        assert replay.execute('SELECT * FROM "sales details"').fetchall() == [("p100", 12.5)]
        assert replay.execute('SELECT * FROM "order"').fetchall() == [("pine",)]
        assert replay.execute('SELECT * FROM "a""b"').fetchall() == [("O'Brien", "pine")]
    finally:
        replay.close()
