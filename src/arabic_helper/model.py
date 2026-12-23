"""Run the ichkil tashkil model locally with onnxruntime (research.md §1, §4).

The label table and character normalisation follow ichkil 1.1.0's pipeline.py (MIT,
https://github.com/Ichkil/ichkil-python), without its dependency on huggingface-hub. Unlike
ichkil's own diacritize(), whitespace and every original character are kept in place.
"""

import json
import re
import unicodedata

import numpy as np
import onnxruntime as ort

from arabic_helper.download import ensure_model

# Model label -> marks. 0 = not a letter, 1 = letter with no mark.
LABELS = (
    "", "",
    "\u064e", "\u064f", "\u0650", "\u0652", "\u0651",  # fatha damma kasra sukun shadda
    "\u0651\u064e", "\u0651\u064f", "\u0651\u0650",  # shadda + fatha/damma/kasra
    "\u064b", "\u064c", "\u064d",  # tanween fath/damm/kasr
    "\u0651\u064b", "\u0651\u064c", "\u0651\u064d",  # shadda + tanween
)  # fmt: skip

# Letters the model decorates (ichkil's AR_LETTER_RE).
LETTER_RE = re.compile(r"[\u0621-\u063A\u0641-\u064A]")
# Presentation variants the model was trained on as their base letters.
CHAR_MAP = {"\u0671": "\u0627", "\u06cc": "\u064a", "\u06a9": "\u0643", "\u06c1": "\u0647"}
# Characters the model never sees: tatweel and zero-width characters (combining marks are
# skipped too, in _seen_by_model). They stay in the output where they were.
SKIPPED = re.compile(r"[\u0640\u200b-\u200f\ufeff]")

MAX_CHARS = 1000  # the model takes up to 1,024 characters

_session: ort.InferenceSession | None = None
_sym2id: dict[str, int] = {}
_unk_id = 1


def _load() -> ort.InferenceSession:
    global _session, _sym2id, _unk_id
    if _session is None:
        model_path = ensure_model()
        config = json.loads((model_path.parent / "config.json").read_text(encoding="utf-8"))
        _sym2id = config["sym2id"]
        _unk_id = _sym2id.get("<unk>", 1)
        available = ort.get_available_providers()
        providers = ["CPUExecutionProvider"]
        if "CUDAExecutionProvider" in available:
            providers.insert(0, "CUDAExecutionProvider")
        _session = ort.InferenceSession(str(model_path), providers=providers)
    return _session


def _seen_by_model(char: str) -> bool:
    return not SKIPPED.match(char) and not unicodedata.combining(char)


def _chunks(words: list[str]) -> list[list[int]]:
    """Group word indices so that each group, joined by single spaces, fits the model."""
    groups: list[list[int]] = []
    length = 0
    for index, word in enumerate(words):
        added = len(word) + (1 if groups and groups[-1] else 0)
        if groups and groups[-1] and length + added <= MAX_CHARS:
            groups[-1].append(index)
            length += added
        else:
            groups.append([index])
            length = len(word)
    return groups


def _letters(text: str) -> str:
    return "".join(char for char in text if not unicodedata.combining(char))


def _diacritize_words(words: list[str]) -> list[str]:
    """Add marks to a group of words that fits the model in one call."""
    model_chars: list[str] = []
    positions: list[tuple[int, int]] = []  # (word, character) for each model character
    for w, word in enumerate(words):
        if w:
            model_chars.append(" ")
            positions.append((-1, -1))
        for c, char in enumerate(word):
            if _seen_by_model(char):
                model_chars.append(CHAR_MAP.get(char, char))
                positions.append((w, c))
    if not model_chars:
        return words
    ids = np.array([[_sym2id.get(char, _unk_id) for char in model_chars]], dtype=np.int64)
    logits = _load().run(["logits"], {"input_ids": ids})[0][0]
    labels = logits.argmax(axis=-1)

    marks: dict[tuple[int, int], str] = {}
    for (w, c), model_char, label in zip(positions, model_chars, labels):
        if w >= 0 and LETTER_RE.fullmatch(model_char):
            marks[(w, c)] = LABELS[int(label)] if int(label) < len(LABELS) else ""
    output = [
        "".join(char + marks.get((w, c), "") for c, char in enumerate(word))
        for w, word in enumerate(words)
    ]
    # Safety net (research.md §4): never return different letters than were given.
    if [_letters(word) for word in output] != [_letters(word) for word in words]:
        return words
    return output


def predict(bare_text: str) -> str:
    """bare_text with the model's marks added. Whitespace and other characters are unchanged."""
    _load()
    parts = re.split(r"(\s+)", bare_text)  # words at even indices, whitespace at odd ones
    words = parts[0::2]
    for group in _chunks(words):
        for index, marked in zip(group, _diacritize_words([words[i] for i in group])):
            words[index] = marked
    parts[0::2] = words
    return "".join(parts)
