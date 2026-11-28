"""python -m daystorescue render episodes/<name>.yaml [--out out/<name>.mp4] [--stills] [--silent]"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

from .episode import load
from .render import render

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    ap = argparse.ArgumentParser(prog="daystorescue")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("render", help="render an episode file to mp4")
    r.add_argument("episode", type=Path)
    r.add_argument("--out", type=Path)
    r.add_argument("--stills", action="store_true", help="also save one still per shot next to the video")
    r.add_argument("--silent", action="store_true", help="no voice; time lines from their word count")
    r.add_argument("--limit", type=float, help="render only the first N seconds")
    r.add_argument("--models", type=Path, default=ROOT / "models")
    r.add_argument("--cache", type=Path, default=ROOT / "cache" / "voice")
    a = ap.parse_args()

    out = a.out or ROOT / "out" / f"{a.episode.stem}.mp4"
    t0 = time.time()
    ep = load(a.episode, a.cache, a.models, silent=a.silent)
    render(ep, out, stills=out.parent / f"{a.episode.stem}_stills" if a.stills else None, limit=a.limit)
    print(f"{out}  {ep.duration:.1f}s of video in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
