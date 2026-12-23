"""libtashkeel bundled model (MIT): https://github.com/mush42/libtashkeel

Ports the input encoding and output decoding of crates/core/src/lib.rs (_do_tashkeel_impl)
at the pinned commit, without hints (no partial vowels) and without "taskeen" mode.
"""

import numpy as np
import onnxruntime as ort

from scripts.candidates import MODELS_DIR, chunk_words, total_size
from scripts.datasets import download

NAME = "libtashkeel"
COMMIT = "9b91c2dbc3dc4085dc4f77a9e250e5dd095d7d0c"
MODEL_URL = (
    f"https://raw.githubusercontent.com/mush42/libtashkeel/{COMMIT}/crates/core/data/ort/model.onnx"
)
MODEL_SHA256 = "52c40d42ca094ff9ff07a091d0a1eafd7baa5cf2388e60a9cc89bacd8e5e955f"
MODEL_FILE = MODELS_DIR / "libtashkeel" / "model.onnx"
MAX_CHARS = 500

# crates/core/data/input_id_map.json
INPUT_CHARS = "_ #!\"()-./:[]«»،؛؟ءآأؤإئابةتثجحخدذرزسشصضطظعغفقكلمنهوىي"
INPUT_ID_MAP = {char: index for index, char in enumerate(INPUT_CHARS)}
# crates/core/data/target_id_map.json (id 0 is padding)
TARGETS = [
    "", "", "\u064b", "\u064c", "\u064d", "\u064e", "\u064f", "\u0650",
    "\u0651\u064b", "\u0651\u064c", "\u0651\u064d", "\u0651\u064e", "\u0651\u064f", "\u0651\u0650",
    "\u0652",
]  # fmt: skip
NO_HINT = 1  # hint_id_map.json: "" means no partial vowel given
NUMERAL_SYMBOL = "#"
NUMERALS = set("0123456789٠١٢٣٤٥٦٧٨٩")

_session = None


def _get_session() -> ort.InferenceSession:
    global _session
    if _session is None:
        download(MODEL_URL, MODEL_FILE, MODEL_SHA256)
        _session = ort.InferenceSession(str(MODEL_FILE), providers=["CPUExecutionProvider"])
    return _session


def _diacritize_one(text: str) -> str:
    text = text.strip()
    kept = []  # characters the model sees, as (position in text, model character)
    for position, char in enumerate(text):
        if char in INPUT_ID_MAP:
            kept.append((position, char))
        elif char in NUMERALS:
            kept.append((position, NUMERAL_SYMBOL))
    if not kept:
        return text
    ids = np.array([[INPUT_ID_MAP[char] for _, char in kept]], dtype=np.int64)
    hints = np.full_like(ids, NO_HINT)
    lengths = np.array([ids.shape[1]], dtype=np.int64)
    predictions = _get_session().run(
        None, {"char_inputs": ids, "diac_inputs": hints, "input_lengths": lengths}
    )[0][0]
    marks = {position: TARGETS[int(label)] for (position, _), label in zip(kept, predictions)}
    return "".join(char + marks.get(position, "") for position, char in enumerate(text))


def diacritize(bare_lines: list[str]) -> list[str]:
    return [
        " ".join(_diacritize_one(chunk) for chunk in chunk_words(line, MAX_CHARS))
        for line in bare_lines
    ]


def model_size_bytes() -> int:
    _get_session()
    return total_size([MODEL_FILE])
