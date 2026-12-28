import pytest

from dataflow.utils.storage import FileStorage, LazyFileStorage

pytestmark = pytest.mark.cpu


@pytest.mark.parametrize("cls", [FileStorage, LazyFileStorage])
@pytest.mark.parametrize("fmt", ["json", "jsonl", "csv", "parquet"])
def test_empty_list_publishes_readable_zero_rows(tmp_path, cls, fmt):
    src = tmp_path / "in.jsonl"
    original = b'{"id":1}\n'
    src.write_bytes(original)
    opts = {"save_on_exit": False} if cls is LazyFileStorage else {}
    storage = cls(str(src), str(tmp_path), "p", fmt, **opts)
    storage.step().write([])
    if opts:
        storage.flush_all()
    fresh = cls(str(src), str(tmp_path), "p", fmt, **opts)
    fresh.step()
    assert fresh.step().read("dict") == []
    assert src.read_bytes() == original
