"""Tests for check_input (T034; implemented by the maintainer in T036).

Rules: data-model.md InputText (InputText.text, InputText.length, InputText.has_arabic) and the
"Checks, in order" list there. The limit is 2,000 characters, counting every character.
"""

from arabic_helper.text import check_input

FATHA = "\u064e"
TATWEEL = "\u0640"

WORDS = "كتب الولد الدرس "  # 16 characters


def arabic_of_length(n: int) -> str:
    return (WORDS * (n // len(WORDS) + 1))[:n]


def test_empty_text():
    assert check_input("") == "empty"


def test_whitespace_only():
    assert check_input("   \t\n  \n") == "empty"


def test_english_only():
    assert check_input("Hello, world") == "no_arabic"


def test_digits_and_punctuation_only():
    assert check_input("123 ٤٥٦ ، ؟ !") == "no_arabic"


def test_tatweel_only():
    assert check_input(TATWEEL * 3) == "no_arabic"


def test_marks_only_with_no_letters():
    assert check_input("\u064e\u064f\u0650\u0651\u0652") == "no_arabic"


def test_a_short_arabic_sentence():
    assert check_input("ذهب الولد إلى المدرسة") == "ok"


def test_arabic_mixed_with_other_text():
    assert check_input("Hello 123 مرحبا!") == "ok"


def test_exactly_2000_characters():
    text = arabic_of_length(2000)
    assert len(text) == 2000
    assert check_input(text) == "ok"


def test_2001_characters():
    assert check_input(arabic_of_length(2001)) == "too_long"


def test_2001_characters_of_english_is_too_long_not_no_arabic():
    assert check_input("a" * 2001) == "too_long"


def test_marks_count_towards_the_length():
    # 1,500 letters with a fatha on each Arabic letter: over 2,000 characters in all.
    bare = arabic_of_length(1500)
    vowelled = "".join(c + FATHA if c != " " else c for c in bare)
    assert len(bare) <= 2000 < len(vowelled)
    assert check_input(vowelled) == "too_long"


def test_spaces_count_towards_the_length():
    # Whitespace around the text is not stripped before measuring.
    assert check_input("كتب" + " " * 1998) == "too_long"
