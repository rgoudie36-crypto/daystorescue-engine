"""Narration. One audio clip per line, cached on disk by a hash of the text and the voice.

Engines:
* "kokoro": free, open-source Kokoro TTS, runs locally (models from scripts/get_models.sh).
* "elevenlabs": paid ElevenLabs API, see tts_elevenlabs.py (`name` is the voice_id, `opts` the settings).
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
    opts: tuple = ()  # engine-specific settings as (key, value) pairs; used by "elevenlabs"


def clip_path(cache: Path, text: str, v: Voice) -> Path:
    key = hashlib.sha1(f"{v.engine}|{v.name}|{v.speed}|{text}".encode()).hexdigest()[:16]
    return cache / f"{key}.wav"


def synth(text: str, v: Voice, cache: Path, models: Path) -> np.ndarray:
    if v.engine == "silent":
        return np.zeros(int((len(text.split()) / WORDS_PER_SECOND + 0.3) * SR), np.float32)
    if v.engine == "elevenlabs":
        from . import tts_elevenlabs as el

        return el.synth(text, el.Settings.from_opts(v.name, {**dict(v.opts), "speed": v.speed}), el.cache_dir(cache))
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


LINE_LEVEL_DB = -22.0  # where the speech in a line should sit; the first five episodes sit here naturally
LINE_PEAK = 0.9
LINE_MAX_GAIN = 25.0  # 28 dB; the quietest line so far needed 27


def speech_level(a: np.ndarray, sr: int = SR) -> float:
    """Level (dB) of the voiced parts of a line: 50 ms windows above 15% of the loudest, so pauses don't count."""
    n = int(sr * 0.05)
    if len(a) < n:
        return float("-inf")
    rms = np.sqrt((a[: len(a) // n * n].reshape(-1, n) ** 2).mean(axis=1))
    if rms.max() < 1e-4:
        return float("-inf")
    voiced = rms[rms > rms.max() * 0.15]
    return float(20 * np.log10(np.sqrt((voiced ** 2).mean())))


def level_line(a: np.ndarray, sr: int = SR, target: float = LINE_LEVEL_DB) -> np.ndarray:
    """The line at the target level. ElevenLabs reads each line on its own, and some (about 1 in 12) come
    back 10-25 dB quieter than their neighbours: buried under the music, and fatal when a Short opens on one.
    One gain for the whole line, so the delivery inside it is untouched; peaks stay under LINE_PEAK."""
    level = speech_level(a, sr)
    if not np.isfinite(level):
        return a
    gain = min(10 ** ((target - level) / 20), LINE_MAX_GAIN, LINE_PEAK / max(float(np.abs(a).max()), 1e-6))
    return (a * gain).astype(np.float32)
