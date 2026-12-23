"""Tests for merge_marks (T024; implemented by the maintainer in T026).

Rules: data-model.md "Letter" merge-rule table (Letter.user_marks, Letter.model_marks) and the
note under it. merge_marks takes the letters of the user's text and the letters of the model's
output (same characters, marks in each Letter's user_marks) and returns the merged letters.
Marks inside a letter are compared as sets.
"""

from arabic_helper.text import join_letters, merge_marks, split_letters

FATHA = "\u064e"
DAMMA = "\u064f"
KASRA = "\u0650"
SUKUN = "\u0652"
SHADDA = "\u0651"
TANWEEN_FATH = "\u064b"


def merge(user_text: str, model_text: str):
    return merge_marks(split_letters(user_text), split_letters(model_text))


def chars(letters):
    return [letter.char for letter in letters]


def marks(letters):
    return [set(letter.user_marks) for letter in letters]


# One test per row of the merge-rule table ------------------------------------------------


def test_letter_with_a_typed_vowel_keeps_the_users_marks_exactly():
    result = merge(f"ك{FATHA}تب", f"ك{DAMMA}ت{FATHA}ب{FATHA}")
    assert marks(result)[0] == {FATHA}


def test_letter_with_only_a_typed_shadda_gets_the_models_vowel():
    result = merge(f"ب{SHADDA}", f"ب{FATHA}")
    assert marks(result) == [{SHADDA, FATHA}]


def test_bare_letter_gets_the_models_marks():
    result = merge("ب", f"ب{KASRA}")
    assert marks(result) == [{KASRA}]


def test_non_arabic_characters_are_unchanged():
    result = merge("Hi 3!", "Hi 3!")
    assert join_letters(result) == "Hi 3!"


def test_non_arabic_characters_get_no_marks_even_if_the_model_adds_some():
    result = merge("3", f"3{FATHA}")
    assert marks(result) == [set()]


# Further cases from T024 ------------------------------------------------------------------


def test_users_tanween_is_kept_over_the_models_vowel():
    result = merge(f"ب{TANWEEN_FATH}ا", f"ب{FATHA}ا")
    assert marks(result)[0] == {TANWEEN_FATH}


def test_users_sukun_is_kept():
    result = merge(f"ل{SUKUN}", f"ل{FATHA}")
    assert marks(result) == [{SUKUN}]


def test_typed_vowel_without_shadda_gets_no_shadda_from_the_model():
    result = merge(f"م{FATHA}", f"م{SHADDA}{FATHA}")
    assert marks(result) == [{FATHA}]
    assert join_letters(result).count(SHADDA) == 0


def test_shadda_only_letter_gets_exactly_one_shadda_when_the_model_also_has_one():
    result = merge(f"ب{SHADDA}", f"ب{SHADDA}{FATHA}")
    assert marks(result) == [{SHADDA, FATHA}]
    assert join_letters(result).count(SHADDA) == 1


def test_fully_vowelled_input_keeps_every_typed_mark():
    # قَالَ: the alif is bare on purpose. The model marks it with a sukun. Only the typed marks
    # are guaranteed to stay; the bare alif may gain the model's mark, so the result is not
    # compared with the input.
    result = merge(f"ق{FATHA}ال{FATHA}", f"ق{FATHA}ا{SUKUN}ل{FATHA}")
    assert marks(result)[0] == {FATHA}
    assert marks(result)[2] == {FATHA}


def test_persian_and_urdu_letters_are_unchanged_and_get_no_marks():
    result = merge("پدر گل", f"پ{FATHA}د{FATHA}ر{DAMMA} گ{DAMMA}ل{SUKUN}")
    assert chars(result) == list("پدر گل")
    assert marks(result)[0] == set()  # پ
    assert marks(result)[4] == set()  # گ
    assert marks(result)[1] == {FATHA}  # د is an Arabic letter


def test_result_letters_equal_input_letters():
    user = f"ذ{DAMMA}هب الولد،\n3 كتب."
    model = f"ذ{FATHA}ه{FATHA}ب{FATHA} ا{SUKUN}ل{SUKUN}و{FATHA}ل{FATHA}د{DAMMA}،\n3 ك{DAMMA}ت{DAMMA}ب{TANWEEN_FATH}."
    result = merge(user, model)
    assert chars(result) == chars(split_letters(user))
    assert marks(result)[0] == {DAMMA}  # typed damma kept over the model's fatha
