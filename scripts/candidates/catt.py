"""CATT encoder-only model, release v2 (Apache-2.0): https://github.com/abjadai/catt

Runs the ONNX files with plain onnxruntime instead of installing catt-tashkeel, which
requires onnxruntime-gpu. Inference follows CATTEncoderOnly in catt-tashkeel 1.0.2.
"""

import zipfile

import numpy as np
import onnxruntime as ort

from scripts.candidates import MODELS_DIR, chunk_words, total_size
from scripts.candidates._catt.tokenizer import TashkeelTokenizer
from scripts.candidates._catt.utils import remove_non_arabic
from scripts.datasets import download

NAME = "catt"
MAX_CHARS = 500
ZIP_URL = "https://github.com/abjadai/catt/releases/download/v2/eo_model_onnx.zip"
ZIP_SHA256 = "5343bfdfda70c981b587811b79348b8dde91f65c0a551ca98f232ea5cb62ceac"
MODEL_DIR = MODELS_DIR / "catt"

_model = None


class _EncoderOnly:
    def __init__(self) -> None:
        archive = download(ZIP_URL, MODEL_DIR / "eo_model_onnx.zip", ZIP_SHA256)
        if not (MODEL_DIR / "encoder.onnx").exists() or not (MODEL_DIR / "decoder.onnx").exists():
            with zipfile.ZipFile(archive) as zipped:
                zipped.extractall(MODEL_DIR)
        providers = ["CPUExecutionProvider"]
        self.encoder = ort.InferenceSession(str(MODEL_DIR / "encoder.onnx"), providers=providers)
        self.decoder = ort.InferenceSession(str(MODEL_DIR / "decoder.onnx"), providers=providers)
        self.tokenizer = TashkeelTokenizer()
        self.pad = self.tokenizer.letters_map["<PAD>"]

    def diacritize(self, text: str) -> str:
        text = remove_non_arabic(text)
        if not text:
            return ""
        input_ids, _ = self.tokenizer.encode(text, test_match=False)
        src = input_ids[1:-1].reshape(1, -1)  # drop BOS and EOS, as the encoder-only model expects
        mask = (src != self.pad).reshape(1, 1, 1, -1)
        mask = np.repeat(mask, src.shape[1], axis=2) & np.repeat(
            (src != self.pad).reshape(1, 1, -1, 1), src.shape[1], axis=3
        )
        encoded = self.encoder.run(None, {"src": src, "src_mask": mask})[0]
        predictions = np.argmax(self.decoder.run(None, {"enc_src": encoded})[0], axis=-1)
        space = src == self.tokenizer.letters_map[" "]
        predictions[space] = self.tokenizer.tashkeel_map[self.tokenizer.no_tashkeel_tag]
        return self.tokenizer.decode(src, predictions)[0]


def _get_model() -> _EncoderOnly:
    global _model
    if _model is None:
        _model = _EncoderOnly()
    return _model


def diacritize(bare_lines: list[str]) -> list[str]:
    model = _get_model()
    return [
        " ".join(model.diacritize(chunk) for chunk in chunk_words(line, MAX_CHARS))
        for line in bare_lines
    ]


def model_size_bytes() -> int:
    _get_model()
    return total_size([MODEL_DIR / "encoder.onnx", MODEL_DIR / "decoder.onnx"])
