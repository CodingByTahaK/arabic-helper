"""Benchmark the shortlisted tashkil models (research.md §1 and §2).

Usage: uv run --group benchmark python scripts/benchmark.py [--models ichkil catt ...]

For each model: strip the marks from each test set, run the model, move its marks back onto
the original letters, and score with letter_accuracy (with and without case endings). Also
times one typical sentence and records the model size. Prints a Markdown table.
"""

import argparse
import importlib
import statistics
import sys
import time
from dataclasses import dataclass
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from arabic_helper.text import join_letters, split_letters
from scripts.score import is_arabic_letter
from scripts.score_cli import score_lines

SPEED_LIMIT_SECONDS = 2.0  # SC-001
TARGET = 0.90  # SC-003, on WikiNews with case endings
FLAG_POINTS = 0.03  # overlap flag: gap more than 3 points from the median gap

# A typical sentence of about 20 words (SC-001).
TYPICAL_SENTENCE = (
    "ذهب الطالب إلى المكتبة صباح أمس ليستعير كتابا جديدا عن تاريخ الأندلس "
    "ثم عاد إلى البيت وقرأ فصلين منه مساء"
)

# Letters some models normalise; treated as equal when moving marks back.
EQUIVALENT_LETTERS = {"\u0671": "\u0627", "\u06cc": "\u064a", "\u06a9": "\u0643", "\u06c1": "\u0647"}


@dataclass
class Result:
    name: str
    size_bytes: int
    seconds: float  # median time for TYPICAL_SENTENCE
    wikinews: float  # accuracy with case endings, 0..1
    catt: float  # accuracy with case endings, 0..1
    wikinews_no_ce: float | None = None
    catt_no_ce: float | None = None
    learner: float | None = None
    learner_no_ce: float | None = None
    fallback_lines: int = 0  # lines where the model changed letters, scored as typed

    @property
    def average(self) -> float:
        return (self.wikinews + self.catt) / 2


@dataclass
class Selection:
    model: Result | None
    miss: bool  # True if the chosen model does not reach TARGET on WikiNews


# Rules ----------------------------------------------------------------------------------


def rank(results: list[Result]) -> list[Result]:
    """Highest plain average of WikiNews and CATT (with case endings) first."""
    return sorted(results, key=lambda r: r.average, reverse=True)


def overlap_flags(results: list[Result]) -> dict[str, str | None]:
    """'WikiNews' or 'CATT' for a gap more than 3 points from the median gap, else None."""
    gaps = {r.name: r.wikinews - r.catt for r in results}
    median = statistics.median(gaps.values())
    flags: dict[str, str | None] = {}
    for name, gap in gaps.items():
        distance = round(gap - median, 9)  # so a gap of exactly 3 points does not flag
        if distance > FLAG_POINTS:
            flags[name] = "WikiNews"
        elif distance < -FLAG_POINTS:
            flags[name] = "CATT"
        else:
            flags[name] = None
    return flags


def select(results: list[Result]) -> Selection:
    fast = [r for r in results if r.seconds < SPEED_LIMIT_SECONDS]
    passing = [r for r in fast if r.wikinews >= TARGET]
    if passing:
        return Selection(min(passing, key=lambda r: r.size_bytes), miss=False)
    ranked = rank(fast)
    return Selection(ranked[0] if ranked else None, miss=True)


# Running the models ---------------------------------------------------------------------


def strip_marks(text: str) -> str:
    return "".join(letter.char for letter in split_letters(text))


def _is_alignable(char: str) -> bool:
    return is_arabic_letter(char) or char in EQUIVALENT_LETTERS


def align(bare: str, output: str) -> tuple[str, bool]:
    """Put the marks from output onto the Arabic letters of bare.

    Returns (text, True), or (bare, False) if the model changed the Arabic letters.
    """
    predicted = [
        (EQUIVALENT_LETTERS.get(letter.char, letter.char), letter.user_marks)
        for letter in split_letters(output)
        if _is_alignable(letter.char)
    ]
    letters = split_letters(bare)
    targets = [letter for letter in letters if _is_alignable(letter.char)]
    if [EQUIVALENT_LETTERS.get(letter.char, letter.char) for letter in targets] != [
        char for char, _ in predicted
    ]:
        return bare, False
    for letter, (_, marks) in zip(targets, predicted):
        letter.user_marks = marks
    return join_letters(letters), True


