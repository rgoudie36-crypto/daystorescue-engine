"""A quiet generated music bed: slow minor-key pads, so there is no licence question to answer.

Not a replacement for a scored track; a calm floor under the narration that never fights it.
"""

from __future__ import annotations

import numpy as np

# A minor, slow: Am - F - C - G (each chord ~8 s), voiced low and soft
CHORDS = [(57, 60, 64), (53, 57, 60), (48, 55, 60), (55, 59, 62)]


def _hz(m: int) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


def ambient(duration: float, sr: int = 24000, chord_len: float = 8.0, seed: int = 3) -> np.ndarray:
    n = int(duration * sr) + 1
    t = np.arange(n) / sr
    out = np.zeros(n, np.float32)
    rng = np.random.default_rng(seed)
    for ci in range(int(duration / chord_len) + 2):
        chord = CHORDS[ci % len(CHORDS)]
        t0 = ci * chord_len - 1.5  # overlap neighbours so chords cross-fade
        a, b = max(0, int(t0 * sr)), min(n, int((t0 + chord_len + 3.0) * sr))
        if a >= b:
            continue
        tt = t[a:b] - t0
        env = np.clip(tt / 2.5, 0, 1) * np.clip((chord_len + 3.0 - tt) / 3.0, 0, 1)
        for m in chord + (chord[0] - 12,):
            f = _hz(m)
            for det in (-0.6, 0.0, 0.7):  # three slightly detuned voices: a soft chorus
                ph = rng.uniform(0, 2 * np.pi)
                w = np.sin(2 * np.pi * (f + det) * tt + ph)
                w += 0.18 * np.sin(2 * np.pi * 2 * (f + det) * tt + ph)  # a little brightness
                out[a:b] += (w * env * 0.06).astype(np.float32)
    # slow swell and a gentle low-pass (moving average) to keep it warm
    out *= (0.75 + 0.25 * np.sin(2 * np.pi * t / 23.0)).astype(np.float32)
    k = 24
    out = np.convolve(out, np.ones(k) / k, mode="same").astype(np.float32)
    return out / (np.abs(out).max() + 1e-9)
