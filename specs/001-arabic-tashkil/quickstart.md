# Quickstart: Add Tashkil to Arabic Text

How to run the feature and check that it works. Details of the endpoint and page are in
[contracts/http-api.md](./contracts/http-api.md) and [contracts/ui.md](./contracts/ui.md).

## Prerequisites

- Python 3.11+ and [uv](https://docs.astral.sh/uv/)
- Internet for the first start only (downloads the model once)
- No GPU needed

## Start

```bash
git clone https://github.com/CodingByTahaK/arabic-helper.git && cd arabic-helper
uv run arabic-helper
```

Open http://127.0.0.1:8000. Optional settings (port, model folder) go in `.env`; see
`.env.example`.

## Manual checks

| # | Do this | Expect |
|---|---------|--------|
| 1 | Paste `ذهب الولد إلى المدرسة`, press Add vowels | Result box shows the sentence with vowels; input unchanged; under 2 s |
| 2 | Paste `ذَهب الولد` (fatha typed on ذ), press Add vowels | The fatha on ذ is still there |
| 3 | Paste a word with only a shadda typed on a letter | Shadda kept, a vowel added next to it |
| 4 | Paste `Hello 123 مرحبا!` | `Hello 123` and `!` unchanged; only مرحبا gets vowels |
| 5 | Edit one vowel in the result, press Copy, paste elsewhere | Pasted text includes the edit |
| 6 | Press Add vowels with an empty box | English + Arabic getting-started message |
| 7 | Paste only English text | Same getting-started message |
| 8 | Paste 2,001 characters of Arabic | Message gives length and the 2,000 limit; input still has all 2,001 characters |
| 9 | Paste exactly 2,000 characters | Processed normally |
| 10 | Disconnect from the internet, restart the app, repeat check 1 | Works the same |

## Automated checks

```bash
uv run pytest                      # unit, API, offline and speed tests
uv run python scripts/score_cli.py --reference REF --predicted PRED  # accuracy, with and without case endings
uv run --group benchmark python scripts/benchmark.py          # compare the shortlisted models
uv run --group benchmark python scripts/sensitivity_catt.py   # CATT sensitivity check
```

Expected: all tests pass (the model, speed and offline tests are skipped until the model has been
downloaded); the speed test confirms one sentence under 2 s on CPU; the score script prints two
figures, with and without case endings. The benchmark report shows six accuracy figures per model
(WikiNews, CATT benchmark and learner set, each with and without case endings; the learner set is
skipped until `data/learner_set.tsv` exists), plus any training-overlap flags.
