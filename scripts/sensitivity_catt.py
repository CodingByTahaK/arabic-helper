"""Sensitivity check: rescore the CATT set without its unmarked short vowels before long vowels.

Usage: uv run --group benchmark python scripts/sensitivity_catt.py

The CATT reference often leaves the short vowel before a long vowel letter unmarked (research.md
§1 "Benchmark results"). This skips every letter that is bare in the reference and followed, in
the same word, by ا, و, ي or ى, then recomputes CATT accuracy and the overlap flags. The rule
looks only at the reference, so it treats every model the same. score.py, the benchmark table
and the selection rule are unchanged.
"""

import importlib
import sys
from dataclasses import replace
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.benchmark import Result, align, evaluate, overlap_flags, percent, strip_marks
from scripts.score import split_words

LONG_VOWEL_LETTERS = {"\u0627", "\u0648", "\u064a", "\u0649"}  # ا و ي ى


def is_skipped(word, index: int) -> bool:
    letter = word[index]
    following = word[index + 1].char if index + 1 < len(word) else None
    return not letter.user_marks and following in LONG_VOWEL_LETTERS


def adjusted_accuracy(references, predictions, case_endings: bool) -> tuple[float, int]:
    """Accuracy over non-skipped letters, and the number of letters skipped."""
    correct = total = skipped = 0
    for reference, predicted in zip(references, predictions):
        reference_words, predicted_words = split_words(reference), split_words(predicted)
        if [[l.char for l in w] for w in reference_words] != [
            [l.char for l in w] for w in predicted_words
        ]:
            raise ValueError("Letters do not match; align() should have prevented this")
        for ref_word, pred_word in zip(reference_words, predicted_words):
            for index, (want, got) in enumerate(zip(ref_word, pred_word)):
                if not case_endings and index == len(ref_word) - 1:
                    continue
                if is_skipped(ref_word, index):
                    skipped += 1
                    continue
                total += 1
                correct += set(want.user_marks) == set(got.user_marks)
    return correct / total, skipped


def main() -> None:
    from scripts.candidates import NAMES
    from scripts.datasets import WIKINEWS_FILE, catt_test_file, read_lines

    wikinews_lines = read_lines(WIKINEWS_FILE)
    catt_lines = read_lines(catt_test_file())
    catt_bare = [strip_marks(line) for line in catt_lines]

    original, adjusted, rows = [], [], []
    for name in NAMES:
        print(f"Running {name}...", file=sys.stderr, flush=True)
        model = importlib.import_module(f"scripts.candidates.{name}")
        wikinews, _, _ = evaluate(model, wikinews_lines)
        catt, catt_no_ce, _ = evaluate(model, catt_lines)
        predictions = [align(b, o)[0] for b, o in zip(catt_bare, model.diacritize(catt_bare))]
        catt_adj, skipped = adjusted_accuracy(catt_lines, predictions, case_endings=True)
        catt_no_ce_adj, _ = adjusted_accuracy(catt_lines, predictions, case_endings=False)
        result = Result(name=name, size_bytes=0, seconds=0.0, wikinews=wikinews, catt=catt)
        original.append(result)
        adjusted.append(replace(result, catt=catt_adj))
        rows.append((name, wikinews, catt, catt_adj, catt_no_ce, catt_no_ce_adj, skipped))

    flags_before, flags_after = overlap_flags(original), overlap_flags(adjusted)
    print(
        "| Model | WikiNews | CATT | CATT adjusted | CATT no CE | CATT no CE adjusted "
        "| Letters skipped | Flag (original) | Flag (adjusted) |"
    )
    print("|---|---|---|---|---|---|---|---|---|")
    for name, wikinews, catt, catt_adj, no_ce, no_ce_adj, skipped in rows:
        print(
            f"| {name} | {percent(wikinews)} | {percent(catt)} | {percent(catt_adj)} "
            f"| {percent(no_ce)} | {percent(no_ce_adj)} | {skipped} "
            f"| {flags_before[name] or '—'} | {flags_after[name] or '—'} |"
        )
    gaps = {r.name: r.wikinews - r.catt for r in adjusted}
    print("\nWikiNews − CATT adjusted gaps: " + ", ".join(f"{n} {g:+.1%}" for n, g in gaps.items()))


if __name__ == "__main__":
    main()
