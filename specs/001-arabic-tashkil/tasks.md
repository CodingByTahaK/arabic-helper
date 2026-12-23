---

description: "Task list for the tashkil feature"
---

# Tasks: Add Tashkil to Arabic Text

**Input**: Design documents from `/specs/001-arabic-tashkil/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: Requested. For every MAINTAINER task, an AI task first writes failing tests that pin
down the behaviour; the maintainer then makes them pass. Constitution VI also requires tests for
core functions.

**Organization**: Phases 1–2 build the scoring script and run the benchmark, so the model is chosen
before any web page is written. Phases 3–5 follow the user stories in priority order.

## Format: `[ID] [P?] [Story?] [OWNER] Description`

- **[P]**: Can run in parallel (different files, no dependencies on unfinished tasks)
- **[Story]**: User story from spec.md (US1, US2, US3)
- **[OWNER]**:
  - **[MAINTAINER]**: core logic the maintainer writes (constitution VIII). These tasks give
    **hints, not solutions**. AI may explain and review but does not write this code.
  - **[AI]**: boilerplate, tests and wiring that AI writes and the maintainer reviews.
- Field references such as `data-model.md InputText.length` point to the canonical rule; it is not
  repeated here.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project skeleton that every later task builds on

- [X] T001 [AI] Create `pyproject.toml` for a `uv` project named `arabic-helper` (Python ≥3.11, `src/` layout, package `arabic_helper`, script entry `arabic-helper = "arabic_helper.__main__:main"`). Runtime deps: fastapi, uvicorn, onnxruntime, numpy. Dev group: pytest, httpx. Empty optional `benchmark` group to fill in T014. Justify each dep in a comment that links research.md §3
- [X] T002 [AI] Create the folder layout from plan.md "Source Code" with empty `__init__.py` files: `src/arabic_helper/`, `src/arabic_helper/static/`, `scripts/`, `data/`, `tests/unit/`, `tests/integration/`, `tests/perf/`
- [X] T003 [P] [AI] Create `.gitignore` with `.env`, `models/`, `data/cache/`, `.venv/`, `__pycache__/`, `.pytest_cache/`
- [X] T004 [P] [AI] Create `.env.example` with `ARABIC_HELPER_PORT=8000` and `ARABIC_HELPER_MODEL_DIR=models` (both optional, no secrets), plus a short comment that `.env` is never committed (constitution V)
- [X] T005 [P] [AI] Create `tests/conftest.py` with shared fixtures: a few short Arabic sentences (bare and fully vowelled) and a helper that builds a string of exactly N Arabic characters

**Checkpoint**: `uv run pytest` runs and collects zero tests without error

---

## Phase 2: Foundational (scoring, benchmark, model choice)

**Purpose**: Write the scoring script, benchmark the shortlist and choose the model. Every user
story needs the chosen model.

**⚠️ CRITICAL**: No user story work can begin until T020 (model chosen) and T022 (model wrapper)
are done.

### Splitting letters and marks (shared by scoring and merging)

- [X] T006 [AI] Write failing tests in `tests/unit/test_split.py` for `split_letters(text) -> list[Letter]` and `join_letters(letters) -> str` in `src/arabic_helper/text.py`. Cases: bare word; fully vowelled word; shadda + fatha on one letter (input in either order); Latin, digits, punctuation, spaces and line breaks pass through as `Letter`s with no marks; tatweel and Quranic marks are kept unchanged (`data-model.md Letter.char`, `Letter.user_marks`); Persian and Urdu letters outside the Arabic range (for example, پ, گ, ڈ) are non-Arabic `Letter`s; a mark at the very start of the string with no base letter; round trip `join_letters(split_letters(s)) == s` up to mark order
- [X] T007 [MAINTAINER] Implement `split_letters` and `join_letters` (plus a small `Letter` dataclass with `data-model.md Letter.char` and `Letter.user_marks`) in `src/arabic_helper/text.py` so T006 passes. Hints:
  - `unicodedata.combining(c)` is non-zero for combining marks, but only the eight marks listed in data-model.md are "handled"; other combining marks must still stay attached to their letter.
  - Unicode puts shadda *after* fatha/damma/kasra in canonical order (`unicodedata.normalize("NFC", …)`); decide whether marks are kept as typed or normalised, and make the round-trip test agree.
  - Decide what a leading mark with no base letter attaches to; the test from T006 records your choice.

### Scoring script

- [X] T008 [AI] Write failing tests in `tests/unit/test_score.py` for `letter_accuracy(reference: str, predicted: str, case_endings: bool) -> float` in `scripts/score.py`. Cases: identical text → 1.0; one wrong vowel in a 10-letter text → 0.9; "no mark" vs "no mark" counts as correct; wrong mark only on a word's last letter → lower with case endings, 1.0 without; spaces, punctuation and digits are not scored; a word followed by punctuation (`كتاب،`) still has its last Arabic letter found; reference and predicted with different bare letters → raises a clear error naming the first mismatch. Definition: research.md §2 "Accuracy definition"
- [X] T009 [MAINTAINER] Implement `letter_accuracy` in `scripts/score.py`, using `split_letters` from T007, so T008 passes. Hints:
  - Compare the *set* of handled marks per letter so mark order cannot cause false errors.
  - "Last Arabic letter of a word": think about which letter ends the word when punctuation, tatweel or a non-Arabic character follows it.
  - Check that the bare letters match before scoring; a silent misalignment would make every later number wrong.
- [X] T010 [AI] Create `scripts/score_cli.py`: `score_cli.py --reference FILE --predicted FILE` imports `letter_accuracy` from `scripts/score.py` and prints accuracy with and without case endings, scoring line by line and totalling over all letters. No new logic beyond calling `letter_accuracy`; `scripts/score.py` itself is not edited by AI

### Test sets

- [X] T011 [P] [AI] Commit `data/wikinews/WikiNewsTruth.txt` from https://github.com/kdarwish/Farasa (pin the commit hash) with `data/wikinews/SOURCE.md` giving the URL, commit, date fetched, and the README's "Feel free to copy and distribute" permission (research.md §2)
- [X] T012 [P] [AI] Create `scripts/datasets.py` with `catt_test_file() -> Path`: downloads `benchmarking/all_models_CATT_data/CATT_data_gt.txt` from a pinned commit of https://github.com/abjadai/catt into `data/cache/` once, checks a hard-coded SHA-256, and returns the cached path on later calls. Never committed (research.md §2 "Licence")
- [ ] T013 [P] [MAINTAINER] Write about 30 learner-level, fully vowelled sentences in `data/learner_set.tsv` with columns `sentence`, `source`, `licence`. Hints: only self-written (licence your choice, e.g. CC0) or openly licensed sentences, no textbook copies; have a teacher check the vowels and note `teacher-checked` in `source`; cover common verbs, idafa, definite and indefinite case endings, and one or two shadda-only cases

### Benchmark

- [X] T014 [AI] Add the benchmark-only packages to the optional `benchmark` group in `pyproject.toml` (ichkil for loading its model; mishkal; anything needed to fetch CATT and libtashkeel ONNX files), with a one-line reason each. None of these become runtime deps
- [X] T015 [P] [AI] Create `scripts/candidates/ichkil.py` exposing `diacritize(bare_lines: list[str]) -> list[str]` using ichkil's ONNX model
- [X] T016 [P] [AI] Create `scripts/candidates/catt.py` with the same interface, loading CATT's encoder-only ONNX files (`eo_model_onnx.zip`, release v2) with plain `onnxruntime`, not `onnxruntime-gpu`, and porting its pre- and post-processing from the CATT repo
- [X] T017 [P] [AI] Create `scripts/candidates/libtashkeel.py` with the same interface, loading `crates/core/data/ort/model.onnx` from https://github.com/mush42/libtashkeel (pinned commit) and porting its input encoding and output decoding from the Rust source
- [X] T018 [P] [AI] Create `scripts/candidates/mishkal.py` with the same interface (baseline only; GPL-3.0, never imported by `src/`)
- [X] T043 [AI] Write failing tests in `tests/unit/test_benchmark_rules.py` for pure functions in `scripts/benchmark.py`: `rank(results)` (plain average of WikiNews and CATT with case endings; flags do not change order); `overlap_flags(results)` (gap more than 3 points above the median gap flags WikiNews overlap, the reverse flags CATT overlap, exactly 3 points does not flag); `select(results)` (drops models at 2 s or more, picks the smallest that reaches 90% on WikiNews, otherwise the top-ranked within the speed limit, marked as a miss). Rules: research.md §1 "Selection rule", "Ranking" and §2 "Training-overlap flag"
- [X] T019 [AI] Create `scripts/benchmark.py`. For each candidate it strips marks from each test set (WikiNews, CATT via `catt_test_file()`, learner set), runs `diacritize`, and scores with `letter_accuracy` in both forms. It times one typical sentence (median of 10 runs on CPU) and records the model file size. Then it applies research.md §1 "Selection rule" and "Ranking" (plain average of WikiNews and CATT with case endings) and the §2 overlap-flag rule (gap more than 3 points above the median gap). Output: a Markdown table on stdout, with flags shown but never changing the rank. Put the rules in pure functions `rank`, `overlap_flags` and `select` so T043 passes
- [X] T020 [MAINTAINER] Run `uv sync --group benchmark && uv run python scripts/benchmark.py`, paste the table into `specs/001-arabic-tashkil/research.md` under a new "Benchmark results" heading, and record the chosen model with one paragraph of reasoning. Hints: check the learner-set column for obvious failures before trusting the averages; if no model reaches 90% on WikiNews, record the miss against SC-003 and do not lower the target

### Runtime model for the app

- [X] T021 [AI] Create `src/arabic_helper/download.py` with `ensure_model() -> Path`: if the chosen model file is missing from `ARABIC_HELPER_MODEL_DIR` (default `models/` under the project root, read from the environment or `.env`), download it from its pinned URL, check SHA-256, and return the path. No other network calls anywhere in `src/`
- [X] T044 [P] [AI] Write `tests/unit/test_download.py` for `ensure_model()` with the download function patched (no network): a cached file with the right SHA-256 is reused without downloading; a missing file is downloaded and checked; a download with the wrong SHA-256 raises a clear error and leaves no file behind
- [X] T022 [AI] Create `src/arabic_helper/model.py` with `predict(bare_text: str) -> str` for the chosen model: load it once with `onnxruntime`, using `CUDAExecutionProvider` only if it is in `onnxruntime.get_available_providers()` and CPU otherwise. Split long text into chunks the model can take and rejoin with the original whitespace. If a chunk's output letters differ from its input letters, return that chunk unchanged (research.md §4). Reuse the matching `scripts/candidates/` code, moved here without benchmark-only imports
- [X] T023 [P] [AI] Write `tests/unit/test_model.py`: `predict` returns the same bare letters as its input for the conftest sentences, returns text with whitespace and line breaks intact, and returns the same output when called twice on the same input (spec edge case "presses the button again")

**Checkpoint**: Model chosen and recorded; `predict()` works offline once the model is cached

---

## Phase 3: User Story 1 - Add vowels to pasted text (Priority: P1) 🎯 MVP

**Goal**: Paste Arabic, press the button, see the vowelled text in a separate box with the user's
own marks kept.

**Independent Test**: Paste `ذهب الولد إلى المدرسة`, press Add vowels: the result box shows the
same letters with vowels and the input box is unchanged; a fatha typed on ذ is still there.

### Tests for User Story 1 (write first, must fail)

- [X] T024 [US1] [AI] Write failing tests in `tests/unit/test_merge.py` for `merge_marks(user: list[Letter], model: list[Letter]) -> list[Letter]` in `src/arabic_helper/text.py`, one test per row of the merge-rule table in `data-model.md` (`Letter.user_marks` in both the user's and the model's lists). Also: the user's tanween is kept over the model's vowel; the user's sukun is kept; a letter with a typed vowel but no shadda, where the model predicts shadda + vowel, is left exactly as typed (no shadda added); a shadda-only letter whose model output also has a shadda gets exactly one shadda; in fully vowelled input with a bare long-vowel letter, every typed mark is kept and the bare letter may gain the model's mark (do not assert the result equals the input); Persian and Urdu letters (پ, گ) are unchanged and get no marks; non-Arabic letters unchanged; result letters equal input letters (`VowelledResult.text`)
- [X] T025 [P] [US1] [AI] Write failing tests in `tests/integration/test_api_ok.py` using FastAPI `TestClient` with `model.predict` patched to a fake that adds fatha to every bare Arabic letter. Check `POST /api/tashkil` returns `{"status": "ok", "result": …}` per contracts/http-api.md "Guarantees": same base letters and whitespace, user vowels kept, `Hello 123 مرحبا!` keeps its Latin, digits and `!`

### Implementation for User Story 1

- [X] T026 [US1] [MAINTAINER] Implement `merge_marks` in `src/arabic_helper/text.py` so T024 passes, following the merge-rule table for `data-model.md Letter.user_marks` (in both the user's and the model's lists). Hints:
  - Treat shadda separately from the "vowel class" (fatha, damma, kasra, sukun and the three tanween); the rules only make sense once you split them.
  - Ask "did the user type anything from the vowel class on this letter?" first; the shadda-only case follows from that.
  - Output marks in one consistent order so `join_letters` gives a stable string.
- [X] T027 [US1] [AI] Create `src/arabic_helper/app.py`: a FastAPI app with `POST /api/tashkil` (request `{"text": str}`). On the ok path: `split_letters` → strip marks → `model.predict` → `split_letters` → `merge_marks` → `join_letters`, returning `data-model.md VowelledResult.text` as `result`. Serve `static/` at `/static` and `index.html` at `/`. Bind to `127.0.0.1` only. Never log or store request bodies or results (FR-010); uvicorn's access log shows only the path. Makes T025 pass
- [X] T028 [US1] [AI] Create `src/arabic_helper/__main__.py` with `main()`: read port from the environment or `.env` (default 8000), call `ensure_model()`, start uvicorn on `127.0.0.1`, and print the URL. This is the one start command `uv run arabic-helper` (constitution VII)
- [X] T029 [P] [US1] [AI] Create `src/arabic_helper/static/index.html`, `style.css` and `app.js` per contracts/ui.md: input box (`dir="rtl"`), Add vowels button, separate result box (`dir="rtl"`), bilingual labels, larger Arabic font, no external fonts, scripts or styles. `app.js` posts the input, shows `result` in the result box, and disables the button while waiting
- [X] T030 [P] [US1] [AI] Write `tests/perf/test_speed.py` using the real model (skipped with a clear message if the model is not cached): one ~20-word sentence through `POST /api/tashkil` takes under 2 s (SC-001); 2,000 Arabic characters take under 15 s (SC-002)

**Checkpoint**: `uv run arabic-helper`, paste text, get vowels. US1 is usable on its own

---

## Phase 4: User Story 2 - Correct vowels and copy the result (Priority: P2)

**Goal**: Edit any vowel in the result and copy exactly what is shown.

**Independent Test**: Produce a result, change one vowel, press Copy, paste elsewhere: the edit is
there. Paste the edited text back in and run again: the manual marks are kept.

### Tests for User Story 2

- [ ] T031 [P] [US2] [AI] Write `tests/integration/test_api_rerun.py`: take a result, change some vowels and remove others, send it back to `POST /api/tashkil`, and check that every changed vowel is kept (Story 2, Scenario 3; uses T026)

### Implementation for User Story 2

- [ ] T032 [US2] [AI] In `src/arabic_helper/static/` make the result box a plain editable `<textarea>` and add a Copy button («نسخ» / "Copy") that copies the box's current value via `navigator.clipboard.writeText`, with a `document.execCommand("copy")` fallback, and shows "Copied" / «تم النسخ» briefly (contracts/ui.md)
- [ ] T033 [US2] [AI] Add the one-line limitation note under the result box in `src/arabic_helper/static/index.html`, in English and Arabic: the model does not see marks you typed, so other vowels in the word may not fit them (research.md §4)

**Checkpoint**: US1 and US2 both work; edits survive copy and re-run

---

## Phase 5: User Story 3 - Helpful messages for empty, non-Arabic or too-long input (Priority: P3)

**Goal**: Empty, non-Arabic and over-length input get a clear bilingual message, and nothing is lost.

**Independent Test**: Press the button with an empty box, then with English only, then with 2,001
Arabic characters. Each shows the right message and the input is untouched.

### Tests for User Story 3 (write first, must fail)

- [ ] T034 [US3] [AI] Write failing tests in `tests/unit/test_check.py` for `check_input(text: str) -> str` in `src/arabic_helper/text.py`, which returns `"empty"`, `"too_long"`, `"no_arabic"` or `"ok"` following the check order in `data-model.md` (`InputText.text`, `InputText.length`, `InputText.has_arabic`). Cases: `""`; spaces, tabs and newlines only; English only; digits and punctuation only; tatweel only (`no_arabic`); marks only with no letters (`no_arabic`); exactly 2,000 characters (`ok`); 2,001 characters (`too_long`); 2,001 characters of English (`too_long`, not `no_arabic`); a vowelled sentence where marks push the count over 2,000 (`too_long`)
- [ ] T035 [P] [US3] [AI] Write failing tests in `tests/integration/test_api_messages.py` for the `empty`, `no_arabic` and `too_long` responses in contracts/http-api.md: `status`; non-empty `message.en` and `message.ar` (`data-model.md Message.en`, `Message.ar`); `length` and `limit` only on `too_long` (`Message.length`, `Message.limit`); the model is not called for any of them (assert the patched `predict` was never called)

### Implementation for User Story 3

- [ ] T036 [US3] [MAINTAINER] Implement `check_input` in `src/arabic_helper/text.py` so T034 passes, using `data-model.md InputText.text`, `InputText.length` and `InputText.has_arabic` and the check order there. Hints:
  - The order of checks is part of the spec; the "2,001 characters of English" test only passes in one order.
  - `str.strip()` handles the whitespace-only case, but the length check must use the original, unstripped text.
  - Write `has_arabic` from the letter range in data-model.md; watch for the one character inside that range that is not a letter.
- [ ] T037 [US3] [AI] In `src/arabic_helper/app.py`, call `check_input` first and return the bilingual `empty`, `no_arabic` or `too_long` response from contracts/http-api.md without calling the model, with fields `data-model.md Message.status`, `Message.en`, `Message.ar`, and `Message.length` and `Message.limit` on `too_long` only. Makes T035 pass
- [ ] T038 [US3] [AI] In `src/arabic_helper/static/app.js` and `index.html`, add the message area and a live `n / 2,000` counter that turns highlighted when over the limit. Count characters with `[...text].length` so the page and server agree (`data-model.md InputText.length`). Show server messages; never change the input box or clear the result on a message (contracts/ui.md "Behaviour")

**Checkpoint**: All three stories work independently

---

## Phase 6: Polish & Cross-Cutting Concerns

- [ ] T039 [P] [AI] Write `tests/integration/test_offline.py`: with the model cached, block outbound sockets (monkeypatch `socket.socket.connect` to raise for non-loopback addresses) and check that `POST /api/tashkil` still succeeds (FR-012)
- [ ] T040 [P] [AI] Write `README.md`: what it does; requirements (Python 3.11+, uv, no GPU); the one command `uv run arabic-helper`; first run needs internet once for the model; optional `.env` settings; how to run tests, `scripts/score_cli.py` and `scripts/benchmark.py`; the limitation from research.md §4; data sources and licences (WikiNews committed with permission; CATT set downloaded, not committed; learner set licences)
- [ ] T041 [AI] Run `uv run pytest` and the automated checks in quickstart.md and fix any failures in AI-owned files; report failures in MAINTAINER files to the maintainer instead of fixing them
- [ ] T042 [MAINTAINER] Do the 10 manual checks in quickstart.md on a fresh clone, including check 10 (offline). Also time one person who has not used the app going from opening the page to copying a vowelled sentence, using only the on-screen text; it must take under 1 minute (SC-006). Note any failures in `specs/001-arabic-tashkil/research.md` under "Benchmark results" or as new tasks

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: no dependencies
- **Foundational (Phase 2)**: needs Setup. Internal order: T006 → T007 → T008 → T009 → T010; the
  test sets (T011–T013) and candidates (T014–T018) can run alongside; T043 (tests) comes before T019;
  T019 needs T010–T018 and T043; T020 needs T019; T021–T023 and T044 need T020
- **US1 (Phase 3)**: needs Phase 2 (chosen model and `predict`)
- **US2 (Phase 4)**: needs US1's page and endpoint (T027, T029)
- **US3 (Phase 5)**: needs US1's endpoint and page (T027, T029); independent of US2
- **Polish (Phase 6)**: needs the stories you want to ship

### Within each story

- AI test task first; it must fail
- The MAINTAINER implementation makes it pass
- AI wiring (endpoint, page) after the logic it calls

### Parallel Opportunities

- Setup: T003, T004 and T005 together
- Foundational: T011, T012 and T013 together; T015–T018 and T043 together once T014 is done; T044
  alongside T022
- US1: T025, T029 and T030 alongside T024 and T026
- US3: T035 alongside T034
- Polish: T039 and T040 together
- US2 and US3 can proceed in parallel after US1

---

## Parallel Example: Phase 2 benchmark candidates

```bash
Task: "Create scripts/candidates/ichkil.py exposing diacritize(bare_lines)"
Task: "Create scripts/candidates/catt.py with the same interface (plain onnxruntime)"
Task: "Create scripts/candidates/libtashkeel.py with the same interface"
Task: "Create scripts/candidates/mishkal.py with the same interface (baseline only)"
```

## Parallel Example: User Story 1

```bash
# While the maintainer works on merge_marks (T026):
Task: "Integration tests for POST /api/tashkil ok path in tests/integration/test_api_ok.py"
Task: "Page per contracts/ui.md in src/arabic_helper/static/"
Task: "Speed tests in tests/perf/test_speed.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Phase 1: Setup
2. Phase 2: scoring script → benchmark → model chosen (the gate before any web page)
3. Phase 3: User Story 1
4. **Stop and check**: Story 1 independent test and the speed test
5. Use it

### Incremental Delivery

1. Setup + Foundational → model chosen, `predict()` works
2. US1 → MVP
3. US2 → edit and copy
4. US3 → friendly messages
5. Polish → README, offline test, quickstart run

---

## Notes

- MAINTAINER tasks: AI may explain concepts, point to docs and review the maintainer's code, but
  does not write the implementation (constitution VIII)
- Commit after each task or logical group
- Stop at any checkpoint to check the story on its own
