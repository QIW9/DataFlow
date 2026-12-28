import json
import os
from uuid import uuid4

import pytest

from dataflow.utils.storage import MyScaleDBStorage

pytestmark = pytest.mark.cpu


@pytest.fixture
def database(monkeypatch):
    port = os.environ.get("DF_CLICKHOUSE_PORT")
    if not port:
        pytest.skip("Set DF_CLICKHOUSE_PORT to a disposable local ClickHouse server")
    from clickhouse_driver import Client

    # Avoid reusing another test's process-wide pool on older revisions.
    from dataflow.utils import storage
    if hasattr(storage, "myscale_pool"):
        monkeypatch.setattr(storage, "myscale_pool", None)

    params = {"host": "127.0.0.1", "port": int(port)}
    client = Client(**params)
    db = "test_" + uuid4().hex
    client.execute(f"CREATE DATABASE {db}")
    config = dict(params, database=db, table="items")
    try:
        client.execute(
            f"CREATE TABLE {db}.items (pipeline_id String, task_id String, "
            "raw_data_id UInt64, min_hashes Array(UInt64), file_id String, "
            "filename String, parent_pipeline_id String, data String) ENGINE=Memory"
        )
        client.execute(
            f"INSERT INTO {db}.items (pipeline_id, task_id, data) VALUES",
            [("p", "in", json.dumps({"id": i})) for i in range(1, 6)],
        )
        yield client, config
    finally:
        client.execute(f"DROP DATABASE {db} SYNC")
        client.disconnect()


@pytest.mark.parametrize("kind", ["sparse", "nested", "dataframe"])
def test_all_persisted_records_are_valid_json(database, kind):
    import pandas as pd

    client, config = database
    store = MyScaleDBStorage(config, "p", "in", "out", page_num=1)
    rows = [{"id": 1, "score": 3}, {"id": 2}]
    if kind == "nested":
        rows = [{"data": {"id": 1, "scores": [float("nan"), float("inf")]}}, {"data": {"id": 2}}]
    if kind == "dataframe":
        rows = pd.DataFrame(rows)
    store.write(rows)
    persisted = client.execute(
        f"SELECT data, isValidJSON(data) FROM {config['database']}.items WHERE task_id='out'"
    )
    assert len(persisted) == 2 and all(valid for _, valid in persisted)
    values = {row["id"]: row for row in (json.loads(data) for data, _ in persisted)}
    if kind == "nested":
        assert values[1]["scores"] == [None, None]
    else:
        assert values[1]["score"] == 3 and values[2]["score"] is None
    if kind == "dataframe":
        assert list(rows.columns) == ["id", "score"]
