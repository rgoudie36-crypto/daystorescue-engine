"""ElevenLabs narration backend. Same contract as the Kokoro path in voice.py: one line of text in,
one float32 clip at voice.SR out, cached on disk so a line is only ever paid for once.

Selected per episode:

    voice: {engine: elevenlabs, voice_id: <id>, model: eleven_multilingual_v2,
            stability: 0.5, similarity: 0.75, style: 0.1, speed: 1.0}

* Calls POST /v1/text-to-speech/{voice_id}/with-timestamps, asking for raw 24 kHz PCM, so the clip
  needs no decoding and lands at the engine's sample rate. The character alignment ElevenLabs
  returns is saved beside the wav (<hash>.json) for caption timing.
* Cache: cache/voice-el/<hash>.wav, the hash covering text, voice, model and every setting.
* 429 and 5xx are retried with backoff (Retry-After is honoured); other errors raise at once.
* Every billed request is counted; `chars_used()` reports the running total and the loader prints it.
* The key comes from ELEVENLABS_API_KEY. In a cloud session the credential proxy injects the real
  key into the xi-api-key header, so a placeholder value is enough there. Never log the key.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import numpy as np

SR = 24000  # must match voice.SR; checked in tests
API = "https://api.elevenlabs.io/v1"
DEFAULT_MODEL = "eleven_multilingual_v2"
RETRY_STATUS = {429, 500, 502, 503, 504}

_chars = {"billed": 0, "cached": 0}


@dataclass(frozen=True)
class Settings:
    voice_id: str
    model: str = DEFAULT_MODEL
    stability: float = 0.5
    similarity: float = 0.75
    style: float = 0.1
    speed: float = 1.0
    speaker_boost: bool = True

    @classmethod
    def from_opts(cls, voice_id: str, opts: dict) -> "Settings":
        known = {k: opts[k] for k in ("model", "stability", "similarity", "style", "speed", "speaker_boost")
                 if k in opts and opts[k] is not None}
        return cls(voice_id=voice_id, **known)

    def body(self, text: str) -> dict:
        return {"text": text, "model_id": self.model,
                "voice_settings": {"stability": self.stability, "similarity_boost": self.similarity,
                                   "style": self.style, "use_speaker_boost": self.speaker_boost,
                                   "speed": self.speed}}


class ElevenLabsError(RuntimeError):
    pass


def cache_dir(voice_cache: Path) -> Path:
    """cache/voice -> cache/voice-el, so Kokoro and ElevenLabs clips never mix."""
    return voice_cache.with_name("voice-el")


def clip_path(cache: Path, text: str, s: Settings) -> Path:
    key = hashlib.sha256(json.dumps([s.voice_id, s.body(text)], sort_keys=True).encode()).hexdigest()[:20]
    return cache / f"{key}.wav"


def chars_used() -> dict:
    return dict(_chars)


def reset_counter() -> None:
    _chars.update(billed=0, cached=0)


def _post(url: str, headers: dict, body: bytes, timeout: float) -> tuple[int, dict, bytes]:
    """The only network call. Tests replace this."""
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers or {}), e.read()


def _sleep(seconds: float) -> None:  # tests replace this
    time.sleep(seconds)


def request(text: str, s: Settings, retries: int = 5, timeout: float = 120.0) -> tuple[np.ndarray, dict]:
    url = f"{API}/text-to-speech/{s.voice_id}/with-timestamps?output_format=pcm_24000"
    headers = {"xi-api-key": os.environ.get("ELEVENLABS_API_KEY") or "proxy-injected",
               "Content-Type": "application/json", "Accept": "application/json"}
    body = json.dumps(s.body(text)).encode()
    for attempt in range(retries + 1):
        status, rh, data = _post(url, headers, body, timeout)
        if status == 200:
            out = json.loads(data)
            pcm = np.frombuffer(base64.b64decode(out["audio_base64"]), dtype="<i2")
            return (pcm.astype(np.float32) / 32768.0), (out.get("alignment") or {})
        if status in RETRY_STATUS and attempt < retries:
            ra = {k.lower(): v for k, v in rh.items()}.get("retry-after")
            try:
                wait = float(ra) if ra is not None else 0.0
            except ValueError:
                wait = 0.0
            _sleep(max(wait, min(2.0 ** attempt, 30.0)))
            continue
        detail = data[:300].decode("utf-8", "replace")
        raise ElevenLabsError(f"ElevenLabs HTTP {status}: {detail}")
    raise ElevenLabsError("unreachable")  # pragma: no cover


def synth(text: str, s: Settings, cache: Path) -> np.ndarray:
    import soundfile as sf

    path = clip_path(cache, text, s)
    if path.exists():
        _chars["cached"] += len(text)
        a, _ = sf.read(path, dtype="float32")
        return a
    a, alignment = request(text, s)
    _chars["billed"] += len(text)
    print(f"[elevenlabs] {len(text):>4} chars billed (this run: {_chars['billed']})")
    cache.mkdir(parents=True, exist_ok=True)
    sf.write(path, a, SR, subtype="PCM_16")
    path.with_suffix(".json").write_text(json.dumps(alignment))
    return a
