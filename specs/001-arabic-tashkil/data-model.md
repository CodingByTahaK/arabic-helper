# Data Model: Add Tashkil to Arabic Text

Nothing is stored. These are the in-memory shapes passed between the page, the server and the model.

## InputText

The text the user typed or pasted.

| Field | Meaning | Rules |
|-------|---------|-------|
| `text` | Raw string exactly as entered | Never changed by the system |
| `length` | Number of characters in `text` | Every character counts, including marks, spaces and line breaks |
| `has_arabic` | Whether `text` contains at least one Arabic letter | Arabic letters are the base letters U+0621–U+064A except tatweel U+0640 (plus alef wasla U+0671); marks, tatweel and digits do not count |

**Checks, in order** (written by the maintainer in `text.py`):

1. `text` is empty or whitespace only → status `empty`
2. `length` > 2,000 → status `too_long` (text is not processed or trimmed)
3. `has_arabic` is false → status `no_arabic`
4. Otherwise → status `ok`, the text goes to the model

The length check comes before the Arabic check so a very long non-Arabic paste still gets the length
message.

## Letter

One base character from the input plus the marks attached to it.

| Field | Meaning |
|-------|---------|
| `char` | The base character (Arabic letter or any other character) |
| `user_marks` | Marks that follow the character in the text it was split from, in order (may be empty) |

There is no separate field for the model's marks. The user's text and the model's output are each
split into their own list of `Letter`s, and `merge_marks(user, model)` compares them letter by
letter. In the user's list `user_marks` holds the marks the user typed; in the model's list the same
field holds the marks the model predicted. Both lists must have the same characters in the same
order, or `merge_marks` raises `ValueError`.

**Marks handled**: fatha U+064E, damma U+064F, kasra U+0650, sukun U+0652, shadda U+0651, and
tanween fath U+064B, damm U+064C, kasr U+064D. Any other combining mark (for example, Quranic
marks) is kept unchanged and is never added by the model.

**Merge rule** (written by the maintainer in `text.py`):

| User typed on this letter | Result |
|---------------------------|--------|
| Any vowel, sukun or tanween | User's marks exactly |
| Shadda only | Shadda + the model's vowel (the model's own shadda is not doubled) |
| Nothing | Model's marks |
| Non-Arabic character | Unchanged |

A letter the user left bare always gets the model's marks, even when the rest of the text is fully
vowelled. So a fully vowelled input is not guaranteed to come back identical (for example, the model
may add a mark to a long-vowel letter); only the marks the user typed are guaranteed to stay.

## VowelledResult

| Field | Meaning | Rules |
|-------|---------|-------|
| `text` | Input with marks added | Same base characters, order, spacing and line breaks as the input; only marks are added |

After it is shown, the result is plain editable text in the browser. Edits are never sent back to
the server unless the user pastes them into the input and presses the button again.

## Message

A bilingual message shown instead of a result.

| Field | Meaning |
|-------|---------|
| `status` | `empty`, `no_arabic` or `too_long` |
| `en` | English text |
| `ar` | Arabic text |
| `length`, `limit` | Only for `too_long`: current length and 2,000 |

## State flow (page)

```text
idle ──press button──▶ checking ──ok──▶ result shown (editable) ──copy──▶ clipboard
                          │
                          └─empty / no_arabic / too_long──▶ message shown (input unchanged)
```
