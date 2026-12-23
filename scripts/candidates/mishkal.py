"""Mishkal 0.4.1, rule- and dictionary-based baseline (GPL-3.0): https://github.com/linuxscout/mishkal

Baseline only: GPL-3.0, so it must never be imported by src/ (research.md §1).
"""

import importlib.util
from pathlib import Path

from scripts.candidates import total_size

NAME = "mishkal"
# Mishkal and the dictionary packages it loads; their size stands in for a model file.
PACKAGES = [
    "mishkal", "alyahmor", "arramooz", "asmai", "libqutrub", "maskouk", "naftawayh", "pyarabic",
    "qalsadi", "sylajone", "tashaphyne",
]  # fmt: skip

_vocalizer = None


def _get_vocalizer():
    global _vocalizer
    if _vocalizer is None:
        import mishkal.tashkeel

        _vocalizer = mishkal.tashkeel.TashkeelClass()
    return _vocalizer


def diacritize(bare_lines: list[str]) -> list[str]:
    vocalizer = _get_vocalizer()
    return [vocalizer.tashkeel(line) for line in bare_lines]


def model_size_bytes() -> int:
    paths = []
    for name in PACKAGES:
        spec = importlib.util.find_spec(name)
        if spec and spec.submodule_search_locations:
            paths.extend(Path(location) for location in spec.submodule_search_locations)
    return total_size(paths)
