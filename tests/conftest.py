"""Shared test fixtures."""

import itertools

import pytest

# (bare, fully vowelled) pairs of short MSA sentences.
SENTENCES = [
    ("ذهب الولد إلى المدرسة", "ذَهَبَ الْوَلَدُ إِلَى الْمَدْرَسَةِ"),
    ("كتب الطالب الدرس", "كَتَبَ الطَّالِبُ الدَّرْسَ"),
    ("قرأت كتابا جميلا", "قَرَأْتُ كِتَابًا جَمِيلًا"),
]


@pytest.fixture
def sentences():
    """Short Arabic sentences as (bare, fully vowelled) pairs."""
    return list(SENTENCES)


@pytest.fixture
def arabic_text_of_length():
    """Return a function that builds an Arabic string of exactly n characters.

    The string is made of bare Arabic letters and single spaces, so every
    character counts towards the 2,000-character limit.
    """

    def build(n: int) -> str:
        return "".join(itertools.islice(itertools.cycle("كتب الولد الدرس "), n))

    return build
