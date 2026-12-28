import sqlite3

import pytest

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


@pytest.mark.parametrize("kind", ["sqlite", "sqlite-vec"])
def test_duplicate_labels_retain_all_values_and_multiplicity(tmp_path, database, kind):
    if kind == "sqlite-vec":
        pytest.importorskip("sqlite_vec")
    db = DatabaseManager(kind, {"root_path": str(tmp_path), "enable_lembed": False})
    first = "SELECT id AS id, name AS id FROM cars"
    other = "SELECT id + 10 AS id, name AS id FROM cars"
    single = "SELECT name AS id FROM cars"
    collision = "SELECT id AS id, name AS id, NULL AS id__2 FROM cars"
    comparisons = db.batch_compare_queries([
        ("demo", first, other), ("demo", first, first), ("demo", first, single),
        ("demo", first + " WHERE 0", single + " WHERE 0"),
    ])
    assert [r["equal"] for r in comparisons] == [False, True, False, False]
    a, b = db.batch_execute_queries([("demo", first), ("demo", collision)])
    assert a.columns == ["id", "id"]
    assert [list(row.values()) for row in a.data] == [[1, "A"], [2, "B"]]
    assert [list(row.values()) for row in b.data] == [[1, "A", None], [2, "B", None]]
    assert b.data[0]["id__2"] is None
