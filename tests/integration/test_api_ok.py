"""POST /api/tashkil, ok path (T025). Guarantees: contracts/http-api.md.

model.predict is replaced by a fake that adds a fatha to every Arabic letter, so these tests
need neither the model file nor a network. app.py must call the model as `model.predict(...)`
(module attribute), so that the patch below takes effect.
"""

import unicodedata

import pytest
from fastapi.testclient import TestClient

FATHA = "\u064e"
DAMMA = "\u064f"
SHADDA = "\u0651"
SUKUN = "\u0652"


def is_arabic_letter(char: str) -> bool:
    return "\u0621" <= char <= "\u064a" and char != "\u0640"


def letters(text: str) -> str:
    return "".join(c for c in text if not unicodedata.combining(c))


@pytest.fixture
def model_inputs(monkeypatch):
    """Patch model.predict with the fake; returns the list of texts it was called with."""
    from arabic_helper import model

    calls = []

    def fake_predict(bare_text: str) -> str:
        calls.append(bare_text)
        return "".join(c + FATHA if is_arabic_letter(c) else c for c in bare_text)

    monkeypatch.setattr(model, "predict", fake_predict)
    return calls


@pytest.fixture
def client(model_inputs):
    from arabic_helper.app import app

    return TestClient(app)


def tashkil(client, text: str) -> dict:
    response = client.post("/api/tashkil", json={"text": text})
    assert response.status_code == 200
    return response.json()


def test_returns_ok_and_a_result(client):
    body = tashkil(client, "ذهب الولد إلى المدرسة")
    assert body["status"] == "ok"
    assert body["result"] == "".join(c + FATHA if c != " " else c for c in "ذهب الولد إلى المدرسة")


def test_same_base_letters_and_whitespace(client):
    text = "ذهب الولد\n\nإلى  المدرسة\tصباحا "
    result = tashkil(client, text)["result"]
    assert letters(result) == text


def test_users_vowels_are_kept_on_the_same_letter(client):
    result = tashkil(client, f"ذ{DAMMA}هب ل{SUKUN}")["result"]
    words = result.split(" ")
    assert words[0].startswith(f"ذ{DAMMA}") and f"ذ{DAMMA}{FATHA}" not in words[0]
    assert words[1] == f"ل{SUKUN}"


def test_shadda_only_letter_keeps_shadda_and_gains_a_vowel(client):
    result = tashkil(client, f"ب{SHADDA}")["result"]
    assert set(result[1:]) == {SHADDA, FATHA}
    assert result.count(SHADDA) == 1


def test_non_arabic_characters_are_unchanged(client):
    result = tashkil(client, "Hello 123 مرحبا!")["result"]
    assert result.startswith("Hello 123 ")
    assert result.endswith("!")
    assert letters(result) == "Hello 123 مرحبا!"


def test_the_model_receives_the_text_without_marks(client, model_inputs):
    tashkil(client, f"ذ{DAMMA}هب ب{SHADDA}")
    assert model_inputs == ["ذهب ب"]
