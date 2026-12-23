"""Tests for model.predict (T023), using the real ichkil model.

Skipped if the model has not been downloaded yet (run `uv run arabic-helper` once, or
`uv run python -c "from arabic_helper.download import ensure_model; ensure_model()"`).
"""

import unicodedata

import pytest

from arabic_helper.download import FILES, sha256_of
from arabic_helper.settings import model_dir

_model_file = model_dir() / "model.onnx"
pytestmark = pytest.mark.skipif(
    not _model_file.is_file() or sha256_of(_model_file) != FILES["model.onnx"][1],
    reason="model not downloaded yet",
)


def letters(text: str) -> str:
    return "".join(c for c in text if not unicodedata.combining(c))


@pytest.fixture(scope="module")
def predict():
    from arabic_helper.model import predict

    return predict


def test_keeps_the_letters_of_each_sentence_and_adds_marks(predict, sentences):
    for bare, _ in sentences:
        result = predict(bare)
        assert letters(result) == bare
        assert result != bare


def test_keeps_whitespace_and_line_breaks(predict):
    text = "  سطر أول\n\nسطر  ثان\tهنا \n"
    assert letters(predict(text)) == text


def test_non_arabic_characters_get_no_marks(predict):
    result = predict("Hello 123 مرحبا!")
    assert result.startswith("Hello 123 ")
    assert result.endswith("!")


def test_same_output_when_called_twice(predict, sentences):
    for bare, _ in sentences:
        assert predict(bare) == predict(bare)


def test_long_text_is_split_and_rejoined_without_losing_letters(predict, arabic_text_of_length):
    text = arabic_text_of_length(2000)
    assert letters(predict(text)) == text


def test_empty_and_whitespace_only_text(predict):
    assert predict("") == ""
    assert predict(" \n\t") == " \n\t"
