"""Shortlisted tashkil models for the benchmark (research.md §1).

Each module exposes:
    NAME: str
    diacritize(bare_lines: list[str]) -> list[str]   raw model output, one string per line
    model_size_bytes() -> int

Outputs may change spacing or punctuation; the benchmark moves the marks back onto the
original letters before scoring.
"""

from pathlib import Path

from scripts.datasets import CACHE_DIR

MODELS_DIR = CACHE_DIR / "models"

NAMES = ["ichkil", "catt", "libtashkeel", "mishkal"]


def chunk_words(text: str, max_chars: int) -> list[str]:
    """Split text at spaces into pieces of at most max_chars (a longer single word stays whole)."""
    chunks: list[str] = []
    current = ""
    for word in text.split(" "):
        candidate = f"{current} {word}" if current else word
        if len(candidate) > max_chars and current:
            chunks.append(current)
            current = word
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks


def total_size(paths: list[Path]) -> int:
    return sum(
        file.stat().st_size
        for path in paths
        for file in ([path] if path.is_file() else path.rglob("*"))
        if file.is_file()
    )
