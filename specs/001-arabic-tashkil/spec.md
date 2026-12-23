# Feature Specification: Add Tashkil to Arabic Text

**Feature Branch**: `001-tashkil`

**Created**: 2026-12-22

**Status**: Draft

**Input**: User description: "Add tashkil to Arabic text. This is for Arabic learners who can read the letters but don't know the short vowels. They paste Arabic text, press a button, and see the same text with vowels added. They can correct any vowel by hand and copy the result. If the box is empty or has no Arabic in it, display a short message on how to get started. If the text already has some vowels, keep them. It accepts up to 2,000 characters. If the text is longer, it says so and does not cut anything off silently. Audio, translation and reading text from images are not part of this feature"

## Clarifications

### Session 2026-12-22

- Q: Should the user's text be processed entirely on their own computer, or can it be sent to an
  online service? → A: Entirely local; works offline and text never leaves the machine.
- Q: Should the vowelled result replace the input text, or appear in a separate box? → A: Separate
  box; the original stays as typed and the editable result appears in its own box.
- Q: Which sentences should be used to measure the accuracy target? → A: Both. The main measure is
  the test split of a public Modern Standard Arabic vowelled corpus (which one is chosen in the
  plan). A second check uses about 30 learner-level sentences with vowels taken from a trusted
  source.
- Q: What language should the app's buttons and messages be in? → A: English and Arabic side by
  side.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Add vowels to pasted text (Priority: P1)

A learner who can read Arabic letters but not the short vowels pastes a piece of Arabic text into the
input box and presses the button. The same text appears with tashkil added, so they can read it with
the correct pronunciation.

**Why this priority**: This is the core value of the feature. Without it nothing else matters.

**Independent Test**: Paste an unvowelled Arabic sentence, press the button, and check that the
result shows the same letters in the same order with vowel marks added.

**Acceptance Scenarios**:

1. **Given** the input box contains unvowelled Arabic text, **When** the user presses the button,
   **Then** a separate result box shows the same text with tashkil added to the Arabic letters, and
   the input box still shows the original text.
2. **Given** the input contains Arabic mixed with numbers, punctuation or Latin words, **When** the
   user presses the button, **Then** the non-Arabic parts appear unchanged and in the same place.
3. **Given** the input already has some vowel marks, **When** the user presses the button, **Then**
   every mark the user supplied is still there, unchanged. A letter with a typed vowel, sukun or
   tanween is left exactly as typed. A letter with only a typed shadda keeps it and gains a vowel.
   Letters the user left bare may gain marks.

---

### User Story 2 - Correct vowels and copy the result (Priority: P2)

The learner spots a vowel they believe is wrong, corrects it by hand in the result, and copies the
final text to use elsewhere (notes, a message, a study document).

**Why this priority**: Automatic tashkil is never perfect. Learners and teachers need to fix
mistakes and take the text with them; this makes the output usable.

**Independent Test**: Produce a vowelled result, change one vowel by hand, press copy, paste into
another application, and check the pasted text includes the correction.

**Acceptance Scenarios**:

1. **Given** a vowelled result is shown, **When** the user changes, adds or removes any vowel mark,
   **Then** the result shows the edit immediately.
2. **Given** the user has edited the result, **When** they press copy, **Then** the clipboard holds
   the edited text exactly as shown, including all marks.
3. **Given** the user has edited the result, **When** they paste it into the input box and run
   tashkil again, **Then** their manual marks are kept (as in Story 1, Scenario 3).

---

### User Story 3 - Helpful messages for empty, non-Arabic or too-long input (Priority: P3)

A first-time user presses the button with nothing in the box, or with text in another language, or
pastes a very long passage. Instead of a confusing result, they see a short, clear message telling
them what to do.

**Why this priority**: Prevents confusion and silent data loss, but the feature is still useful
without it for well-formed input.

**Independent Test**: Press the button with (a) an empty box, (b) only English text, (c) 2,001
characters of Arabic, and check that each shows the right message and nothing is lost.

**Acceptance Scenarios**:

1. **Given** the input box is empty or contains only whitespace, **When** the user presses the
   button, **Then** a short getting-started message explains how to paste Arabic text and press the
   button.
2. **Given** the input contains no Arabic letters, **When** the user presses the button, **Then**
   the same getting-started message is shown and no result is produced.
3. **Given** the input is longer than 2,000 characters, **When** the user presses the button,
   **Then** a message states the limit and the current length, the text is not processed, and the
   input box still holds the full original text.

---

### Edge Cases

- Input is exactly 2,000 characters: it is accepted and processed.
- Input is fully vowelled already: every mark the user typed is kept; letters left bare on purpose
  (for example, long vowels) may still gain marks, so the result is not guaranteed to be identical.
