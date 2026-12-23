"""Score a vowelled prediction file against a reference file, line by line.

Usage: uv run python scripts/score_cli.py --reference REF --predicted PRED

Scores are totalled over all scored letters, not averaged per line. A line whose letters do
not match the reference counts as all wrong and is reported.
"""

import argparse
import sys
from dataclasses import dataclass, field
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.score import letter_accuracy, split_words


@dataclass
class Totals:
    correct: float = 0.0
    letters: int = 0
    mismatched_lines: list[int] = field(default_factory=list)

    @property
    def accuracy(self) -> float:
        return self.correct / self.letters if self.letters else 0.0


def scored_letter_count(reference: str, case_endings: bool) -> int:
    words = split_words(reference)
    letters = sum(len(word) for word in words)
    return letters if case_endings else letters - len(words)


def score_lines(references: list[str], predictions: list[str], case_endings: bool) -> Totals:
    if len(references) != len(predictions):
        raise ValueError(f"{len(references)} reference lines but {len(predictions)} predicted")
    totals = Totals()
    for number, (reference, predicted) in enumerate(zip(references, predictions), start=1):
        count = scored_letter_count(reference, case_endings)
        if count == 0:
            continue
        totals.letters += count
        try:
            totals.correct += letter_accuracy(reference, predicted, case_endings) * count
        except ValueError:
            totals.mismatched_lines.append(number)
    return totals


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--predicted", type=Path, required=True)
    args = parser.parse_args()

    references = args.reference.read_text(encoding="utf-8").splitlines()
    predictions = args.predicted.read_text(encoding="utf-8").splitlines()
    for case_endings, label in [(True, "with case endings"), (False, "without case endings")]:
        totals = score_lines(references, predictions, case_endings)
        print(f"{label}: {totals.accuracy:.2%} of {totals.letters} letters")
    if totals.mismatched_lines:
        print(f"lines with mismatched letters (counted as wrong): {totals.mismatched_lines}")


if __name__ == "__main__":
    main()
