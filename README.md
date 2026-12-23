# Arabic Helper

![Arabic Helper: Arabic text in the top box, the same text with vowels in the box below](docs/screenshot.png)

Adds tashkil (short vowels) to Arabic text, for learners who can read the letters but don't yet know
the vowels. Paste Arabic text, press **Add vowels**, and the same text appears with vowels in a
separate box. You can correct any vowel by hand and copy the result.

- Vowels you have already typed are kept.
- Non-Arabic text (English, digits, punctuation) is left unchanged.
- Up to 2,000 characters at a time. Longer text is refused with a message; nothing is cut off.
- Runs entirely on your computer. Your text is never sent anywhere, and nothing is stored.
- Buttons and messages are in English and Arabic.

## Requirements

- Python 3.11 or newer
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- An ordinary CPU. No GPU is needed (one is used automatically if `onnxruntime` can see it).
- Internet for the first start only, to download the model (about 22 MB).

## Start

```bash
git clone https://github.com/CodingByTahaK/arabic-helper.git
cd arabic-helper
uv run arabic-helper
```

Then open <http://127.0.0.1:8000>. Press Ctrl+C in the terminal to stop.

The first start downloads the model into `models/` and checks its SHA-256. After that the app works
offline. Only the model file is downloaded; your text never leaves your computer.

### Optional settings

Copy `.env.example` to `.env` to change them. No secrets are needed.

| Setting | Default | What it does |
|---------|---------|--------------|
| `ARABIC_HELPER_PORT` | `8000` | Port the app listens on (always `127.0.0.1`, this computer only) |
| `ARABIC_HELPER_MODEL_DIR` | `models` | Where the model is downloaded, relative to the project folder |

## Known limitation

The model never sees the vowels you typed. It adds vowels to the letters you left bare, so the vowels
it picks for the rest of a word, or for the words next to it, may not fit the ones you typed. The page
says this under the result box. Full sentences give better results than single words.

## How well it works

The model is [ichkil](https://huggingface.co/ichkil/ichkil) (v0.3.0, MIT licence), chosen by
benchmarking four candidates. On two public Modern Standard Arabic test sets it got these letters
right:

| Test set | With case endings | Without case endings |
|----------|-------------------|----------------------|
| WikiNews | 96.6% | 97.9% |
| CATT benchmark | 91.6% | 91.2% |

The CATT score is lower without case endings because the CATT reference often leaves the short
vowel before a long vowel (ا, و, ي, ى) unmarked, which counts against the model on letters inside
words; skipping those letters lifts it to 96.7%
([sensitivity check](specs/001-arabic-tashkil/research.md#sensitivity-check-catt-without-unmarked-short-vowels-before-long-vowels)).

One sentence takes well under a second on a laptop CPU. The full results, the other candidates and
why ichkil was chosen are in
[`specs/001-arabic-tashkil/research.md`](specs/001-arabic-tashkil/research.md).

## Development

```bash
uv run pytest
```

This runs the unit, API, offline and speed tests. The model tests, the speed tests and the offline
test use the real model and are skipped until it has been downloaded (start the app once).

### Scoring and benchmark

Score a vowelled file against a reference, with and without case endings:

```bash
uv run python scripts/score_cli.py --reference REFERENCE.txt --predicted PREDICTED.txt
```

Compare the four shortlisted models on the public test sets:

```bash
uv run --group benchmark python scripts/benchmark.py
uv run --group benchmark python scripts/sensitivity_catt.py   # CATT sensitivity check
```

The `benchmark` group installs extra packages that the app itself never uses. Downloaded models and
test files go in `data/cache/`, which git ignores.

## Data sources and licences

| Data | Licence | In this repository? |
|------|---------|---------------------|
| [WikiNews test set](https://github.com/kdarwish/Farasa/blob/master/WikiNewsTruth.txt) ([Darwish et al., 2017](https://aclanthology.org/W17-1302/)) | No formal licence; its authors say "Feel free to copy and distribute the files" | Yes, in `data/wikinews/` with its source in `SOURCE.md` |
| [CATT benchmark](https://github.com/abjadai/catt) ([Alasmary et al., 2024](https://aclanthology.org/2024.arabicnlp-1.21)) | Repository is Apache-2.0, but the sentences were scraped from a news site with no stated permission | No. The benchmark downloads it once into `data/cache/` |
| Learner set (`data/learner_set.tsv`, about 30 sentences) | Each row records its source and licence. Only openly licensed sentences, or sentences written by the maintainer and checked by a teacher | Yes, once ready. The benchmark skips it until then |
| [ichkil model](https://huggingface.co/ichkil/ichkil) | MIT | No. Downloaded on first start into `models/` |

The benchmark also uses [CATT](https://github.com/abjadai/catt) (Apache-2.0; its tokenizer is copied
into `scripts/candidates/_catt/` with its licence), [libtashkeel](https://github.com/mush42/libtashkeel)
(MIT) and [Mishkal](https://github.com/linuxscout/mishkal) (GPL-3.0, used only as a benchmark
baseline, never imported by the app).

## Licence

Arabic Helper is released under the [MIT Licence](LICENSE), copyright (c) 2026 Taha Karim.

The CATT tokenizer code copied into `scripts/candidates/_catt/` keeps its own Apache-2.0 licence,
in [`scripts/candidates/_catt/LICENSE`](scripts/candidates/_catt/LICENSE). The test data and the
model have their own terms, listed under "Data sources and licences" above.
