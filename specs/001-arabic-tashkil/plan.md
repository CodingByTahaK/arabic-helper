# Implementation Plan: Add Tashkil to Arabic Text

**Branch**: `001-tashkil` | **Date**: 2026-12-22 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Learners paste Arabic text and get the same text back with tashkil in a separate, editable box that
they can copy. The app is one small local web app: a FastAPI server serves one plain HTML/CSS/JS
page and a single JSON endpoint. A small diacritization model runs locally through `onnxruntime`
on the CPU. The model is not chosen yet: [research.md](./research.md) shortlists candidates, and an
early task benchmarks them once the maintainer has written the scoring script. User-typed marks are
kept by stripping marks before the model runs and merging the user's marks back afterwards.

## Technical Context

**Language/Version**: Python 3.11+, managed with `uv`

**Primary Dependencies**: FastAPI, uvicorn, onnxruntime, numpy (dev: pytest, httpx2). Each one is
justified in [research.md](./research.md#3-dependencies)

**Storage**: None. No database and no user text saved. The model file is cached in a git-ignored
`models/` folder

**Testing**: pytest (unit, API integration, speed check) plus a separate accuracy script

**Target Platform**: Any desktop OS with Python 3.11+ (Linux, macOS, Windows), CPU only; uses a GPU
if onnxruntime reports one

**Project Type**: Single small web app served locally (server + one static page)

**Performance Goals**: One sentence (up to about 20 words) in under 2 s on a typical laptop CPU;
2,000 characters in under 15 s (SC-001, SC-002)

**Constraints**: Fully offline after the one-time model download; user text never leaves the
machine; input of up to 2,000 characters, never trimmed

**Scale/Scope**: One user on their own machine; one page, one endpoint

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| # | Principle | Status | How the plan meets it |
|---|-----------|--------|-----------------------|
| I | Hardware agnostic | Pass | onnxruntime CPU by default, GPU provider only if available; paths built from the project root or an env variable, never hard-coded |
| II | Lightweight | Pass | One app, no database, no frontend framework; model chosen by "smallest that is accurate enough" rule; 2 s sentence target is a tested gate |
| III | Few dependencies | Pass | Four runtime dependencies, each justified in research.md; benchmark-only packages kept in a separate optional group |
| IV | Editable output | Pass | Result box is a plain editable text area; copy uses what is shown |
| V | Secrets in .env | Pass | No secrets needed; optional settings (port, model folder) read from `.env`, which is git-ignored; `.env.example` committed |
| VI | Tested core | Pass | Unit tests for input checks, mark merging and the accuracy metric; API and speed tests |
| VII | One-command start | Pass | `uv run arabic-helper` installs dependencies, downloads the model on first run and starts the app |
| VIII | Maintainer writes the core | Pass | Core modules listed below are written by the maintainer; AI writes wiring, page, download and README |

**Core logic written by the maintainer** (constitution VIII):
- `src/arabic_helper/text.py`: input checks (empty, no Arabic, length), mark stripping and merging
- `scripts/score.py`: accuracy metric, with and without case endings

**Boilerplate AI may write**: `app.py` (FastAPI wiring), `model.py` (runtime wrapper for the
chosen model), `download.py`, `__main__.py`, the static page, `scripts/score_cli.py` (command-line
wrapper around `score.py`), the dataset downloader, the candidate wrappers, the benchmark runner,
README.

**Post-design re-check**: Pass. The Phase 1 design adds no dependencies, storage or services beyond
those above.

## Project Structure

### Documentation (this feature)

```text
specs/001-arabic-tashkil/
├── plan.md              # This file
├── research.md          # Phase 0: shortlists, test sets, dependencies, design decisions
├── data-model.md        # Phase 1: entities and merge rules
├── quickstart.md        # Phase 1: how to run and check the feature
├── contracts/
│   ├── http-api.md      # POST /api/tashkil
│   └── ui.md            # Page elements and behaviour
└── tasks.md             # Phase 2 (/speckit-tasks, not created here)
```

### Source Code (repository root)

```text
pyproject.toml               # uv project; script entry: arabic-helper
.env.example                 # optional settings (port, model folder); no secrets
src/arabic_helper/
├── __main__.py              # start command: ensure model, start uvicorn
├── app.py                   # FastAPI app: GET / and POST /api/tashkil
├── text.py                  # MAINTAINER: input checks, strip and merge marks
├── model.py                 # load the chosen ONNX model, predict marks for bare text
├── download.py              # one-time model download into models/
└── static/
    ├── index.html
    ├── app.js
    └── style.css
scripts/
├── score.py                 # MAINTAINER: accuracy with and without case endings
├── score_cli.py             # command-line wrapper: score.py on reference vs predicted files
├── datasets.py              # downloads the CATT test file once into data/cache/
├── candidates/              # one diacritize() wrapper per shortlisted model
│   ├── ichkil.py
│   ├── catt.py
│   ├── libtashkeel.py
│   └── mishkal.py
└── benchmark.py             # runs shortlisted models on all test sets, times them, flags overlap
data/
├── learner_set.tsv          # ~30 sentences with source and licence per row
├── wikinews/                # WikiNewsTruth.txt + SOURCE.md (URL, commit, permission)
└── cache/                   # git-ignored; CATT test file, downloaded once and reused
models/                      # git-ignored model cache
tests/
├── unit/                    # text.py, score.py, benchmark rules, download checksum
├── integration/             # API via FastAPI TestClient
└── perf/                    # one-sentence speed check
```

**Structure Decision**: Single project with a `src/` package. The "frontend" is three static files
served by FastAPI, so there is no separate frontend project or build step.

## Complexity Tracking

No constitution violations; nothing to justify.
