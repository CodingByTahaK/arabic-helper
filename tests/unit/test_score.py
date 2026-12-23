"""Tests for letter_accuracy (T008; implemented by the maintainer in T009).

Definition: research.md §2 "Accuracy definition". Only Arabic letters are scored, a
letter with no mark counts as the class "no mark", and "without case endings" leaves
out the last Arabic letter of each word.
"""

import pytest

from scripts.score import letter_accuracy

# 10 Arabic letters: ق ر أ ت | ا ل ك ت ا ب
REFERENCE = "قَرَأْتُ الْكِتَابَ"


def test_reference_has_ten_arabic_letters():
    # Guards the expected numbers below.
    assert sum(1 for c in REFERENCE if "\u0621" <= c <= "\u064a") == 10


@pytest.mark.parametrize("case_endings", [True, False])
def test_identical_text_scores_one(case_endings):
    assert letter_accuracy(REFERENCE, REFERENCE, case_endings) == pytest.approx(1.0)


def test_one_wrong_vowel_in_ten_letters():
    predicted = "قُرَأْتُ الْكِتَابَ"  # fatha → damma on the first letter
    assert letter_accuracy(REFERENCE, predicted, True) == pytest.approx(0.9)
    # Without case endings, ت and ب (last letters of the two words) are left out: 1 wrong of 8.
    assert letter_accuracy(REFERENCE, predicted, False) == pytest.approx(7 / 8)


def test_no_mark_matching_no_mark_is_correct():
    assert letter_accuracy("قرأت الكتاب", "قرأت الكتاب", True) == pytest.approx(1.0)


def test_adding_a_mark_where_the_reference_has_none_is_wrong():
    predicted = "قَرَأْتُ الْكِتَاْبَ"  # sukun added on the bare alif
    assert letter_accuracy(REFERENCE, predicted, True) == pytest.approx(0.9)


def test_wrong_mark_only_on_last_letter_of_a_word():
    predicted = "قَرَأْتُ الْكِتَابُ"  # case ending fatha → damma
    assert letter_accuracy(REFERENCE, predicted, True) == pytest.approx(0.9)
    assert letter_accuracy(REFERENCE, predicted, False) == pytest.approx(1.0)


def test_spaces_punctuation_and_digits_are_not_scored():
    reference = "قَرَأْتُ 3 كُتُبٍ، وَ ٤ مَجَلَّاتٍ!\n"
    predicted = "قُرَأْتُ 3 كُتُبٍ، وَ ٤ مَجَلَّاتٍ!\n"  # one wrong vowel
    arabic_letters = sum(1 for c in reference if "\u0621" <= c <= "\u064a")
    assert letter_accuracy(reference, predicted, True) == pytest.approx(
        (arabic_letters - 1) / arabic_letters
    )


def test_last_letter_is_found_when_punctuation_follows_the_word():
    reference = REFERENCE + "،"
    predicted = "قَرَأْتُ الْكِتَابُ،"  # case ending wrong, then an Arabic comma
    assert letter_accuracy(reference, predicted, True) == pytest.approx(0.9)
    assert letter_accuracy(reference, predicted, False) == pytest.approx(1.0)


def test_mark_order_within_a_letter_does_not_matter():
    shadda_first = "الط\u0651\u064eالِبُ"
    fatha_first = "الط\u064e\u0651الِبُ"
    assert letter_accuracy(shadda_first, fatha_first, True) == pytest.approx(1.0)


def test_different_bare_letters_raise_an_error_naming_the_mismatch():
    with pytest.raises(ValueError) as error:
        letter_accuracy("كَتَبَ", "كَتَمَ", True)
    message = str(error.value)
    assert "ب" in message and "م" in message


def test_different_number_of_letters_raises_an_error():
    with pytest.raises(ValueError):
        letter_accuracy("كَتَبَ", "كَتَبَتْ", True)