- Input contains only a single Arabic word or letter: it is processed normally.
- Input contains line breaks or multiple paragraphs: line breaks and spacing are kept as they were.
- Input contains tatweel (ـ), Arabic-Indic digits or Quranic marks: they are kept unchanged.
- Input contains Persian or Urdu letters outside standard Arabic: they are kept unchanged and not
  vowelled.
- User presses the button again without changing anything: the same result is shown.
- Tashkil cannot be produced for a word: the word is shown as it was input, never dropped or altered.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Users MUST be able to paste or type Arabic text into an input box.
- **FR-002**: System MUST add tashkil to the Arabic letters of the input when the user presses the
  button, using the full set of marks: fatha, damma, kasra, sukun, shadda and the three tanween.
- **FR-003**: System MUST keep the base letters, word order, spacing, line breaks and all non-Arabic
  characters exactly as input; only vowel marks may be added.
- **FR-004**: System MUST keep every vowel mark already present in the input unchanged.
- **FR-013**: System MUST show the vowelled result in a separate result box. The input box MUST keep
  the original text exactly as the user entered it.
- **FR-014**: Every button label and message (including the getting-started and too-long messages)
  MUST be shown in both English and Arabic, side by side. Arabic text MUST display right-to-left.
- **FR-005**: Users MUST be able to edit the result by hand, including changing, adding or removing
  any vowel mark.
- **FR-006**: Users MUST be able to copy the result, as currently shown including edits, with one
  action.
- **FR-007**: System MUST show a short getting-started message, and produce no result, when the input
  is empty, whitespace-only, or contains no Arabic letters.
- **FR-008**: System MUST accept input of up to 2,000 characters, counting every character as entered
  (letters, existing marks, spaces, punctuation and line breaks).
- **FR-009**: When input exceeds 2,000 characters, System MUST tell the user the limit and the current
  length, MUST NOT process or shorten the text, and MUST leave the full input in the box.
- **FR-010**: System MUST NOT store or keep the user's text after the session.
- **FR-012**: System MUST add tashkil entirely on the user's own machine. It MUST work with no
  internet connection, and the user's text MUST NOT be sent to any outside service.
- **FR-011**: Audio playback, translation and reading text from images are out of scope and MUST NOT
  be part of this feature.

### Key Entities

- **Input text**: The text the user pastes or types; up to 2,000 characters; may contain Arabic
  letters, some vowel marks, and other characters.
- **Vowelled result**: The input text with tashkil added; editable by the user; what gets copied.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A typical single sentence (up to about 20 words) shows its vowelled result in under
  2 seconds on a typical laptop without special hardware.
- **SC-002**: Input of the full 2,000 characters shows its result in under 15 seconds on the same
  kind of laptop.
- **SC-003**: On a public, fully vowelled Modern Standard Arabic test set (chosen in the plan), at least 90% of Arabic letters receive the correct vowel mark. Accuracy is reported twice:
  once counting case endings (the mark on the last letter of each word) and once ignoring them. The
  90% target applies to the figure that counts case endings. A second public MSA test set is
  reported alongside in the same two forms, as a check against training overlap; it is not a
  separate target.
- **SC-007**: Accuracy on a learner set of about 30 sentences (self-written or openly licensed,
  with vowels checked by a teacher) is reported alongside SC-003 in the same two forms (with and without case endings).
- **SC-004**: In 100% of test cases, the base letters, non-Arabic characters and user-supplied vowel
  marks in the result match the input exactly.
- **SC-005**: In 100% of test cases with input over 2,000 characters, no text is lost or shortened.
- **SC-006**: A first-time user can go from opening the app to copying a vowelled sentence in under
  1 minute without instructions beyond the on-screen messages.

## Assumptions

- Target users are learners of Modern Standard Arabic and Classical Arabic; dialectal Arabic is not
  a target, though it is processed on a best-effort basis.
- Tashkil includes case endings (i'rab) on the last letter of words, because learners need them to
  read aloud correctly.
- Hand correction is done by editing the result text directly; a dedicated per-letter vowel picker
  is not required for this feature.
- Over-length input is rejected with a message rather than partially processed, so nothing is ever
  cut off.
- The 90% accuracy target (SC-003) is fixed. If no model reaches it, the best model is used and its
  measured score is reported as a miss; the target is not lowered.
- An internet connection is needed once, on first start, to download the model file. After that the
  app works fully offline (FR-012); the user's text is never sent anywhere.
- One user uses the app at a time on their own machine; no accounts or sign-in are needed.
