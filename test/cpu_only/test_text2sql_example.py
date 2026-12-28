import json
import sqlite3
import subprocess
import sys

import pytest

from dataflow.cli_funcs.cli_init import cli_init

pytestmark = pytest.mark.cpu


def test_initialized_text2sql_example_uses_local_sqlite(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    cli_init("base")
    directory = tmp_path / "databases"
    directory.mkdir()
    db = sqlite3.connect(directory / "cars.sqlite")
    db.executescript("CREATE TABLE cars(id INTEGER, name TEXT); INSERT INTO cars VALUES(1,'A');")
    db.close()
    rows = [
        {"id": i, "db_id": "cars", "SQL": f"SELECT {field} FROM cars", "question": f"List {field}"}
        for i, field in enumerate(["name", "id"])
    ]
    data = tmp_path / "example_data/Text2SQLPipeline/pipeline_refine.jsonl"
    data.write_text("".join(json.dumps(row) + "\n" for row in rows))
    code = (
        "from text2sql_pipeline import Text2SQL_CPUPipeline\n"
        "Text2SQL_CPUPipeline(db_root_path='../databases').forward()"
    )
    subprocess.run([sys.executable, "-c", code], cwd=tmp_path / "cpu_pipelines", check=True)
    result = tmp_path / "cpu_pipelines/cache/dataflow_cache_step_step3.jsonl"
    output = [json.loads(s) for s in result.read_text().splitlines()]
    assert [(row["id"], row["sql_component_difficulty"]) for row in output] == [(0, "easy"), (1, "easy")]
    assert all("cars" in row["prompt"] for row in output)
