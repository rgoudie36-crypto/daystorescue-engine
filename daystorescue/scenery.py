"""Locations (backgrounds), props and overlays. Each is a plain function an episode file names.

A location draws the whole frame behind everyone. A prop draws on top of the location and takes
its own parameters from the episode file. Overlays (day counter, captions) go on last, outside
the camera, so they never shake or zoom."""

from __future__ import annotations

import math
import random

from PIL import Image, ImageDraw, ImageFilter

from .look import (DARK, GROUND, H, HELMET, INK, LINE, NIGHT, RED, ROCK, ROCK2, SKY, TIMBER, W,
                   ease, font, wline)

_rng = random.Random(7)
ROCKS = [(_rng.uniform(0, W), _rng.uniform(0, H), _rng.uniform(20, 90),
          _rng.choice([ROCK2, (140, 98, 60), (182, 136, 90)])) for _ in range(70)]


# -- locations -------------------------------------------------------------------------------

def tunnel(d: ImageDraw.ImageDraw, pan: float = 0.0, **_):
    d.rectangle([0, 0, W, H], fill=DARK)
    d.rectangle([0, 120, W, 600], fill=ROCK)
    for (x, y, r, c) in ROCKS:
        xx = (x - pan) % (W + 200) - 100
        if y < 150 or y > 580:
            d.ellipse([xx - r, y - r * 0.6, xx + r, y + r * 0.6], fill=c, outline=LINE, width=3)
    d.rectangle([0, 580, W, H], fill=GROUND)
    wline(d, [(0, 582), (W, 582)], 4)
    for i in range(-1, 8):  # timber supports scroll with the camera
        bx = i * 220 - (pan % 220)
        d.rectangle([bx, 150, bx + 18, 585], fill=TIMBER, outline=LINE, width=3)
        d.rectangle([bx - 12, 138, bx + 30, 158], fill=TIMBER, outline=LINE, width=3)


def shelter(d: ImageDraw.ImageDraw, **_):
    d.rectangle([0, 0, W, H], fill=DARK)
    d.rounded_rectangle([90, 150, W - 90, 600], 30, fill=ROCK, outline=LINE, width=5)
    d.rectangle([95, 585, W - 95, 596], fill=GROUND)


def surface_split(d: ImageDraw.ImageDraw, **_):
    """Sky and ground strip on top (the surface), rock below (where the story is)."""
    d.rectangle([0, 0, W, 140], fill=SKY)
    d.rectangle([0, 120, W, 160], fill=(170, 130, 80))
    wline(d, [(0, 122), (W, 122)], 4)
    d.rectangle([0, 160, W, H], fill=ROCK)
    wline(d, [(0, 160), (W, 160)], 4)


def dark(d: ImageDraw.ImageDraw, **_):
    d.rectangle([0, 0, W, H], fill=NIGHT)


LOCATIONS = {"tunnel": tunnel, "shelter": shelter, "surface_split": surface_split, "dark": dark}


# -- props -----------------------------------------------------------------------------------

