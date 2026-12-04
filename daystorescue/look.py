"""Palette, fonts and the hand-drawn line helper shared by every drawing module."""

from __future__ import annotations

import random
from functools import lru_cache
from pathlib import Path

from PIL import ImageDraw, ImageFont

W, H, FPS = 1280, 720, 24   # layout units: every coordinate in the engine is in this 1280x720 space
K = 2                       # internal supersampling: frames are drawn at K x size, then scaled down (smooth edges)
OUT_W, OUT_H = 1920, 1080   # delivered video size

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
    files = {"display": "SpaceGrotesk-Variable.ttf", "body": "InterTight-Variable.ttf", "hand": "Fraunces-Variable.ttf",
             "marker": "Caveat-Variable.ttf", "serif": "Fraunces-Variable.ttf"}
    f = ImageFont.truetype(str(FONT_DIR / files[name]), max(1, int(round(size))))
    if name == "serif":  # Fraunces with its axes set properly: optical size, weight, softness, wonky off
        f.set_variation_by_axes([min(144, max(9, size)), weight or 400, 0, 0])
    elif weight:
        try:
            f.set_variation_by_axes([weight])
        except Exception:  # a face without a weight axis keeps its default
            pass
    f.dcf = (name, size, weight)  # remembered so a scaled drawer can rebuild it at another size
    return f


class Boil:
    """Hand-drawn wobble: every line point jitters a little and the jitter changes 8 times a second."""

    tick = 0
    time = 0.0

    @classmethod
    def set_time(cls, t: float) -> None:
        cls.tick = int(t * 6)
        cls.time = t


def jitter(p, amt: float, k: int):
    r = random.Random(hash((round(p[0]), round(p[1]), Boil.tick, k)))
    return (p[0] + r.uniform(-amt, amt), p[1] + r.uniform(-amt, amt))


def wline(d: ImageDraw.ImageDraw, pts, w: int, fill=LINE, amt: float = 0.6) -> None:
    pts = [jitter(p, amt, i) for i, p in enumerate(pts)]
    d.line(pts, fill=fill, width=w, joint="curve")
    for p in (pts[0], pts[-1]):  # round caps
        d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=fill)


def ease(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)



class SDraw:
    """ImageDraw that takes 1280x720 layout coordinates and draws them on a canvas k times larger.

    Every drawing call in the engine goes through this, so the whole picture can be drawn at
    2x and scaled down: that is what gives the figures smooth (anti-aliased) edges."""

    def __init__(self, img, mode: str = "RGBA"):
        self.d = ImageDraw.Draw(img, mode)
        self.k = img.width / W

    def _xy(self, xy):
        k = self.k
        if isinstance(xy, (list, tuple)) and xy and isinstance(xy[0], (list, tuple)):
            return [(p[0] * k, p[1] * k) for p in xy]
        return [v * k for v in xy]

    def _w(self, w):
        return max(1, int(round((w or 0) * self.k))) if w else 0

    def _font(self, f):
        name, size, weight = getattr(f, "dcf", (None, None, None))
        return font(name, size * self.k, weight) if name else f

    def line(self, xy, fill=None, width=0, joint=None):
        self.d.line(self._xy(xy), fill=fill, width=self._w(width), joint=joint)

    def polygon(self, xy, fill=None, outline=None, width=1):
        self.d.polygon(self._xy(xy), fill=fill, outline=outline, width=self._w(width))

    def ellipse(self, xy, fill=None, outline=None, width=1):
        self.d.ellipse(self._xy(xy), fill=fill, outline=outline, width=self._w(width))

    def rectangle(self, xy, fill=None, outline=None, width=1):
        self.d.rectangle(self._xy(xy), fill=fill, outline=outline, width=self._w(width))

    def rounded_rectangle(self, xy, radius=0, fill=None, outline=None, width=1):
        self.d.rounded_rectangle(self._xy(xy), radius * self.k, fill=fill, outline=outline, width=self._w(width))

    def chord(self, xy, start, end, fill=None, outline=None, width=1):
        self.d.chord(self._xy(xy), start, end, fill=fill, outline=outline, width=self._w(width))

    def arc(self, xy, start, end, fill=None, width=1):
        self.d.arc(self._xy(xy), start, end, fill=fill, width=self._w(width))

    def pieslice(self, xy, start, end, fill=None, outline=None, width=1):
        self.d.pieslice(self._xy(xy), start, end, fill=fill, outline=outline, width=self._w(width))

    def text(self, xy, text, font=None, fill=None, stroke_width=0, stroke_fill=None, anchor=None):
        self.d.text((xy[0] * self.k, xy[1] * self.k), text, font=self._font(font), fill=fill,
                    stroke_width=self._w(stroke_width), stroke_fill=stroke_fill, anchor=anchor)

    def textlength(self, text, font=None):
        return self.d.textlength(text, font=self._font(font)) / self.k


def draw(img, mode: str = "RGBA") -> SDraw:
    return SDraw(img, mode)
