import unicodedata
from dataclasses import dataclass


@dataclass
class Letter:
    """One character and the marks that sit on it."""

    char: str
    user_marks: str = ""


def is_mark(char: str) -> bool:
    """True for vowels, shadda, sukun, tanween and Quranic marks."""
    return unicodedata.combining(char) != 0


def split_letters(text: str) -> list[Letter]:
    letters: list[Letter] = []
    for char in text:
        if not is_mark(char):
            letters.append(Letter(char))
        elif letters:
            letters[-1].user_marks += char
        else:
            # The text starts with a mark, so there is no letter to hold it.
            letters.append(Letter("", char))
    return letters


def join_letters(letters: list[Letter]) -> str:
    return "".join(letter.char + letter.user_marks for letter in letters)


SHADDA = "\u0651"
SUKUN = "\u0652"
TATWEEL = "\u0640"


def is_arabic_letter(char: str) -> bool:
    """True for standard Arabic letters, not Persian or Urdu ones."""
    in_range = "\u0621" <= char <= "\u064a" or char == "\u0671"
    return in_range and char != TATWEEL


def merge_marks(user: list[Letter], model: list[Letter]) -> list[Letter]:
    """Add the model's marks, but never change a mark the user typed."""
    if [letter.char for letter in user] != [letter.char for letter in model]:
        raise ValueError("The model's letters do not match the user's letters")

    merged = []
    for typed, guess in zip(user, model):
        marks = typed.user_marks
        if is_arabic_letter(typed.char):
            if marks == "":
                marks = guess.user_marks
            elif set(marks) == {SHADDA}:
                marks += "".join(
                    mark for mark in guess.user_marks if mark not in (SHADDA, SUKUN)
                )
        merged.append(Letter(typed.char, marks))
    return merged


MAX_LENGTH = 2000


def check_input(text: str) -> str:
    """Return "empty", "too_long", "no_arabic" or "ok", checked in that order."""
    if not text.strip():
        return "empty"
    if len(text) > MAX_LENGTH:
        return "too_long"
    if not any(is_arabic_letter(char) for char in text):
        return "no_arabic"
    return "ok"
