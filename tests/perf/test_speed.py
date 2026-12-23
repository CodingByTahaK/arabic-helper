"""Speed checks with the real model through POST /api/tashkil (T030; SC-001, SC-002).

Skipped if the model has not been downloaded yet (run `uv run arabic-helper` once).
"""

import time

import pytest
from fastapi.testclient import TestClient

from arabic_helper.download import FILES, sha256_of
from arabic_helper.settings import model_dir

_model_file = model_dir() / "model.onnx"
pytestmark = pytest.mark.skipif(
    not _model_file.is_file() or sha256_of(_model_file) != FILES["model.onnx"][1],
    reason="model not downloaded yet: run `uv run arabic-helper` once, then rerun the tests",
)

# About 20 words of Modern Standard Arabic.
SENTENCE = (
    "ذهب الطالب إلى المكتبة صباح أمس ليستعير كتابا جديدا عن تاريخ الأندلس "
    "ثم عاد إلى البيت وقرأ فصلين منه مساء"
)


@pytest.fixture(scope="module")
def client():
    from arabic_helper.app import app

    client = TestClient(app)
    client.post("/api/tashkil", json={"text": "كتب"})  # load the model before timing
    return client


def timed(client, text: str) -> float:
    start = time.perf_counter()
    response = client.post("/api/tashkil", json={"text": text})
    elapsed = time.perf_counter() - start
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    return elapsed


def test_one_sentence_takes_under_2_seconds(client):
    assert len(SENTENCE.split()) == 20
    assert timed(client, SENTENCE) < 2.0


def test_2000_characters_take_under_15_seconds(client, arabic_text_of_length):
    assert timed(client, arabic_text_of_length(2000)) < 15.0