def rockfall(img: Image.Image, d: ImageDraw.ImageDraw, lt: float, start: float = 1.0, dur: float = 2.2, x: float = 760, **_):
    fall = ease((lt - start) / dur)
    for i in range(14):
        bx = x + (i % 5) * 110 - 30
        by = -150 + fall * (440 + (i // 5) * 70) - (i * 37) % 90
        d.polygon([(bx, by), (bx + 120, by + 15), (bx + 110, by + 120), (bx - 10, by + 100)],
                  fill=(150 - i * 3, 110 - i * 2, 75 - i * 2), outline=LINE, width=3)


def crate(img, d, lt, x: float = 980, y: float = 470, label: str = "FOOD", value: str = "2 DAYS", **_):
    d.rectangle([x, y, x + 170, y + 115], fill=(150, 108, 62), outline=LINE, width=4)
    d.line([(x, y + 22), (x + 170, y + 22)], fill=LINE, width=3)
    d.text((x + 15, y + 35), label, font=font("display", 22, 700), fill=INK)
    d.text((x + 15, y + 65), value, font=font("display", 22, 700), fill=HELMET)


def tuna(img, d, lt, x: float = 600, y: float = 520, **_):
    d.ellipse([x, y, x + 100, y + 25], fill=(170, 170, 175), outline=LINE, width=3)
    d.rectangle([x, y + 12, x + 100, y + 70], fill=(150, 150, 158), outline=LINE, width=3)
    d.text((x + 12, y + 28), "TUNA", font=font("display", 22, 700), fill=RED)
    sp = math.sin(lt * 3) * 30
    d.line([(x - 40, y - 50 + sp), (x + 40, y + 5)], fill=(200, 200, 205), width=6)
    d.ellipse([x - 52, y - 60 + sp, x - 28, y - 42 + sp], fill=(200, 200, 205), outline=LINE, width=2)


def drill(img, d, lt, x: float = 640, start: float = 0.3, dur: float = 1.6, depth: float = 170, note_at: float = 3.2, **_):
    dy = 150 + ease((lt - start) / dur) * depth
    d.rectangle([x - 20, 0, x + 20, dy], fill=(150, 150, 160), outline=LINE, width=3)
    for k in range(8):
        o = (lt * 120) % 22
        d.line([(x - 20, dy - 20 - k * 22 + o), (x + 20, dy - 30 - k * 22 + o)], fill=(90, 90, 100), width=4)
    d.polygon([(x - 25, dy), (x + 25, dy), (x, dy + 40)], fill=(190, 190, 200), outline=LINE)
    if lt > note_at:
        d.polygon([(x + 28, dy - 10), (x + 90, dy - 4), (x + 84, dy + 46), (x + 22, dy + 40)], fill=(245, 240, 225), outline=LINE)
        d.line([(x + 20, dy + 5), (x + 28, dy)], fill=RED, width=3)


def note_paper(img: Image.Image, d, lt, lines=("Estamos bien en el", "refugio los 33"), y: float = 140, **_):
    paper = Image.new("RGBA", (760, 300), (245, 240, 225, 255))
    p = ImageDraw.Draw(paper)
    for i in range(6):
        p.line([(30, 60 + i * 42), (730, 60 + i * 42)], fill=(200, 210, 230), width=2)
    for i, line in enumerate(lines):
        p.text((50, 70 + i * 80), line, font=font("hand", 50, 700), fill=RED)
    paper = paper.rotate(-4 + ease(lt / 2) * 2, expand=True, resample=Image.BICUBIC)
    sc = 0.85 + 0.12 * ease(lt / 3)
    paper = paper.resize((int(paper.width * sc), int(paper.height * sc)))
    img.alpha_composite(paper, ((W - paper.width) // 2, int(y)))


def label(img, d, lt, text: str = "", x: float = 0, y: float = 0, size: int = 34, color=INK, center: bool = False,
          fade: float = 0.0, **_):
    f = font("body", size, 700)
    a = ease(lt / fade) if fade else 1.0
    col = tuple(int(c * a) for c in (color if isinstance(color, tuple) else tuple(color)))
    if center:
        x = (W - d.textlength(text, font=f)) / 2
    d.text((x, y), text, font=f, fill=col)


def title(img, d, lt, text: str = "", y: float = 200, size: int = 120, color=INK, fade: float = 0.8, **_):
    f = font("display", size, 700)
    a = ease(lt / fade) if fade else 1.0
    col = tuple(int(c * a) for c in (color if isinstance(color, tuple) else tuple(color)))
    d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=col)


def dust(img: Image.Image, d, lt, start: float = 1.0, peak: float = 110, gone: float = 7.0, **_):
    a = ease((lt - start) / 2.2) * (1 - ease((lt - (gone - 3)) / 3))
    if a > 0:
        img.alpha_composite(Image.new("RGBA", img.size, (150, 130, 110, int(peak * a))))


PROPS = {"rockfall": rockfall, "crate": crate, "tuna": tuna, "drill": drill, "note_paper": note_paper,
         "label": label, "title": title, "dust": dust}


def beam(img: Image.Image, lamp, R: float, face: int, length: float = 420, alpha: int = 100):
    from .look import Boil
    alpha = int(alpha * (0.85 + 0.15 * math.sin(Boil.time * 11) * math.sin(Boil.time * 3.7)))
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    o = ImageDraw.Draw(ov)
    lx, ly = lamp
    o.polygon([(lx, ly), (lx + face * length, ly - 110), (lx + face * length, ly + 150)], fill=(255, 232, 150, alpha))
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(18)))


# -- overlays --------------------------------------------------------------------------------

def day_box(img: Image.Image, label_text: str, sub: str | None = None):
    d = ImageDraw.Draw(img)
    f = font("display", 54, 700)
    tw = d.textlength(label_text, font=f)
    d.rounded_rectangle([28, 24, 28 + tw + 44, 106], 10, fill=INK, outline=LINE, width=3)
    d.rectangle([30, 26, 42, 104], fill=RED)
    d.text((56, 30), label_text, font=f, fill=DARK)
    if sub:
        d.text((32, 114), sub, font=font("display", 22, 600), fill=INK, stroke_width=3, stroke_fill=LINE)


def caption_chunks(line: str, max_chars: int = 34, min_chars: int = 14) -> list[str]:
    chunks, cur = [], []
    for w_ in line.split():
        cur.append(w_)
        joined = " ".join(cur)
        if len(joined) > max_chars or (w_.endswith((".", ",", "?", "!")) and len(joined) > min_chars):
            chunks.append(joined)
            cur = []
    if cur:
        chunks.append(" ".join(cur))
    return chunks


def caption(img: Image.Image, line: str, frac: float):
    """Show the chunk of `line` that the narration has reached (frac = 0..1 through the line)."""
    chunks = caption_chunks(line)
    total = sum(len(c) for c in chunks)
    acc, pick = 0, chunks[-1]
    for c in chunks:
        acc += len(c)
        if frac <= acc / total:
            pick = c
            break
    d = ImageDraw.Draw(img)
    f = font("body", 34, 700)
    d.text(((W - d.textlength(pick, font=f)) / 2, H - 78), pick, font=f, fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))


