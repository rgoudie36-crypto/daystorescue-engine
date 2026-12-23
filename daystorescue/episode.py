"""Episode files: a YAML list of shots, each tied to one line of narration.

Any shot value can be keyed over time as a list of [seconds-into-shot, value] pairs:

    expr: [[0, neutral], [1.0, shock], [3.5, scared]]   # text values switch at each key
    x: [[0, 200], [4, 580]]                             # numbers ease between keys

Timing comes from the narration: each shot starts a beat before its line and lasts until the
next shot starts. A shot with no line lasts `hold` seconds (title and end cards).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from .look import ease
from .voice import SR, Voice, level_line, synth

LEAD_IN = 0.25  # the picture changes this long before the line starts


def is_keyed(v: Any) -> bool:
    return (isinstance(v, list) and len(v) > 0 and all(isinstance(k, list) and len(k) == 2 for k in v)
            and all(isinstance(k[0], (int, float)) for k in v))


def at(v: Any, lt: float) -> Any:
    """The value of a (possibly keyed) setting `lt` seconds into the shot."""
    if not is_keyed(v):
        return v
    keys = sorted(v, key=lambda k: k[0])
    if lt <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if lt < t1:
            if isinstance(v0, (int, float)) and isinstance(v1, (int, float)) and not isinstance(v0, bool):
                return v0 + (v1 - v0) * ease((lt - t0) / (t1 - t0))
            return v0
    return keys[-1][1]


@dataclass
class Shot:
    spec: dict
    start: float = 0.0  # picture start
    end: float = 0.0
    line_start: float | None = None
    line_end: float | None = None

    def get(self, key: str, lt: float, default: Any = None) -> Any:
        return at(self.spec.get(key, default), lt)


@dataclass
class Episode:
    title: str
    shots: list[Shot]
    audio: np.ndarray
    duration: float
    sfx: list[dict] = field(default_factory=list)
    music: np.ndarray | None = None
    music_gain: float = 0.12
    burn_captions: bool = False
    dashboard: Any = None  # a dashboard.Dash when the file has a `dashboard:` block (off otherwise)


def load(path: Path, cache: Path, models: Path, silent: bool = False) -> Episode:
    data = yaml.safe_load(Path(path).read_text())
    v = data.get("voice", {})
    engine = "silent" if silent else v.get("engine", "kokoro")
    if v.get("engine") == "elevenlabs":
        opts = tuple(sorted((k, v[k]) for k in v if k not in ("engine", "voice_id", "name", "speed")))
        voice = Voice(engine=engine, name=v.get("voice_id") or v.get("name", ""), speed=float(v.get("speed", 1.0)),
                      opts=opts)
    else:
        voice = Voice(engine=engine, name=v.get("name", "am_michael"), speed=float(v.get("speed", 0.95)))
    lead, gap = float(data.get("lead", 0.6)), float(data.get("gap", 0.45))
    shots = [Shot(s) for s in data["shots"]]
    endplate = data.get("endplate")
    if endplate is not None:  # the NEXT CLOCK end plate: one last shot after the story (daystorescue/endplate.py)
        from . import endplate as ep_
        problems = ep_.check(endplate)
        if problems:
            raise ValueError("; ".join(problems))
        shots.append(Shot({"line": endplate["line"], "endplate": endplate, "frames": [
            {"from": 0.0, "plate": endplate["plate"], "dim": float(endplate.get("dim", ep_.DIM)),
             "camera": {"move": "slow_push"}, "fade": float(endplate.get("fade", 1.2))}]}))

    clips, t = [], lead
    for s in shots:
        s.start = t
        if s.spec.get("line"):
            pre = float(s.spec["endplate"].get("pause", 1.2)) if s.spec.get("endplate") else 0.0
            t += pre  # the end plate's picture comes up in silence; its line follows
            a = synth(s.spec["line"], voice, cache, models)
            if voice.engine == "elevenlabs":
                a = level_line(a)  # its lines come back at very different volumes
            s.line_start, s.line_end = t, t + len(a) / SR
            s.start = t - LEAD_IN - pre
            clips.append((t, a))
            t = s.line_end + gap
        else:
            t += float(s.spec.get("hold", 3.0))
    if voice.engine == "elevenlabs":
        from .tts_elevenlabs import chars_used
        c = chars_used()
        print(f"[elevenlabs] characters this run: {c['billed']} billed, {c['cached']} from cache")
    duration = t + float(data.get("tail", 0.0))
    if endplate is not None:  # hold the plate for its full length, whatever the line's length
        duration = max(duration, shots[-1].start + float(endplate.get("hold", 20.0)))
    shots[0].start = 0.0
    for a_, b_ in zip(shots, shots[1:]):
        a_.end = b_.start
    shots[-1].end = duration

    audio = np.zeros(int(duration * SR) + 1, np.float32)
    for t0, a in clips:
        i = int(t0 * SR)
        audio[i:i + len(a)] += a[: len(audio) - i]

    sfx = []
    for s in shots:
        for fx in s.spec.get("sfx", []):
            sfx.append({**fx, "at": s.start + float(fx.get("at", 0.0))})
    music = None
    if (data.get("music") or {}).get("generate") == "ambient":
        from .music import ambient
        music = ambient(duration, SR)
    elif data.get("music"):
        import soundfile as sf
        mpath = Path(path).resolve().parent.parent / data["music"]["file"]
        if mpath.exists():
            m, msr = sf.read(mpath, dtype="float32", always_2d=True)
            m = m.mean(axis=1)
            if msr != SR:  # simple resample to the voice rate
                idx = np.arange(0, len(m), msr / SR)
                m = np.interp(idx, np.arange(len(m)), m).astype(np.float32)
            music = m / (np.abs(m).max() + 1e-9)
    dash = None
    if data.get("dashboard") is not None:  # the survival dashboard (daystorescue/dashboard.py); words time to lines
        from . import dashboard
        spans = [(s.line_start, s.line_end, s.spec["line"]) for s in shots if s.line_start is not None]
        dash = dashboard.build(data["dashboard"], lambda a: dashboard.word_time(spans, a) if isinstance(a, str) else a,
                               strict=dashboard.strict_for(Path(path).stem))  # ep09 on: sourced or "est." only
    return Episode(data.get("title", Path(path).stem), shots, audio, duration, sfx, music,
                   float((data.get("music") or {}).get("gain", 0.12)), bool(data.get("burn_captions", False)), dash)


def last_change(v, lt: float):
    """For a keyed value: (value before the latest key, time of that key). (None, -inf) if constant."""
    if not is_keyed(v):
        return None, float("-inf")
    keys = sorted(v, key=lambda k: k[0])
    prev, tc = None, float("-inf")
    for i, (t, _) in enumerate(keys):
        if t <= lt and i > 0:
            prev, tc = keys[i - 1][1], t
    return prev, tc
