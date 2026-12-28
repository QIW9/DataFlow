import json
import os
from uuid import uuid4

import pytest

from dataflow.utils.storage import MyScaleDBStorage

pytestmark = pytest.mark.cpu


@pytest.fixture
def databases():
    port = os.environ.get("DF_CLICKHOUSE_PORT")
    if not port:
        pytest.skip("Set DF_CLICKHOUSE_PORT to a disposable local ClickHouse server")
    from clickhouse_driver import Client

    params = {"host": "127.0.0.1", "port": int(port)}
    client = Client(**params)
    configs = []
    try:
        for name in ("apple", "pear"):
            db = "test_" + uuid4().hex
            client.execute(f"CREATE DATABASE {db}")
            configs.append(dict(params, database=db, table="items"))
            client.execute(
                f"CREATE TABLE {db}.items (pipeline_id String, task_id String, "
                "raw_data_id UInt64, min_hashes Array(UInt64), file_id String, "
                "filename String, parent_pipeline_id String, data String) ENGINE=Memory"
            )
            client.execute(
                f"INSERT INTO {db}.items (pipeline_id, task_id, data) VALUES",
                [("p", "in", json.dumps({"text": name.upper()}))],
            )
        yield client, configs
    finally:
        for config in configs:
            client.execute(f"DROP DATABASE {config['database']} SYNC")
        client.disconnect()


@pytest.mark.parametrize("reverse", [False, True])
def test_databases_do_not_share_session_state(databases, reverse):
    from dataflow.operators.general_text import LowercaseRefiner
    from dataflow.utils.storage import get_myscale_pool

    client, configs = databases
    if reverse:
        configs.reverse()
    first, second = configs
    expected = ["PEAR", "APPLE"] if reverse else ["APPLE", "PEAR"]
    a, b = [MyScaleDBStorage(c, "p", "in", "out", page_num=1) for c in configs]
    assert a.read("dict") == [{"text": expected[0]}]
    assert b.read("dict") == [{"text": expected[1]}]
    LowercaseRefiner().run(b, input_key="text")
    for config, values in zip(configs, [[], [expected[1].lower()]]):
        rows = client.execute(
            f"SELECT data FROM {config['database']}.items WHERE task_id='out'"
        )
        assert [json.loads(r[0])["text"] for r in rows] == values
    assert get_myscale_pool(first) is get_myscale_pool(dict(first, table="other"))
    assert get_myscale_pool(first) is not get_myscale_pool(second)
