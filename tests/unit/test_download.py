"""Tests for ensure_model() (T044). The download function is patched: no network."""

import hashlib

import pytest

from arabic_helper import download

MODEL_BYTES = b"fake model"
CONFIG_BYTES = b'{"fake": "config"}'


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


@pytest.fixture
def model_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("ARABIC_HELPER_MODEL_DIR", str(tmp_path))
    monkeypatch.setattr(
        download,
        "FILES",
        {
            "model.onnx": ("https://example.invalid/model.onnx", sha(MODEL_BYTES)),
            "config.json": ("https://example.invalid/config.json", sha(CONFIG_BYTES)),
        },
    )
    return tmp_path


@pytest.fixture
def fake_fetch(monkeypatch):
    """Replace the download with one that writes the given bytes, and record each call."""
    calls = []
    contents = {"model.onnx": MODEL_BYTES, "config.json": CONFIG_BYTES}

    def fetch(url, target):
        calls.append(url)
        target.write_bytes(contents[url.rsplit("/", 1)[1]])

    monkeypatch.setattr(download, "fetch", fetch)
    return calls, contents


def test_cached_files_with_the_right_checksum_are_reused(model_dir, fake_fetch):
    calls, _ = fake_fetch
    (model_dir / "model.onnx").write_bytes(MODEL_BYTES)
    (model_dir / "config.json").write_bytes(CONFIG_BYTES)

    assert download.ensure_model() == model_dir / "model.onnx"
    assert calls == []


def test_missing_files_are_downloaded_and_checked(model_dir, fake_fetch):
    calls, _ = fake_fetch

    path = download.ensure_model()

    assert path == model_dir / "model.onnx"
    assert path.read_bytes() == MODEL_BYTES
    assert (model_dir / "config.json").read_bytes() == CONFIG_BYTES
    assert sorted(calls) == ["https://example.invalid/config.json", "https://example.invalid/model.onnx"]


def test_a_cached_file_with_the_wrong_checksum_is_downloaded_again(model_dir, fake_fetch):
    calls, _ = fake_fetch
    (model_dir / "model.onnx").write_bytes(b"corrupted")
    (model_dir / "config.json").write_bytes(CONFIG_BYTES)

    assert download.ensure_model().read_bytes() == MODEL_BYTES
    assert calls == ["https://example.invalid/model.onnx"]


def test_a_download_with_the_wrong_checksum_raises_and_leaves_no_file(model_dir, fake_fetch):
    _, contents = fake_fetch
    contents["model.onnx"] = b"tampered model"

    with pytest.raises(download.ChecksumError, match="model.onnx"):
        download.ensure_model()

    assert not (model_dir / "model.onnx").exists()
    assert not (model_dir / "model.onnx.part").exists()


def test_relative_model_dir_is_under_the_project_root(monkeypatch):
    from arabic_helper import settings

    monkeypatch.setenv("ARABIC_HELPER_MODEL_DIR", "models")
    assert settings.model_dir() == settings.PROJECT_ROOT / "models"