# -- episode 1 additions: surface, shaft, cross-section and rescue props -----------------------

SAND = (214, 170, 110)
HILL = (176, 128, 80)


def desert(d: ImageDraw.ImageDraw, night: bool = False, **_):
    """The surface: sky, a hill with the mine entrance, flat ground at y=560."""
    sky = (30, 36, 64) if night else SKY
    d.rectangle([0, 0, W, 560], fill=sky)
    if night:
        r = random.Random(3)
        for _ in range(60):
            x, y = r.uniform(0, W), r.uniform(0, 330)
            d.ellipse([x - 1.5, y - 1.5, x + 1.5, y + 1.5], fill=(240, 236, 220))
    d.polygon([(560, 560), (860, 250), (1180, 560)], fill=tuple(int(c * (0.55 if night else 1)) for c in HILL), outline=LINE)
    d.chord([800, 470, 920, 600], 180, 360, fill=(20, 16, 14), outline=LINE, width=4)
    d.rectangle([0, 560, W, H], fill=tuple(int(c * (0.5 if night else 1)) for c in SAND))
    wline(d, [(0, 560), (W, 560)], 4)


def shaft(d: ImageDraw.ImageDraw, ladder_top: float = 300, **_):
    """A ventilation chimney seen from the side, with an emergency ladder that stops partway up."""
    d.rectangle([0, 0, W, H], fill=DARK)
    d.rectangle([520, 0, 760, H], fill=ROCK, outline=LINE, width=5)
    for x in (560, 720):
        wline(d, [(x, ladder_top), (x, H)], 6, fill=(120, 120, 128))
    y = H - 20
    while y > ladder_top:
        wline(d, [(560, y), (720, y)], 5, fill=(120, 120, 128))
        y -= 46


