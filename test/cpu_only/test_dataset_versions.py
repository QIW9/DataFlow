import json

import pytest

from dataflow.operators.reasoning import ReasoningAnswerNgramFilter
from dataflow.utils.storage import FileStorage, LazyFileStorage

pytestmark = pytest.mark.cpu


@pytest.mark.parametrize("cls", [FileStorage, LazyFileStorage])
@pytest.mark.parametrize("route", ["file", "hf", "ms"])
def test_local_corpus_through_dataset_loaders(tmp_path, monkeypatch, cls, route):
    monkeypatch.setenv("HF_HUB_OFFLINE", "1")
    monkeypatch.setenv("HF_DATASETS_OFFLINE", "1")
    monkeypatch.setenv("HF_DATASETS_TRUST_REMOTE_CODE", "0")
    monkeypatch.setenv("MODELSCOPE_CACHE", str(tmp_path / "ms"))
    source = tmp_path / "corpus"
    source.mkdir()
    rows = [
        {"id": 1, "question": "What fruit is red or yellow?", "answer": "An apple is red green or yellow"},
        {"id": 2, "question": "How many wheels are on a tricycle?", "answer": "A typical tricycle has three wheels"},
        {"id": 3, "question": "repeat", "answer": "hi " * 160},
    ]
    path = source / "train.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    entry = str(path) if route == "file" else f"{route}:{source}:train"
    kwargs = {"save_on_exit": False} if cls is LazyFileStorage else {}
    store = cls(entry, str(tmp_path), "out", **kwargs)
    ReasoningAnswerNgramFilter().run(store.step(), input_question_key="question", input_answer_key="answer")
    if cls is LazyFileStorage:
        store.flush_all()
    data = (tmp_path / "out_step1.jsonl").read_text()
    assert [json.loads(line)["id"] for line in data.splitlines()] == [1, 2]
