"""Tests for split_letters and join_letters (T006; implemented by the maintainer in T007).

See data-model.md "Letter" (Letter.char, Letter.user_marks). Mark order inside a letter
is left to the implementation, so marks are compared as sets and round trips are
compared after NFC normalisation.
"""

import unicodedata

import pytest

from arabic_helper.text import join_letters, split_letters

FATHA = "\u064e"
DAMMA = "\u064f"
KASRA = "\u0650"
SUKUN = "\u0652"
SHADDA = "\u0651"
TANWEEN_FATH = "\u064b"
TATWEEL = "\u0640"
DAGGER_ALIF = "\u0670"  # Quranic superscript alef
SMALL_HIGH_JEEM = "\u06da"  # Quranic small high mark


def chars(letters):
    return [letter.char for letter in letters]


def marks(letters):
    return [set(letter.user_marks) for letter in letters]


def nfc(s):
    return unicodedata.normalize("NFC", s)


def test_bare_word():
    letters = split_letters("كتب")
    assert chars(letters) == ["ك", "ت", "ب"]
    assert marks(letters) == [set(), set(), set()]


def test_fully_vowelled_word():
    letters = split_letters(f"ك{FATHA}ت{FATHA}ب{FATHA}")
    assert chars(letters) == ["ك", "ت", "ب"]
    assert marks(letters) == [{FATHA}, {FATHA}, {FATHA}]


def test_different_marks_stay_on_their_own_letters():
    letters = split_letters(f"ق{FATHA}ر{FATHA}أ{SUKUN}ت{DAMMA}")
    assert chars(letters) == ["ق", "ر", "أ", "ت"]
    assert marks(letters) == [{FATHA}, {FATHA}, {SUKUN}, {DAMMA}]


@pytest.mark.parametrize(
    "text",
    [f"ب{SHADDA}{FATHA}", f"ب{FATHA}{SHADDA}"],
    ids=["shadda-then-fatha", "fatha-then-shadda"],
)
def test_shadda_and_fatha_on_one_letter_in_either_order(text):
    letters = split_letters(text)
    assert chars(letters) == ["ب"]
    assert marks(letters) == [{SHADDA, FATHA}]


def test_tanween_is_a_mark_on_its_letter():
    letters = split_letters(f"ب{TANWEEN_FATH}ا")
    assert chars(letters) == ["ب", "ا"]
    assert marks(letters) == [{TANWEEN_FATH}, set()]


def test_non_arabic_characters_pass_through_without_marks():
    text = "Hi 123 ٣٤، مرحبا!\nسطر\tجديد."
    letters = split_letters(text)
    assert chars(letters) == list(text)
    assert all(not letter.user_marks for letter in letters)


def test_spaces_and_line_breaks_are_letters():
    letters = split_letters(f"ب{KASRA} \n\nت")
    assert chars(letters) == ["ب", " ", "\n", "\n", "ت"]
    assert marks(letters) == [{KASRA}, set(), set(), set(), set()]


def test_tatweel_is_its_own_letter_and_keeps_its_mark():
    letters = split_letters(f"ب{TATWEEL}{FATHA}ت")
    assert chars(letters) == ["ب", TATWEEL, "ت"]
    assert marks(letters) == [set(), {FATHA}, set()]


def test_quranic_marks_stay_attached_to_their_letter():
    letters = split_letters(f"ه{DAGGER_ALIF}ذ{SMALL_HIGH_JEEM}ا")
    assert chars(letters) == ["ه", "ذ", "ا"]
    assert marks(letters) == [{DAGGER_ALIF}, {SMALL_HIGH_JEEM}, set()]


def test_persian_and_urdu_letters_are_separate_letters():
    letters = split_letters(f"پ{FATHA}گڈ")
    assert chars(letters) == ["پ", "گ", "ڈ"]
    assert marks(letters) == [{FATHA}, set(), set()]


def test_leading_mark_without_a_base_letter_is_not_lost():
    # Where the stray mark is attached is the maintainer's choice (see T007);
    # it only has to survive a round trip.
    text = f"{FATHA}ب"
    letters = split_letters(text)
    assert "ب" in chars(letters)
    assert nfc(join_letters(letters)) == nfc(text)


def test_empty_string():
    assert list(split_letters("")) == []
    assert join_letters([]) == ""


@pytest.mark.parametrize(
    "text",
    [
        "كتب",
        "ذَهَبَ الْوَلَدُ إِلَى الْمَدْرَسَةِ",
        f"ب{FATHA}{SHADDA}",
        f"ب{SHADDA}{FATHA}",
        "Hello 123 مرحبا!\nسطر ثانٍ",
        f"ه{DAGGER_ALIF}ذا{TATWEEL}{FATHA}",
        "پدر گل",
        "  \n\t ",
    ],
)
def test_round_trip(text):
    assert nfc(join_letters(split_letters(text))) == nfc(text)


def test_round_trip_on_shared_sentences(sentences):
    for bare, vowelled in sentences:
        assert join_letters(split_letters(bare)) == bare
        assert nfc(join_letters(split_letters(vowelled))) == nfc(vowelled)
