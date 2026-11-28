"""Narration. One audio clip per line, cached on disk by a hash of the text and the voice.

Engines:
* "kokoro": free, open-source Kokoro TTS, runs locally (models from scripts/get_models.sh).
* "silent": no audio; each line's length is estimated from its word count. Used by tests and
  for quick layout checks.
A recorded human narration can replace this later: drop one wav per line in the cache folder
under the same names and the renderer uses them as they are.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

import numpy as np

SR = 24000
WORDS_PER_SECOND = 2.5


@dataclass(frozen=True)
class Voice:
    engine: str = "kokoro"
    name: str = "am_michael"
    speed: float = 0.95


def clip_path(cache: Path, text: str, v: Voice) -> Path:
    key = hashlib.sha1(f"{v.engine}|{v.name}|{v.speed}|{text}".encode()).hexdigest()[:16]
    return cache / f"{key}.wav"


def synth(text: str, v: Voice, cache: Path, models: Path) -> np.ndarray:
    if v.engine == "silent":
        return np.zeros(int((len(text.split()) / WORDS_PER_SECOND + 0.3) * SR), np.float32)
    import soundfile as sf

    path = clip_path(cache, text, v)
    if path.exists():
        a, _ = sf.read(path, dtype="float32")
        return a
    if v.engine != "kokoro":
        raise ValueError(f"unknown voice engine {v.engine!r}")
    from kokoro_onnx import Kokoro  # optional dependency: pip install .[voice]

    k = Kokoro(str(models / "kokoro-v1.0.onnx"), str(models / "voices-v1.0.bin"))
    a, sr = k.create(text, voice=v.name, speed=v.speed, lang="en-us")
    if sr != SR:
        raise RuntimeError(f"expected {SR} Hz from Kokoro, got {sr}")
    cache.mkdir(parents=True, exist_ok=True)
    sf.write(path, a, SR)
    return a.astype(np.float32)
