"""POST /api/tashkil message responses: empty, no_arabic, too_long (T035; contracts/http-api.md).

Fields: data-model.md Message.status, Message.en, Message.ar, and Message.length and
Message.limit on too_long only. Uses the fake model from conftest.py, which must never be
called for these inputs.
"""

import pytest


def post(client, text: str) -> dict:
    response = client.post("/api/tashkil", json={"text": text})
    assert response.status_code == 200
    return response.json()


def assert_bilingual_message(body: dict) -> None:
    message = body["message"]
    assert isinstance(message["en"], str) and message["en"].strip()
    assert isinstance(message["ar"], str) and message["ar"].strip()
    assert "result" not in body


@pytest.mark.parametrize(
    ("text", "status"),
    [
        ("", "empty"),
        ("  \n\t ", "empty"),
        ("Hello, world 123", "no_arabic"),
        ("\u0640\u0640", "no_arabic"),
    ],
)
def test_empty_and_no_arabic(client, model_inputs, text, status):
    body = post(client, text)
    assert body["status"] == status
    assert_bilingual_message(body)
    assert "length" not in body and "limit" not in body
    assert model_inputs == []


def test_too_long_reports_length_and_limit(client, model_inputs, arabic_text_of_length):
    body = post(client, arabic_text_of_length(2350))
    assert body["status"] == "too_long"
    assert body["length"] == 2350
    assert body["limit"] == 2000
    assert_bilingual_message(body)
    assert model_inputs == []


def test_too_long_english_is_too_long(client, model_inputs):
    body = post(client, "a" * 2001)
    assert body["status"] == "too_long"
    assert body["length"] == 2001
    assert model_inputs == []


def test_exactly_2000_characters_is_processed(client, model_inputs, arabic_text_of_length):
    body = post(client, arabic_text_of_length(2000))
    assert body["status"] == "ok"
    assert len(model_inputs) == 1
