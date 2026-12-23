from arabic_helper.text import Letter, split_letters

TATWEEL = "\u0640"


def is_arabic_letter(char: str) -> bool:
    return ("\u0621" <= char <= "\u064a" or char == "\u0671") and char != TATWEEL


def split_words(text: str) -> list[list[Letter]]:
    """Group the Arabic letters into words, dropping everything else."""
    words: list[list[Letter]] = [[]]
    for letter in split_letters(text):
        if is_arabic_letter(letter.char):
            words[-1].append(letter)
        elif letter.char != TATWEEL:
            words.append([])
    return [word for word in words if word]


def letter_accuracy(reference: str, predicted: str, case_endings: bool = True) -> float:
    """Share of Arabic letters whose marks match the reference (0.0 to 1.0)."""
    reference_words = split_words(reference)
    expected = [letter for word in reference_words for letter in word]
    actual = [letter for word in split_words(predicted) for letter in word]

    if len(expected) != len(actual):
        raise ValueError(f"Different letter counts: {len(expected)} and {len(actual)}")
    for want, got in zip(expected, actual):
        if want.char != got.char:
            raise ValueError(f"Letters do not match: {want.char} and {got.char}")

    is_last = [i == len(word) - 1 for word in reference_words for i in range(len(word))]
    results = [
        set(want.user_marks) == set(got.user_marks)
        for want, got, last in zip(expected, actual, is_last)
        if case_endings or not last
    ]
    if not results:
        raise ValueError("No Arabic letters to score")
    return sum(results) / len(results)