def evaluate(model, references: list[str]) -> tuple[float, float, int]:
    """Accuracy with and without case endings, and the number of fallback lines."""
    bare = [strip_marks(line) for line in references]
    aligned = [align(b, o) for b, o in zip(bare, model.diacritize(bare))]
    predictions = [text for text, _ in aligned]
    fallbacks = sum(1 for _, ok in aligned if not ok)
    with_ce = score_lines(references, predictions, case_endings=True)
    without_ce = score_lines(references, predictions, case_endings=False)
    return with_ce.accuracy, without_ce.accuracy, fallbacks


def time_sentence(model, runs: int = 10) -> float:
    model.diacritize([TYPICAL_SENTENCE])  # warm-up: loads the model
    times = []
    for _ in range(runs):
        start = time.perf_counter()
        model.diacritize([TYPICAL_SENTENCE])
        times.append(time.perf_counter() - start)
    return statistics.median(times)


def run(name: str, test_sets: dict[str, list[str] | None]) -> Result:
    model = importlib.import_module(f"scripts.candidates.{name}")
    seconds = time_sentence(model)
    print(f"  {name}: WikiNews...", file=sys.stderr, flush=True)
    wikinews, wikinews_no_ce, fallbacks = evaluate(model, test_sets["wikinews"])
    print(f"  {name}: CATT...", file=sys.stderr, flush=True)
    catt, catt_no_ce, catt_fallbacks = evaluate(model, test_sets["catt"])
    learner = learner_no_ce = None
    if test_sets["learner"]:
        learner, learner_no_ce, learner_fallbacks = evaluate(model, test_sets["learner"])
        fallbacks += learner_fallbacks
    return Result(
        name=name,
        size_bytes=model.model_size_bytes(),
        seconds=seconds,
        wikinews=wikinews,
        catt=catt,
        wikinews_no_ce=wikinews_no_ce,
        catt_no_ce=catt_no_ce,
        learner=learner,
        learner_no_ce=learner_no_ce,
        fallback_lines=fallbacks + catt_fallbacks,
    )


# Report ---------------------------------------------------------------------------------


def percent(value: float | None) -> str:
    return "—" if value is None else f"{value:.1%}"


def report(results: list[Result], learner_available: bool) -> str:
    flags = overlap_flags(results)
    selection = select(results)
    lines = [
        "| Rank | Model | Size (MB) | Time (s) | WikiNews | WikiNews no CE | CATT | CATT no CE "
        "| Learner | Learner no CE | Average | Overlap flag | Fallback lines |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for position, r in enumerate(rank(results), start=1):
        lines.append(
            f"| {position} | {r.name} | {r.size_bytes / 1e6:.1f} | {r.seconds:.3f} "
            f"| {percent(r.wikinews)} | {percent(r.wikinews_no_ce)} | {percent(r.catt)} "
            f"| {percent(r.catt_no_ce)} | {percent(r.learner)} | {percent(r.learner_no_ce)} "
            f"| {percent(r.average)} | {flags[r.name] or '—'} | {r.fallback_lines} |"
        )
    lines.append("")
    lines.append(
        "WikiNews and CATT columns count case endings unless marked \"no CE\". Rank is the plain "
        "average of WikiNews and CATT with case endings; overlap flags never change it. "
        "Fallback lines: the model changed letters, so the line is scored as typed."
    )
    if not learner_available:
        lines.append("Learner set: data/learner_set.tsv not found, so it was skipped.")
    lines.append("")
    if selection.model is None:
        lines.append(f"Selected: none (no model is under {SPEED_LIMIT_SECONDS:.0f} s).")
    else:
        m = selection.model
        status = (
            f"misses the {TARGET:.0%} target on WikiNews (SC-003)"
            if selection.miss
            else f"meets the {TARGET:.0%} target"
        )
        lines.append(f"Selected: **{m.name}**: {percent(m.wikinews)} on WikiNews, {status}.")
        if flags[m.name]:
            lines.append(f"Note: {m.name} has a possible training overlap with {flags[m.name]}.")
    return "\n".join(lines)


def main() -> None:
    from scripts.candidates import NAMES
    from scripts.datasets import WIKINEWS_FILE, catt_test_file, learner_sentences, read_lines

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--models", nargs="+", choices=NAMES, default=NAMES)
    args = parser.parse_args()

    learner = learner_sentences()
    test_sets = {
        "wikinews": read_lines(WIKINEWS_FILE),
        "catt": read_lines(catt_test_file()),
        "learner": learner,
    }
    results = []
    for name in args.models:
        print(f"Running {name}...", file=sys.stderr, flush=True)
        results.append(run(name, test_sets))
    print(report(results, learner_available=learner is not None))


if __name__ == "__main__":
    main()
