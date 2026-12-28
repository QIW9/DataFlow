import json

import pytest

from dataflow.operators.text_sft import QAStructureSampleEvaluator
from dataflow.utils.jsonl_reader import JSONLReadPolicy
from dataflow.utils.storage import BatchedFileStorage

pytestmark = pytest.mark.cpu


def test_ray_reports_logical_and_physical_rows_across_batches(tmp_path):
    ray = pytest.importorskip("ray")
    pytest.importorskip("rayorch")
    from dataflow.rayorch import RayAcceleratedOperator

    source = tmp_path / "qa.jsonl"
    source.write_text("".join(
        ("invalid\n" if i == 3 else "") +
        json.dumps({"id": i, "prompt": "Q", "answer": "A" if i % 2 else ""}) + "\n"
        for i in range(1, 9)
    ))
    storage = BatchedFileStorage(
        str(source), str(tmp_path), "p", jsonl_read_policy=JSONLReadPolicy(tmp_path / "errors.jsonl"),
    ).step()
    storage.batch_size = 4
    owned = not ray.is_initialized()
    if owned:
        ray.init(num_cpus=2, include_dashboard=False, object_store_memory=160 * 1024**2)
    op = RayAcceleratedOperator(QAStructureSampleEvaluator, replicas=2, batch_size=2)
    try:
        for batch in range(2):
            storage.batch_step = batch
            op.run(storage)
    finally:
        op.shutdown()
        if owned:
            ray.shutdown()
    rows = [json.loads(line) for line in (tmp_path / "p_step1.jsonl").read_text().splitlines()]
    assert [r["id"] for r in rows] == list(range(1, 9))
    errors = [r["source_error"] for r in rows if not r["source_valid"]]
    assert [e["row"] for e in errors] == [2, 4, 6, 8]
    assert [e["source_location"]["line"] for e in errors] == [2, 5, 7, 9]
