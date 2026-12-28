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


def test_default_page_is_one(database):
    _, config = database

    def read(**options):
        store = MyScaleDBStorage(config, "p", "in", "out", **options)
        return [row["id"] for row in store.read("dict")]

    assert sorted(read()) == [1, 2, 3, 4, 5]
    assert read(page_size=2) == read(page_size=2, page_num=1)
    pages = [read(page_size=2, page_num=i) for i in (1, 2, 3, 4)]
    assert list(map(len, pages)) == [2, 2, 1, 0]
    assert sorted(sum(pages, [])) == [1, 2, 3, 4, 5]


@pytest.mark.parametrize("param", ["page_size", "page_num"])
@pytest.mark.parametrize("value", [0, -1, 1.2, True])
def test_invalid_pagination_rejected_before_connecting(param, value):
    with pytest.raises(ValueError, match=param):
        MyScaleDBStorage({}, "p", "in", "out", **{param: value})
