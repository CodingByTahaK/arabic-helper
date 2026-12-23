"""One-time download of the model files (research.md §4 "Model download and offline use").

This is the only module in src/ that uses the network, and it only fetches the model. The
user's text is never sent anywhere.
"""

import hashlib
import urllib.request
from pathlib import Path

from arabic_helper.settings import model_dir

# ichkil model v0.3.0 (MIT), chosen in research.md §1 "Benchmark results".
_BASE = "https://huggingface.co/ichkil/ichkil/resolve/v0.3.0"
FILES = {
    "model.onnx": (
        f"{_BASE}/model.onnx",
        "9779e1aca89cebc77a9b92037b7d700c422cdf6c3774d4883f4652f641f3f705",
    ),
    "config.json": (
        f"{_BASE}/config.json",
        "3d2621240e612d86cc483edeb84340f681b626b52eb992435e61b43e2b26731d",
    ),
}


class ChecksumError(RuntimeError):
    pass


def fetch(url: str, target: Path) -> None:
    urllib.request.urlretrieve(url, target)


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _ensure_file(name: str, folder: Path) -> Path:
    url, expected = FILES[name]
    target = folder / name
    if target.is_file() and sha256_of(target) == expected:
        return target
    folder.mkdir(parents=True, exist_ok=True)
    partial = target.with_name(name + ".part")
    try:
        print(f"Downloading {name} (first run only)...", flush=True)
        fetch(url, partial)
        actual = sha256_of(partial)
        if actual != expected:
            raise ChecksumError(
                f"{name} from {url} has SHA-256 {actual}, expected {expected}. "
                "The file was not saved; try again or check the URL."
            )
        partial.replace(target)
    finally:
        partial.unlink(missing_ok=True)
    return target


def ensure_model() -> Path:
    """Path to model.onnx (with config.json next to it), downloading them on first use."""
    folder = model_dir()
    for name in FILES:
        if name != "model.onnx":
            _ensure_file(name, folder)
    return _ensure_file("model.onnx", folder)