def cross_section(d: ImageDraw.ImageDraw, night: bool = False, **_):
    """Surface strip on top, 700 m of rock below, the shelter at the bottom right."""
    d.rectangle([0, 0, W, 120], fill=(30, 36, 64) if night else SKY)
    d.rectangle([0, 100, W, 140], fill=SAND)
    wline(d, [(0, 102), (W, 102)], 4)
    d.rectangle([0, 140, W, H], fill=ROCK2)
    for (x, y, r, c) in ROCKS[:30]:
        if y > 160:
            d.ellipse([x - r * 0.6, y - r * 0.4, x + r * 0.6, y + r * 0.4], fill=c, outline=LINE, width=2)
    d.rounded_rectangle([780, 540, 1120, 630], 16, fill=ROCK, outline=LINE, width=5)
    d.text((800, 500), "SHELTER · ~700 m", font=font("display", 22, 700), fill=INK, stroke_width=3, stroke_fill=LINE)


LOCATIONS.update({"desert": desert, "shaft": shaft, "cross_section": cross_section})


def _path(x0, y0, x1, y1, drift: float, k: float):
    """A drilled path that can wander off course (drift, in px at the bottom)."""
    pts = []
    for i in range(41):
        f = i / 40 * k
        pts.append((x0 + (x1 - x0) * f + drift * f * f, y0 + (y1 - y0) * f))
    return pts


def borehole(img, d, lt, x0: float = 400, x1: float = 900, y1: float = 600, progress: float = 1.0, drift: float = 0.0,
             hit: bool = False, width: int = 6, **_):
    k = max(0.0, min(1.0, progress))
    if k <= 0:
        return
    pts = _path(x0, SURFACE["y"], x1, y1, drift, k)
    d.line(pts, fill=(40, 34, 30), width=width + 6)
    d.line(pts, fill=(255, 220, 120) if hit else (200, 200, 205), width=width)


def rig(img, d, lt, x: float = 300, letter: str = "B", y: float | None = None, **_):
    y = SURFACE["y"] - 18 if y is None else y
    d.polygon([(x - 40, y), (x + 40, y), (x + 8, y - 90), (x - 8, y - 90)], fill=(220, 90, 50), outline=LINE)
    for i in range(1, 4):
        yy = y - i * 22
        d.line([(x - 40 + i * 8, yy), (x + 40 - i * 8, yy)], fill=LINE, width=3)
    if letter:
        d.text((x + 46, y - 70), letter, font=font("display", 40, 700), fill=INK, stroke_width=4, stroke_fill=LINE)


def paloma(img, d, lt, x0: float = 400, x1: float = 900, y1: float = 600, start: float = 0.0, dur: float = 4.0, **_):
    f = ease((lt - start) / dur)
    if f <= 0:
        return
    top = SURFACE["y"]
    px, py = x0 + (x1 - x0) * f, top + (y1 - top) * f
    d.rounded_rectangle([px - 9, py - 34, px + 9, py + 10], 8, fill=(230, 230, 235), outline=LINE, width=3)


def capsule(img, d, lt, x: float = 640, y_top: float | None = None, y_bottom: float = 600, pos: float = 0.0, **_):
    """The rescue capsule on its shaft. pos 0 = at the shelter, 1 = at the surface."""
    y_top = SURFACE["y"] if y_top is None else y_top
    d.line([(x, y_top), (x, y_bottom + 40)], fill=(40, 34, 30), width=48)
    cy = y_bottom - (y_bottom - y_top) * max(0.0, min(1.0, pos))
    d.rounded_rectangle([x - 20, cy - 60, x + 20, cy + 20], 14, fill=(236, 236, 240), outline=LINE, width=4)
    d.rectangle([x - 20, cy - 30, x + 20, cy - 18], fill=RED)


def tents(img, d, lt, xs=(120, 330, 1260 - 170), y: float = 560, **_):
    for i, x in enumerate(xs):
        col = [(70, 120, 170), (190, 110, 60), (110, 150, 90)][i % 3]
        d.polygon([(x - 70, y), (x + 70, y), (x, y - 95)], fill=col, outline=LINE)
        d.polygon([(x - 14, y), (x + 14, y), (x, y - 40)], fill=(30, 26, 24))
    fx = 520
    fl = 1 + 0.15 * math.sin(lt * 9)
    d.polygon([(fx - 26, y), (fx + 26, y), (fx, y - 70 * fl)], fill=(250, 150, 40))
    d.polygon([(fx - 12, y), (fx + 12, y), (fx, y - 38 * fl)], fill=(255, 230, 120))
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([fx - 160, y - 160, fx + 160, y + 60], fill=(255, 170, 60, 70))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))


