"""Test sets used by the benchmark (research.md §2)."""

import hashlib
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / "data" / "cache"
WIKINEWS_FILE = ROOT / "data" / "wikinews" / "WikiNewsTruth.txt"
LEARNER_FILE = ROOT / "data" / "learner_set.tsv"

# The CATT set is downloaded, not committed: the sentences were scraped from a news site and
# the rights in the original text are unclear (research.md §2 "Licence").
CATT_COMMIT = "8d5330499feb85f6625e6af632141ed2ed6065fd"
CATT_URL = (
    f"https://raw.githubusercontent.com/abjadai/catt/{CATT_COMMIT}"
    "/benchmarking/all_models_CATT_data/CATT_data_gt.txt"
)
CATT_SHA256 = "a021a4247e8974b5c861a408c042a3531ffd0e9562ca229de41018e1530f53bf"


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def download(url: str, target: Path, sha256: str) -> Path:
    """Download url to target once, checking its SHA-256. Later calls reuse the file."""
    if target.exists() and sha256_of(target) == sha256:
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_name(target.name + ".part")
    urllib.request.urlretrieve(url, partial)
    actual = sha256_of(partial)
    if actual != sha256:
        partial.unlink()
        raise RuntimeError(f"Checksum mismatch for {url}: expected {sha256}, got {actual}")
    partial.replace(target)
    return target


def catt_test_file() -> Path:
    return download(CATT_URL, CACHE_DIR / "CATT_data_gt.txt", CATT_SHA256)


def read_lines(path: Path) -> list[str]:
    """Non-empty lines of a test file, with surrounding whitespace removed."""
    lines = path.read_text(encoding="utf-8").splitlines()
    return [line.strip() for line in lines if line.strip()]


def learner_sentences() -> list[str] | None:
    """Sentences from data/learner_set.tsv, or None if the file does not exist yet."""
    if not LEARNER_FILE.exists():
        return None
    rows = LEARNER_FILE.read_text(encoding="utf-8").splitlines()[1:]  # skip the header
    return [row.split("\t")[0].strip() for row in rows if row.strip()]
