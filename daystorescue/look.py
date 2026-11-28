"""Palette, fonts and the hand-drawn line helper shared by every drawing module."""

from __future__ import annotations

import random
from functools import lru_cache
from pathlib import Path

from PIL import ImageDraw, ImageFont

W, H, FPS = 1280, 720, 24

LINE = (28, 24, 22)
WHITE = (252, 250, 244)
INK = (242, 234, 216)
HELMET = (246, 190, 46)
SUIT = (214, 112, 56)
BAND = (196, 52, 44)
RED = (214, 64, 52)
DARK = (58, 42, 32)
NIGHT = (28, 24, 21)
ROCK = (168, 122, 78)
ROCK2 = (150, 106, 66)
GROUND = (120, 84, 52)
TIMBER = (110, 74, 40)
SKY = (120, 170, 210)

FONT_DIR = Path(__file__).parent / "fonts"


@lru_cache(maxsize=None)
def font(name: str, size: int, weight: int | None = None) -> ImageFont.FreeTypeFont:
    files = {"display": "SpaceGrotesk-Variable.ttf", "body": "InterTight-Variable.ttf", "hand": "Fraunces-Variable.ttf"}
    f = ImageFont.truetype(str(FONT_DIR / files[name]), size)
    if weight:
        try:
            f.set_variation_by_axes([weight])
        except Exception:  # a face without a weight axis keeps its default
            pass
    return f


class Boil:
    """Hand-drawn wobble: every line point jitters a little and the jitter changes 8 times a second."""

    tick = 0
    time = 0.0

    @classmethod
    def set_time(cls, t: float) -> None:
        cls.tick = int(t * 8)
        cls.time = t


def jitter(p, amt: float, k: int):
    r = random.Random(hash((round(p[0]), round(p[1]), Boil.tick, k)))
    return (p[0] + r.uniform(-amt, amt), p[1] + r.uniform(-amt, amt))


def wline(d: ImageDraw.ImageDraw, pts, w: int, fill=LINE, amt: float = 1.2) -> None:
    pts = [jitter(p, amt, i) for i, p in enumerate(pts)]
    d.line(pts, fill=fill, width=w, joint="curve")
    for p in (pts[0], pts[-1]):  # round caps
        d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=fill)


def ease(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)
