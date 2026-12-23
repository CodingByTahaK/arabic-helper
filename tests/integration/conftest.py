"""Shared fixtures for the API tests.

model.predict is replaced by a fake that adds a fatha to every Arabic letter, so these tests
need neither the model file nor a network. app.py must call the model as `model.predict(...)`
(module attribute), so that the patch takes effect.
"""

import pytest
from fastapi.testclient import TestClient

FATHA = "\u064e"


def is_arabic_letter(char: str) -> bool:
    return "\u0621" <= char <= "\u064a" and char != "\u0640"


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
