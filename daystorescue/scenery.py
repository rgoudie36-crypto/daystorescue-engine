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


def beam(img: Image.Image, lamp, R: float, face: int, length: float = 420, alpha: int = 60):
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    o = ImageDraw.Draw(ov)
    lx, ly = lamp
    o.polygon([(lx, ly), (lx + face * length, ly - 110), (lx + face * length, ly + 150)], fill=(255, 240, 180, alpha))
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
