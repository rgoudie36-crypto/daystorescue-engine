#!/usr/bin/env python3
"""Check a finished Short before anyone sees it: python scripts/short_check.py video.mp4

Built after three weeks in which the same faults kept coming back and a person caught them: the day counter
missing, a long black stretch, a shot that does not move, sound at the wrong level. It measures those. It cannot
tell whether a picture looks fake or a plane flies backward, so consecutive frames still get looked at.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

FPS, W, H = 6, 108, 192            # small frames: enough for these questions
BLACK_MAX, STILL_MAX = 0.5, 2.5    # seconds
COUNTER = (slice(15, 26), slice(24, 84))  # where the amber day counter sits, y 150-260 of 1920
LUFS = (-16.5, -13.0)


def frames(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"fps={FPS},scale={W}:{H}:flags=area",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def runs(flags: np.ndarray, longer_than: float) -> list[tuple[float, float]]:
    """(start, end) in seconds of every stretch of True longer than the limit."""
    edges = np.flatnonzero(np.diff(np.concatenate([[0], flags.astype(int), [0]])))
    return [(round(a / FPS, 1), round(b / FPS, 1)) for a, b in zip(edges[::2], edges[1::2]) if (b - a) / FPS > longer_than]


def picture(f: np.ndarray) -> np.ndarray:
    """The part of the frame without the counter or the captions."""
    return np.concatenate([f[:, 36:132], f[:, 158:]], axis=1).astype(np.float32)


def look(f: np.ndarray) -> dict[str, list[tuple[float, float]]]:
    p = picture(f)
    black = p.mean(axis=(1, 2, 3)) < 10
    step = np.abs(np.diff(p, axis=0)).mean(axis=(1, 2, 3))
    still = np.concatenate([[False], step < 0.35])
    c = f[:, COUNTER[0], COUNTER[1]]
    r, g, b = (c[..., i].astype(int) for i in range(3))
    amber = ((r > 175) & (r - b > 70) & (g > 100) & (g < r - 25)).sum(axis=(1, 2))
    return {"black": runs(black, BLACK_MAX), "still": runs(still, STILL_MAX), "no day counter": runs(amber < 12, 0.0)}


def facts(path: Path) -> dict:
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
                                     capture_output=True, check=True, text=True).stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-vn", "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    loud = re.findall(r"I:\s+(-?[\d.]+) LUFS", log)
    return {"size": (v["width"], v["height"]), "seconds": float(info["format"]["duration"]),
            "lufs": float(loud[-1]) if loud else None}


def problems(path: Path) -> list[str]:
    m, out = facts(path), []
    if m["size"] != (1080, 1920):
        out.append(f"size is {m['size'][0]}x{m['size'][1]}, not 1080x1920")
    if not 15 <= m["seconds"] <= 60:
        out.append(f"{m['seconds']:.1f} s long; our Shorts are 15-60 s")
    if m["lufs"] is None or not LUFS[0] <= m["lufs"] <= LUFS[1]:
        out.append(f"loudness {m['lufs']} LUFS, outside {LUFS[0]} to {LUFS[1]}")
    for name, spans in look(frames(path)).items():
        out += [f"{name}: {a}-{b} s" for a, b in spans]
    return out


if __name__ == "__main__":
    bad = problems(Path(sys.argv[1]))
    print("\n".join(bad) if bad else "ok: counter, black, movement, sound, size")
    sys.exit(bool(bad))
