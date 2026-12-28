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


def test_closed_pool_raises_declared_error(database):
    from dataflow.utils.storage import get_myscale_pool

    _, config = database
    store = MyScaleDBStorage(config, "p", "in", "out", page_num=1)
    assert len(store.read("dict")) == 5
    store.write([{"id": 6}])
    pool = get_myscale_pool(config)
    pool.close()
    assert pool.get_status()["closed"]
    with pytest.raises(pool.ClickHousePoolError, match="Pool is closed"):
        with pool.get_connection():
            pytest.fail("A closed pool must not issue a connection")
