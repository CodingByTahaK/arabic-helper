"""Edited results sent back through POST /api/tashkil keep the edits (T031; Story 2, Scenario 3).

Uses the fake model from conftest.py, which adds a fatha to every Arabic letter.
"""

from arabic_helper.text import join_letters, split_letters

FATHA = "\u064e"
DAMMA = "\u064f"
KASRA = "\u0650"
SUKUN = "\u0652"
SHADDA = "\u0651"
TANWEEN_DAMM = "\u064c"

TEXT = "ذهب الولد إلى المدرسة"


def tashkil(client, text: str) -> str:
    response = client.post("/api/tashkil", json={"text": text})
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    return body["result"]


def with_marks(text: str, changes: dict[int, str]) -> str:
    """text with the marks on letter i (counting every character) replaced by changes[i]."""
    letters = split_letters(text)
    for index, marks in changes.items():
        letters[index].user_marks = marks
    return join_letters(letters)


def test_changed_vowels_are_kept_and_removed_ones_are_filled_again(client):
    first = tashkil(client, TEXT)
    # Letters: ذ0 ه1 ب2 ' '3 ا4 ل5 و6 ل7 د8 ' '9 إ10 ل11 ى12 ' '13 ا14 ل15 م16 د17 ر18 س19 ة20
    changed = {0: DAMMA, 5: SUKUN, 8: TANWEEN_DAMM, 16: KASRA, 17: SHADDA + FATHA}
    removed = [1, 11, 20]
    edited = with_marks(first, {**changed, **{i: "" for i in removed}})

    second = split_letters(tashkil(client, edited))

    for index, marks in changed.items():
        assert set(second[index].user_marks) == set(marks), f"letter {index} lost the user's edit"
    for index in removed:
        assert second[index].user_marks == FATHA, f"letter {index} was not filled again"


def test_shadda_only_edit_keeps_the_shadda_and_gains_a_vowel(client):
    first = tashkil(client, TEXT)
    edited = with_marks(first, {6: SHADDA})  # و

    second = split_letters(tashkil(client, edited))

    assert set(second[6].user_marks) == {SHADDA, FATHA}


def test_rerunning_an_unedited_result_returns_it_unchanged(client):
    first = tashkil(client, TEXT)
    assert tashkil(client, first) == first
