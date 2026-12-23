"""ichkil 1.1.0, model v0.3.0 (MIT): https://huggingface.co/ichkil/ichkil"""

from pathlib import Path

from scripts.candidates import MODELS_DIR, chunk_words, total_size

NAME = "ichkil"
MAX_CHARS = 1000  # model max_seq_len is 1024 characters

_diacritizer = None


def _model():
    global _diacritizer
    if _diacritizer is None:
        from ichkil import Diacritizer

        _diacritizer = Diacritizer(cache_dir=str(MODELS_DIR / "ichkil"))  # pinned to v0.3.0
    return _diacritizer


def diacritize(bare_lines: list[str]) -> list[str]:
    model = _model()
    return [
        " ".join(model.diacritize(chunk) for chunk in chunk_words(line, MAX_CHARS))
        for line in bare_lines
    ]


def model_size_bytes() -> int:
    _model()
    return total_size(list(Path(MODELS_DIR / "ichkil").rglob("model.onnx")))
