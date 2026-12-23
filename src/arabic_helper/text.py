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
