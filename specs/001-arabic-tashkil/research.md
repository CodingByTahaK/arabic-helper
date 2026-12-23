# Research: Add Tashkil to Arabic Text

This file only shortlists models and settles design decisions. It does not benchmark anything. The
benchmark is an early task in `tasks.md`, run after the maintainer writes `scripts/score.py`.

## 1. Model shortlist

Each candidate is benchmarked on the same test sets with the same scoring script. Licences, sizes
and formats below were checked on 2026-12-22 against PyPI, GitHub and Hugging Face. Accuracy
figures quoted here are the authors' own claims; only our benchmark counts.

| Model | Licence | Format | Model size | Notes |
|-------|---------|--------|------------|-------|
| ichkil 1.1.0 | MIT | ONNX (opset 17, fp32) | 22.3 MB (`model.onnx`, 5.6M parameters) | Python package is 15 KB; it downloads the model from Hugging Face |
| CATT (encoder-only) | Apache-2.0 | ONNX (export of PyTorch model) | 72 MB zip (`eo_model_onnx.zip`); encoder-decoder is 86 MB | Package `catt-tashkeel` 1.0.2 |
| libtashkeel | MIT (GitHub; its Python crate says MIT/Apache-2.0) | ONNX | 4.8 MB (`crates/core/data/ort/model.onnx`) | Not on PyPI; Python bindings need a Rust build, so we would load the ONNX file directly |
| Mishkal 0.4.1 | GPL-3.0 | Rule- and dictionary-based Python (no model file) | 0.8 MB wheel plus about 12 Arabic-NLP packages | Baseline only |