def heat(img, d, lt, **_):
    for i in range(9):
        x = 160 + i * 120
        pts = [(x + 10 * math.sin(lt * 3 + y / 30 + i), y) for y in range(200, 520, 10)]
        d.line(pts, fill=(255, 200, 140), width=3)


def envelopes(img, d, lt, x: float = 860, y: float = 420, count: int = 3, **_):
    for i in range(count):
        ex, ey = x + i * 70, y - i * 18 + 6 * math.sin(lt * 2 + i)
        d.rectangle([ex, ey, ex + 90, ey + 58], fill=(245, 240, 225), outline=LINE, width=3)
        d.line([(ex, ey), (ex + 45, ey + 32), (ex + 90, ey)], fill=LINE, width=3)


def monitor(img, d, lt, x: float = 380, y: float = 160, w: float = 520, h: float = 360, **_):
    d.rounded_rectangle([x - 18, y - 18, x + w + 18, y + h + 18], 18, fill=(40, 40, 46), outline=LINE, width=5)
    d.rectangle([x, y, x + w, y + h], fill=(70, 96, 80))
    for k in range(0, int(h), 6):
        d.line([(x, y + k), (x + w, y + k)], fill=(62, 86, 72), width=2)
    d.ellipse([x + w - 40, y + 14, x + w - 20, y + 34], fill=RED if int(lt * 2) % 2 else (120, 40, 36))


PROPS.update({"borehole": borehole, "rig": rig, "paloma": paloma, "capsule": capsule, "tents": tents, "heat": heat,
              "envelopes": envelopes, "monitor": monitor})



# -- illustrated background plates --------------------------------------------------------------

from functools import lru_cache as _lru  # noqa: E402
from pathlib import Path as _Path  # noqa: E402

PLATES = _Path(__file__).resolve().parent.parent / "plates"
SURFACE = {"y": 120}  # where the ground surface sits in cross-sections (props read this)
PLATE_SURFACE = {"mine/cross_section": 228}


@_lru(maxsize=32)
def plate_image(name: str) -> Image.Image:
    return Image.open(PLATES / f"{name}.jpg").convert("RGBA")


def shaft_overlay(d: ImageDraw.ImageDraw, ladder_top: float = 300, **_):
    for x in (560, 720):
        wline(d, [(x, ladder_top), (x, H)], 7, fill=(150, 150, 158))
    y = H - 20
    while y > ladder_top:
        wline(d, [(560, y), (720, y)], 6, fill=(150, 150, 158))
        y -= 46


def cross_overlay(d: ImageDraw.ImageDraw, **_):
    d.rounded_rectangle([780, 540, 1120, 630], 16, fill=(120, 84, 52, 235), outline=LINE, width=5)
    d.text((800, 500), "SHELTER · ~700 m", font=font("display", 22, 700), fill=INK, stroke_width=3, stroke_fill=LINE)


OVERLAYS = {"shaft": shaft_overlay, "cross_section": cross_overlay}



def debris(img, d, lt, start: float = 0.5, dur: float = 2.5, x0: float = 600, x1: float = 1280, n: int = 40, **_):
    """Small rocks and grit falling from the ceiling during a collapse."""
    if not start <= lt <= start + dur + 1.0:
        return
    for i in range(n):
        r = random.Random(i * 104729)
        t0 = start + r.uniform(0, dur)
        f = lt - t0
        if f < 0:
            continue
        x = r.uniform(x0, x1) + f * r.uniform(-20, 20)
        y = -20 + 0.5 * 2400 * f * f
        if y > H:
            continue
        s = r.uniform(4, 14)
        pts = [(x + s * math.cos(a) * r.uniform(0.7, 1.2), y + s * math.sin(a) * r.uniform(0.7, 1.2))
               for a in (0.3, 1.6, 2.8, 4.0, 5.3)]
        d.polygon(pts, fill=(120 + r.randint(0, 40), 86 + r.randint(0, 30), 60), outline=LINE)


PROPS["debris"] = debris