- **ichkil** ([PyPI](https://pypi.org/project/ichkil/),
  [GitHub](https://github.com/Ichkil/ichkil-python),
  [model card](https://huggingface.co/ichkil/ichkil)). The maintainer's notes were partly right:
  MIT and ONNX are confirmed, but the model is **22.3 MB, not about 5 MB**. The 15 KB package
  download may be where the smaller figure came from. The package requires `onnxruntime` and
  `huggingface-hub`. The model card claims 2.14% DER on WikiNews (MSA) and 1.48% without case
  endings. Caution: its training data includes news and MSA corpora, and the card does not say
  whether WikiNews was excluded, so its WikiNews score may be inflated. The model was exported on
  2026-11-07, so it is new.
- **CATT** ([GitHub](https://github.com/abjadai/catt),
  [PyPI](https://pypi.org/project/catt-tashkeel/),
  [releases](https://github.com/abjadai/catt/releases/tag/v2)). **Apache-2.0 confirmed**; the
  README notes the repository changed from CC-BY-NC to Apache-2.0. The `catt-tashkeel` package
  requires `onnxruntime-gpu`, which conflicts with constitution I (CPU must be enough; there are no
  macOS wheels). So we would load the ONNX files with plain `onnxruntime` and not install the
  package. It is the largest candidate.
- **libtashkeel** ([GitHub](https://github.com/mush42/libtashkeel)). Its README says the models are
  trained mainly on MSA data, from [Hareef](https://github.com/mush42/hareef). It is the smallest
  candidate. It has an optional "taskeen" mode that uses sukun for a case ending when the model is
  unsure. To use it from Python we would need to reproduce its pre- and post-processing, which
  makes it the most work to wire in.
- **Mishkal** ([GitHub](https://github.com/linuxscout/mishkal),
  [PyPI](https://pypi.org/project/mishkal/)). **GPL-3.0.** Importing it into the app would put the
  app under the GPL's terms, and it pulls in many dependencies. It stays in the optional
  `benchmark` group as a baseline and cannot become the app's model unless the maintainer accepts
  the GPL.

Rule for all candidates: the app loads the chosen ONNX file with `onnxruntime` and does not depend
on the model's own package unless that adds nothing beyond `onnxruntime` and `numpy`.

Rejected without benchmarking: large models (for example, fine-tuned multi-billion-parameter
LLMs), because they cannot meet 2 s per sentence on a laptop CPU or the "smallest model" rule.

### Selection rule

1. Drop any candidate that takes 2 s or more for a typical sentence on a laptop CPU.
2. Of the rest, pick the smallest one that reaches at least 90% letter accuracy with case endings
   on WikiNews (SC-003).
3. If none reaches 90%, pick the top-ranked one (see "Ranking" below) that is within the speed
   limit and report its measured WikiNews score as a miss against SC-003. The 90% target in the
   spec stays as it is and is not lowered.

### Ranking

Every model is ranked by the plain average of its WikiNews and CATT scores, both with case endings:
ranking score = (WikiNews + CATT) / 2. The same formula applies to every model. Overlap flags and
the learner set never change the ranking.

Results (all three test sets, with and without case endings, plus speed, size and any overlap
flags) are recorded in this file under a "Benchmark results" heading when the benchmark task runs.

## 2. Test sets

### Public MSA test set

- **Decision**: The WikiNews diacritized test set from QCRI
  ([Darwish, Mubarak and Abdelali, 2017](https://aclanthology.org/W17-1302/)), file
  [`WikiNewsTruth.txt`](https://github.com/kdarwish/Farasa/blob/master/WikiNewsTruth.txt) in the
  [kdarwish/Farasa](https://github.com/kdarwish/Farasa) repository.
- **Format and size**: Plain UTF-8 text with full diacritics, 428 lines, about 17,000 words, 307 KB
  (checked 2026-12-22).
- **Licence**: The repository has no formal licence file. Its README says the files are for
  evaluating Arabic NLP components and "Feel free to copy and distribute the files." That allows
  committing a copy, with the source and this permission noted next to it.
- **Rationale**: The spec requires Modern Standard Arabic. WikiNews is MSA news and the paper calls
  it copyright-free, multi-genre and fully diacritized. It is a common benchmark, so our scores can
  be compared with published ones.
- **Alternatives considered**:
  - [WikiNewsMaxDiacs](https://github.com/CAMeL-Lab/wild_diacritics) (CAMeL Lab, 2024),
    CC BY-SA 4.0: a re-annotated WikiNews; a good second check if the original has annotation
    issues.
  - [SadeedDiac-25](https://huggingface.co/datasets/Misraj/SadeedDiac-25): includes WikiNews, but
    is CC BY-NC-SA 4.0 (non-commercial), so it is not used.
  - Tashkeela / the Fadel et al. (2019) split: rejected as the main measure because it is mostly
    Classical Arabic.
- **Caution**: WikiNews has been public since 2017, so some candidates (for example, ichkil) may
  have it in their training data. The CATT benchmark (below) is the check against
  that.

### Second public MSA test set: CATT benchmark

- **Decision**: Report every model on the CATT benchmark next to WikiNews, in the same two forms
  (with and without case endings). WikiNews stays the measure for the 90% target in SC-003; the
  CATT figures are reported, not a separate gate.
- **Source**: [`CATT_data_gt.txt`](https://github.com/abjadai/catt/blob/main/benchmarking/all_models_CATT_data/CATT_data_gt.txt)
  in [abjadai/catt](https://github.com/abjadai/catt), described in the
  [CATT paper](https://aclanthology.org/2024.arabicnlp-1.21) (Alasmary, Zaafarani and Ghannam,
  ArabicNLP 2024; [arXiv](https://arxiv.org/abs/2407.03236)).
- **Content**: 742 MSA news sentences scraped from a news website in 2023, covering science,
  economics, politics, sports, arts and culture. Two native-speaker experts diacritized them by hand
  and a third checked them; the set was finished in March 2024. Numbers are written out as words,
  and foreign names are written in Arabic letters with vowels.
- **Format and size**: Plain UTF-8 text, one fully vowelled sentence per line, 743 lines, about
  11,200 words, 214 KB (checked 2026-12-22).
- **Licence**: The repository is Apache-2.0 and the dataset has no separate licence. However, the
  sentences were scraped from a news website, and the paper does not say the site allowed reuse, so
  the rights in the original text are unclear. We therefore **do not commit a copy**. The benchmark
  script downloads it once, from a pinned commit of the CATT repository, into the git-ignored
  `data/cache/` folder, checks its SHA-256, and reuses the cached file on later runs.
- **Bias warning**: CATT's own authors made this set, and their paper reports their models beating
  all 11 others on it. It could favour CATT (same authors, same idea of what correct vowels look
  like, possibly similar source text in training). A CATT win on this set alone is not enough to
  choose CATT; it must also hold on WikiNews.

### Training-overlap flag

The CATT paper itself saw this pattern: GPT-4 scored about 0.55% DER on WikiNews but about 9.5% on
the CATT set, which the authors put down to GPT-4 having been trained on WikiNews.

- For each model, compute its gap: accuracy on WikiNews minus accuracy on CATT (with case endings).
- Some gap is normal because the CATT set is harder for every model (CATT's own encoder-only model
  shows about 3.3 points).
- **Flag "possible training overlap with WikiNews"** when a model's gap is more than 3 percentage
  points above the median gap of all shortlisted models.
- **Flag "possible training overlap with CATT"** in the reverse case: a model doing much better on
  CATT than on WikiNews, by the same 3-point rule. This matters for CATT itself and for models
  released after March 2024.
- Flags are shown in the benchmark report and recorded in this file. They never drop a model or
  change its rank (see "Ranking" above).
- The 90% check in SC-003 uses WikiNews as written, even for a flagged model; the report notes the
  flag beside that score.
- The learner set is a sanity check only: it catches models that fail badly on simple learner
  sentences (for example, wrong marks on common words). It is never used to rank or break ties.

### Learner set

- **Decision**: About 30 learner-level sentences in `data/learner_set.tsv`, one row each with the
  vowelled sentence, its source and its licence.
- **Rule**: Only openly licensed sentences or sentences the maintainer writes and a teacher checks.
  No copyrighted textbook sentences go in the repository.
- **Use**: A sanity check reported alongside the public sets (SC-007). It is not a pass/fail gate
  and is never used to rank models or break ties.

### Accuracy definition (implemented by the maintainer in `scripts/score.py`)

- Letter accuracy = share of Arabic letters whose predicted marks exactly match the reference marks
  (a letter with no mark counts as the class "no mark").
- "With case endings" counts every Arabic letter. "Without case endings" leaves out the last
  Arabic letter of each word.
- Only Arabic letters are scored; spaces, punctuation and digits are ignored.

## 3. Dependencies

| Dependency | Why it is needed |
|------------|------------------|
| FastAPI | Serves the page and the one JSON endpoint with request validation and a built-in test client; the maintainer's chosen framework |
| uvicorn | The server that runs the FastAPI app; FastAPI does not include one |
| onnxruntime | Runs the model on CPU (and GPU if present) without a full deep-learning framework, keeping the install small |
| numpy | Model inputs and outputs are arrays; onnxruntime requires it anyway |
| pytest (dev) | Runs the tests (constitution VI) |
| httpx (dev) | Required by FastAPI's TestClient for API tests |

Benchmark-only packages (for example, Mishkal) go in an optional `benchmark` dependency group so
they are never installed for normal use.

Not used: Flask (replaced by FastAPI), a frontend framework, a database, `platformdirs` (the
project-local `models/` folder avoids it), `python-dotenv` (the few settings are read with a small
`.env` reader or uvicorn's own option).

## 4. Design decisions

### Keeping the user's marks

- **Decision**: Split the input into letters and their marks. Run the model on the bare text (all
  marks removed). Then, for each Arabic letter:
  - if the user typed any vowel, sukun or tanween on it, keep the user's marks exactly;
  - if the user typed only a shadda, keep the shadda and add the model's vowel next to it;
  - otherwise use the model's marks.
- **Rationale**: Meets FR-004 without needing a model that accepts partly vowelled input.
- **Known limitation** (to be documented in the README and on the page): the model never sees the
  user's marks, so the vowels it picks for the rest of a word, or for neighbouring words, may not
  fit them. Mixed results are possible.

### Model download and offline use

- **Decision**: On first start, `uv run arabic-helper` downloads the chosen model file into the
  git-ignored `models/` folder and checks its checksum. Later starts use the cached file and need no
  internet.
- **Rationale**: Keeps the repository small while meeting FR-012. The user's text is never sent
  anywhere; only the model file is downloaded, once.
- **Alternatives considered**: Committing the model (makes the repository large, may need Git LFS);
  a pip package for each model (adds dependencies).

### Hardware

- **Decision**: Use `CUDAExecutionProvider` only if onnxruntime lists it as available, otherwise
  `CPUExecutionProvider`. No setting is needed.

### Long input

- **Decision**: Split input into sentences or lines before calling the model if the model has a
  maximum length, then rejoin in the original order with original whitespace.
- **Rationale**: Handles 2,000 characters within model limits without changing the text.

### Words the model cannot handle

- **Decision**: If the model's output letters for a chunk do not match the input letters, that
  chunk is returned as the user typed it.
- **Rationale**: Matches the spec edge case "never dropped or altered".

### Length limit

- **Decision**: Count every character as entered (letters, marks, spaces, punctuation, line
  breaks). Check on the page (instant feedback) and on the server (source of truth). Over-length
  text is never sent to the model or trimmed.
