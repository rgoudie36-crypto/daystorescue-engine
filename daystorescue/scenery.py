"""Locations (backgrounds), props and overlays. Each is a plain function an episode file names.

A location draws the whole frame behind everyone. A prop draws on top of the location and takes
its own parameters from the episode file. Overlays (day counter, captions) go on last, outside
the camera, so they never shake or zoom."""

from __future__ import annotations

import math
import random

from PIL import Image, ImageDraw, ImageFilter

from .look import (DARK, GROUND, H, HELMET, INK, LINE, NIGHT, RED, ROCK, ROCK2, SKY, TIMBER, W, draw,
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


def tuna(img, d, lt, x: float = 600, y: float = 520, scale: float = 1.0, **_):
    """An open tuna can: inked cylinder, red label band, peeled-back lid, a spoon resting inside."""
    w, h = 110 * scale, 54 * scale
    d.ellipse([x, y + h - 14 * scale, x + w, y + h + 14 * scale], fill=(120, 122, 130), outline=LINE, width=3)
    d.rectangle([x, y, x + w, y + h], fill=(176, 178, 186))
    d.rectangle([x, y + h * 0.28, x + w, y + h * 0.72], fill=(200, 52, 48))
    d.line([(x, y), (x, y + h)], fill=LINE, width=3)
    d.line([(x + w, y), (x + w, y + h)], fill=LINE, width=3)
    d.ellipse([x + w * 0.38, y + h * 0.36, x + w * 0.62, y + h * 0.64], fill=(240, 240, 236), outline=LINE, width=2)
    d.ellipse([x, y - 14 * scale, x + w, y + 14 * scale], fill=(214, 168, 120), outline=LINE, width=3)  # tuna inside
    d.ellipse([x + w * 0.1, y - 9 * scale, x + w * 0.9, y + 9 * scale], fill=(196, 150, 104))
    lid = [(x + w * 0.62, y - 6 * scale), (x + w * 1.05, y - 52 * scale), (x + w * 1.28, y - 40 * scale), (x + w * 0.95, y + 4 * scale)]
    d.polygon(lid, fill=(200, 202, 210), outline=LINE, width=3)
    sp = math.sin(lt * 2.2) * 6 * scale
    d.line([(x + w * 0.35, y - 4 * scale), (x - w * 0.35, y - 70 * scale + sp)], fill=(210, 212, 218), width=int(8 * scale))
    d.line([(x + w * 0.35, y - 4 * scale), (x - w * 0.35, y - 70 * scale + sp)], fill=LINE, width=2)
    d.ellipse([x + w * 0.22, y - 14 * scale, x + w * 0.5, y + 4 * scale], fill=(210, 212, 218), outline=LINE, width=2)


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
    """The miners' note: red marker handwriting on a creased, taped scrap of lined paper."""
    k = img.width / W
    pw, ph = 760, 320
    paper = Image.new("RGBA", (int(pw * k), int(ph * k)), (0, 0, 0, 0))
    p = draw(paper)
    p.k = k  # paper is in layout units too
    r = random.Random(5)
    edge = [(0, 6), (pw * 0.3, 0), (pw * 0.62, 8), (pw, 2), (pw - 4, ph * 0.5), (pw, ph - 6), (pw * 0.55, ph),
            (pw * 0.2, ph - 8), (2, ph), (6, ph * 0.45)]
    p.polygon(edge, fill=(246, 241, 226, 255), outline=LINE, width=4)
    p.line([(pw * 0.52, 4), (pw * 0.5, ph - 4)], fill=(222, 214, 196), width=3)  # fold crease
    for i in range(6):
        yy = 62 + i * 42
        p.line([(26, yy), (pw - 26, yy)], fill=(196, 208, 230), width=2)
    p.line([(64, 14), (64, ph - 14)], fill=(232, 170, 170), width=2)
    f = font("marker", 74, 700)
    for i, line in enumerate(lines):
        p.text((90, 46 + i * 96), line, font=f, fill=(196, 30, 36))
    p.rectangle([pw * 0.42, -8, pw * 0.6, 26], fill=(214, 214, 200, 210), outline=(150, 150, 140))  # tape
    tilt = -4 + ease(lt / 2) * 2
    paper = paper.rotate(tilt, expand=True, resample=Image.BICUBIC)
    sc = 0.86 + 0.1 * ease(lt / 3)
    paper = paper.resize((int(paper.width * sc), int(paper.height * sc)), Image.LANCZOS)
    shadow = Image.new("RGBA", paper.size, (0, 0, 0, 0))
    shadow.putalpha(paper.getchannel("A").point(lambda a: int(a * 0.45)))
    pos = (int((img.width - paper.width) / 2), int(y * k))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10 * k)), (pos[0] + int(10 * k), pos[1] + int(14 * k)))
    img.alpha_composite(paper, pos)


def _fade_in_out(lt: float, fade: float, start: float = 0.0, end: float | None = None, out: float = 0.4) -> float:
    """Opacity 0..1: fades in over `fade` seconds from `start`, and out over `out` seconds before `end`."""
    a = ease((lt - start) / fade) if fade else (1.0 if lt >= start else 0.0)
    if end is not None:
        a *= 1 - ease((lt - (end - out)) / out) if out else (1.0 if lt < end else 0.0)
    return a


def label(img, d, lt, text: str = "", x: float = 0, y: float = 0, size: int = 34, color=INK, center: bool = False,
          fade: float = 0.0, panel: bool = True, start: float = 0.0, end: float | None = None, **_):
    f = font("body", size, 700)
    a = _fade_in_out(lt, fade, start, end)
    if a <= 0:
        return
    col = tuple(color if isinstance(color, tuple) else tuple(color))
    tw = d.textlength(text, font=f)
    if center:
        x = (W - tw) / 2
    if panel:
        pad = size * 0.38
        d.rounded_rectangle([x - pad, y - pad * 0.55, x + tw + pad, y + size * 1.12 + pad * 0.4], size * 0.35,
                            fill=(24, 20, 18, int(200 * a)), outline=(0, 0, 0, int(255 * a)), width=3)
    d.text((x, y), text, font=f, fill=col + (int(255 * a),), stroke_width=0 if panel else 3,
           stroke_fill=(0, 0, 0, int(255 * a)))


def title(img, d, lt, text: str = "", y: float = 200, size: int = 120, color=INK, fade: float = 0.8, start: float = 0.0,
          end: float | None = None, **_):
    f = font("display", size, 700)
    a = _fade_in_out(lt, fade, start, end)
    if a <= 0:
        return
    col = tuple(color if isinstance(color, tuple) else tuple(color)) + (int(255 * a),)
    d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=col, stroke_width=max(2, size // 22),
           stroke_fill=(0, 0, 0, int(255 * a)))


def dust(img: Image.Image, d, lt, start: float = 1.0, peak: float = 110, gone: float = 7.0, **_):
    a = ease((lt - start) / 2.2) * (1 - ease((lt - (gone - 3)) / 3))
    if a > 0:
        img.alpha_composite(Image.new("RGBA", img.size, (150, 130, 110, int(peak * a))))


PROPS = {"rockfall": rockfall, "crate": crate, "tuna": tuna, "drill": drill, "note_paper": note_paper,
         "label": label, "title": title, "dust": dust}


def beam(img: Image.Image, lamp, R: float, face: int, length: float = 420, alpha: int = 110):
    """Head-lamp light: a warm soft cone screened onto the picture so it brightens, never greys."""
    from PIL import ImageChops
    from .look import Boil
    k = img.width / W
    alpha = int(alpha * (0.85 + 0.15 * math.sin(Boil.time * 11) * math.sin(Boil.time * 3.7)))
    ov = Image.new("RGB", img.size, (0, 0, 0))
    o = draw(ov, "RGB")
    lx, ly = lamp
    c = tuple(int(v * alpha / 255) for v in (255, 214, 130))
    o.polygon([(lx, ly), (lx + face * length, ly - 120), (lx + face * length, ly + 160)], fill=c)
    o.ellipse([lx - R * 0.5, ly - R * 0.5, lx + R * 0.5, ly + R * 0.5], fill=tuple(min(255, v * 2) for v in c))
    lit = ImageChops.screen(img.convert("RGB"), ov.filter(ImageFilter.GaussianBlur(22 * k)))
    img.paste(lit.convert("RGBA"))


# -- overlays --------------------------------------------------------------------------------

def day_box(img: Image.Image, label_text: str, sub: str | None = None):
    d = draw(img)
    f = font("display", 54, 700)
    tw = d.textlength(label_text, font=f)
    d.rounded_rectangle([28, 24, 28 + tw + 44, 106], 10, fill=INK, outline=LINE, width=3)
    d.rectangle([30, 26, 42, 104], fill=RED)
    d.text((56, 30), label_text, font=f, fill=DARK)
    if sub:  # a dark translucent backing keeps the date readable over bright plates
        fs = font("display", 22, 600)
        d.rounded_rectangle([26, 110, 32 + d.textlength(sub, font=fs) + 10, 144], 8, fill=(*LINE, 185))
        d.text((32, 114), sub, font=fs, fill=INK, stroke_width=3, stroke_fill=LINE)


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
    d = draw(img)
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
    if k < 0.02:
        return
    pts = _path(x0, SURFACE["y"], x1, y1, drift, k)
    d.line(pts, fill=LINE, width=width + 10, joint="curve")
    d.line(pts, fill=(52, 40, 32), width=width + 4, joint="curve")
    d.line(pts, fill=(255, 214, 110) if hit else (176, 180, 186), width=max(2, width // 2), joint="curve")
    ex, ey = pts[-1]
    d.polygon([(ex - width, ey - 6), (ex + width, ey - 6), (ex, ey + width + 6)], fill=(150, 154, 160), outline=LINE)


def rig(img, d, lt, x: float = 300, letter: str = "B", y: float | None = None, **_):
    y = SURFACE["y"] - 18 if y is None else y
    d.polygon([(x - 40, y), (x + 40, y), (x + 8, y - 90), (x - 8, y - 90)], fill=(220, 90, 50), outline=LINE)
    for i in range(1, 4):
        yy = y - i * 22
        d.line([(x - 40 + i * 8, yy), (x + 40 - i * 8, yy)], fill=LINE, width=3)
    if letter:
        d.text((x + 46, y - 70), letter, font=font("display", 40, 700), fill=INK, stroke_width=4, stroke_fill=LINE)


def _along(x0, y0, x1, y1, f):
    return x0 + (x1 - x0) * f, y0 + (y1 - y0) * f


def _rotated(cx, cy, w, h, ang, rel):
    """Polygon of a w x h box (points given relative 0..1) rotated by ang around (cx, cy)."""
    ca, sa = math.cos(ang), math.sin(ang)
    out = []
    for u, v in rel:
        px, py = (u - 0.5) * w, (v - 0.5) * h
        out.append((cx + px * ca - py * sa, cy + px * sa + py * ca))
    return out


def paloma(img, d, lt, x0: float = 400, x1: float = 900, y1: float = 600, start: float = 0.0, dur: float = 4.0, **_):
    """The supply tube: an orange capsule about 1.5 m long sliding down the borehole."""
    f = ease((lt - start) / dur)
    if f <= 0:
        return
    top = SURFACE["y"]
    cx, cy = _along(x0, top, x1, y1, f)
    ang = math.atan2(y1 - top, x1 - x0) - math.pi / 2
    box = [(0, 0), (1, 0), (1, 1), (0, 1)]
    d.polygon(_rotated(cx, cy, 16, 64, ang, box), fill=(236, 128, 40), outline=LINE, width=3)
    d.polygon(_rotated(cx, cy, 16, 64, ang, [(0, 0.42), (1, 0.42), (1, 0.52), (0, 0.52)]), fill=(255, 236, 200))


def capsule(img, d, lt, x: float = 640, y_top: float | None = None, y_bottom: float = 600, pos: float = 0.0,
            x_top: float | None = None, scale: float = 1.0, shaft: bool = True, **_):
    """The Fénix capsule: a riveted white steel cylinder banded in the Chilean flag's blue and red,
    riding its cable up the rescue shaft. pos 0 = at the shelter, 1 = at the surface."""
    y_top = SURFACE["y"] if y_top is None else y_top
    x_top = x if x_top is None else x_top
    p = max(0.0, min(1.0, pos))
    cx, cy = _along(x, y_bottom, x_top, y_top, p)
    ang = math.atan2(y_top - y_bottom, x_top - x) + math.pi / 2
    if shaft:
        d.line([(x_top, y_top), (x, y_bottom + 30)], fill=LINE, width=int(58 * scale))
        d.line([(x_top, y_top), (x, y_bottom + 30)], fill=(46, 36, 30), width=int(48 * scale))
    d.line([(x_top, y_top - 10), (cx, cy)], fill=(40, 40, 44), width=max(2, int(3 * scale)))  # cable
    w, h = 34 * scale, 104 * scale
    box = [(0, 0.06), (1, 0.06), (1, 1), (0, 1)]
    d.polygon(_rotated(cx, cy, w, h, ang, box), fill=(240, 240, 244), outline=LINE, width=max(2, int(3 * scale)))
    d.polygon(_rotated(cx, cy, w, h, ang, [(0, 0.16), (1, 0.16), (1, 0.27), (0, 0.27)]), fill=(214, 50, 52), outline=LINE)
    d.polygon(_rotated(cx, cy, w, h, ang, [(0, 0.78), (1, 0.78), (1, 0.9), (0, 0.9)]), fill=(44, 82, 170), outline=LINE)
    d.polygon(_rotated(cx, cy, w, h, ang, [(0.25, 0.38), (0.75, 0.38), (0.75, 0.66), (0.25, 0.66)]), fill=(60, 70, 84), outline=LINE)
    for v in (0.12, 0.33, 0.72, 0.95):
        for u in (0.15, 0.85):
            rx, ry = _rotated(cx, cy, w, h, ang, [(u, v)])[0]
            d.ellipse([rx - 1.6 * scale, ry - 1.6 * scale, rx + 1.6 * scale, ry + 1.6 * scale], fill=(150, 150, 156))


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
    draw(glow).ellipse([fx - 160, y - 160, fx + 160, y + 60], fill=(255, 170, 60, 70))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40 * img.width / W)))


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
PLATE_SURFACE = {"mine/cross_section": 228, "mine/cross_rigs": 298}
# ambient light per plate, applied to the characters so they sit in the scene's light
PLATE_TINT = {"mine/camp_night": (0.78, 0.76, 0.92), "mine/rescue_night": (0.74, 0.78, 0.96), "mine/winch_night": (0.76, 0.8, 0.98),
              "mine/tunnel": (1.0, 0.9, 0.78), "mine/tunnel_collapsed": (0.98, 0.88, 0.76), "mine/shelter": (1.0, 0.92, 0.8),
              "mine/shelter_breakthrough": (1.0, 0.93, 0.82), "mine/shaft": (0.86, 0.8, 0.72), "mine/shaft_ladder": (0.86, 0.8, 0.72),
              "mine/shaft_ladder_collapsed": (0.84, 0.78, 0.7), "mine/command_tent": (0.9, 0.92, 0.86),
              "mine/drill_day": (1.0, 0.97, 0.92), "mine/mine_day": (1.0, 0.98, 0.94)}


@_lru(maxsize=48)
def plate_image(name: str, size: tuple[int, int] = (W, H)) -> Image.Image:
    im = Image.open(PLATES / f"{name}.jpg").convert("RGBA")
    return im if im.size == size else im.resize(size, Image.LANCZOS)


@_lru(maxsize=8)
def plate_blur(name: str, radius: float) -> Image.Image:
    """A plate softened (layout px of blur), to sit behind a source card."""
    im = plate_image(name)
    return im.filter(ImageFilter.GaussianBlur(radius * im.width / W))


@_lru(maxsize=16)
def plate_dim(name: str, size: tuple[int, int], dim: float) -> Image.Image:
    """A plate darkened and softened, to sit behind title cards."""
    im = plate_image(name, size).filter(ImageFilter.GaussianBlur(6 * size[0] / W))
    return Image.blend(Image.new("RGBA", size, (12, 10, 9, 255)), im, dim)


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



def warm(img, d, lt, strength: float = 0.5, **_):
    """Heat: an amber vignette closing in from the edges, breathing slowly."""
    k = img.width / W
    a = strength * (0.85 + 0.15 * math.sin(lt * 1.3))
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw(ov).ellipse([-200, -160, W + 200, H + 160], fill=(0, 0, 0, 0), outline=(255, 130, 40, int(150 * a)), width=260)
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(70 * k)))


def screen_feed(img, d, lt, x0: float = 524, y0: float = 304, x1: float = 744, y1: float = 476, **_):
    """The first camera feed from the shelter: grainy grey-green video of miners crowding the lens."""
    from .rig import figure_clip
    k = img.width / W
    layer = Image.new("RGBA", img.size, (70, 96, 80, 255))
    ld = draw(layer)
    for i, (fx, fh, ex) in enumerate(((x0 + 60, 340, "happy"), (x0 + 150, 300, "shock"), (x0 + 105, 420, "happy"))):
        figure_clip(ld, fx, y1 + fh * 0.62, fh, "jump", lt * 0.6 + i, face=1 if i % 2 else -1, expr=ex)
    g = layer.convert("L").convert("RGB")
    tint = Image.merge("RGB", (g.getchannel(0).point(lambda v: int(v * 0.62)), g.getchannel(0).point(lambda v: int(v * 0.95)),
                               g.getchannel(0).point(lambda v: int(v * 0.7))))
    box = tuple(int(v * k) for v in (x0, y0, x1, y1))
    crop = tint.crop(box).convert("RGBA")
    sl = draw(crop)
    sl.k = k
    for yy in range(0, int(y1 - y0), 4):
        sl.line([(0, yy), (x1 - x0, yy)], fill=(0, 0, 0, 60), width=1)
    img.alpha_composite(crop, box[:2])
    d.rectangle([x0, y0, x1, y1], outline=LINE, width=4)
    if int(lt * 2) % 2:
        d.ellipse([x1 - 24, y0 + 10, x1 - 12, y0 + 22], fill=(230, 40, 40))


PROPS.update({"warm": warm, "screen_feed": screen_feed})



def solar_still(img, d, lt, x: float = 900, y: float = 520, scale: float = 1.0, **_):
    """An inflatable solar still: a clear dome on an orange float ring; sun heats seawater on a dark
    wick inside, fresh water condenses on the dome and runs down to a pouch underneath."""
    s = scale
    bob = math.sin(lt * 1.6) * 4 * s
    yb = y + bob
    d.ellipse([x - 80 * s, yb + 18 * s, x + 80 * s, yb + 52 * s], fill=(236, 120, 40), outline=LINE, width=4)
    d.chord([x - 66 * s, yb - 96 * s, x + 66 * s, yb + 56 * s], 180, 360, fill=(214, 236, 246, 150), outline=LINE, width=4)
    d.chord([x - 30 * s, yb - 10 * s, x + 30 * s, yb + 34 * s], 180, 360, fill=(40, 40, 46, 210))
    d.arc([x - 50 * s, yb - 80 * s, x + 30 * s, yb + 30 * s], 200, 250, fill=(255, 255, 255), width=3)
    for i in range(8):
        side = -1 if i % 2 else 1
        dy = (lt * 20 + i * 11) % (60 * s)
        px = x + side * (24 + dy * 0.55) * s
        py = yb - 62 * s + dy
        d.ellipse([px - 3 * s, py - 4 * s, px + 3 * s, py + 4 * s], fill=(120, 190, 240), outline=LINE, width=1)
    d.line([(x + 78 * s, yb + 36 * s), (x + 200 * s, yb + 66 * s)], fill=(230, 230, 220), width=3)  # tether


def spear(img, d, lt, x: float = 560, y: float = 600, angle: float = -0.25, scale: float = 1.0, **_):
    """The short spear gun from the emergency kit."""
    s = scale
    ca, sa = math.cos(angle), math.sin(angle)
    def P(u, v):
        return (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s)
    d.line([P(0, 0), P(240, 0)], fill=LINE, width=int(10 * s))
    d.line([P(0, 0), P(240, 0)], fill=(150, 154, 162), width=int(6 * s))
    d.polygon([P(240, -9), P(270, 0), P(240, 9)], fill=(190, 194, 200), outline=LINE)
    d.polygon([P(-10, -12), P(70, -12), P(70, 14), P(30, 40), P(14, 40), P(-10, 14)], fill=(60, 54, 50), outline=LINE, width=3)
    d.line([P(70, -12), P(150, -2)], fill=(210, 80, 60), width=int(4 * s))


def flare(img, d, lt, x0: float = 700, y0: float = 600, x1: float = 860, y1: float = 140, start: float = 0.5, dur: float = 2.2,
          **_):
    """A distress flare: a red streak arcing up and a burning star that hangs, then fades."""
    k = img.width / W
    f = (lt - start) / dur
    if f <= 0:
        return
    f2 = min(1.0, f)
    pts = [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * (1 - (1 - u) ** 2)) for u in [i / 30 * f2 for i in range(31)]]
    d.line(pts, fill=(255, 140, 90, 200), width=4, joint="curve")
    fx, fy = pts[-1]
    life = max(0.0, 1.0 - max(0.0, f - 1.0) / 1.5)
    if life <= 0:
        return
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw(glow).ellipse([fx - 90, fy - 90, fx + 90, fy + 90], fill=(255, 60, 40, int(150 * life)))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(30 * k)))
    d.ellipse([fx - 9, fy - 9, fx + 9, fy + 9], fill=(255, 236, 210, int(255 * life)))


def rain(img, d, lt, n: int = 160, slant: float = 0.25, alpha: int = 110, **_):
    for i in range(n):
        r = random.Random(i * 92821)
        x = (r.uniform(-200, W + 200) + lt * 900 * slant) % (W + 400) - 200
        y = (r.uniform(0, H) + lt * r.uniform(800, 1100)) % (H + 60) - 30
        ln = r.uniform(20, 40)
        d.line([(x, y), (x - ln * slant, y + ln)], fill=(220, 230, 240, alpha), width=2)


def tally(img, d, lt, count=10, x: float = 820, y: float = 470, **_):
    """Scratched tally marks counting days, five to a group."""
    n = int(count)
    for i in range(n):
        g, j = divmod(i, 5)
        gx = x + g * 64
        if j < 4:
            d.line([(gx + j * 12, y), (gx + j * 12 + 3, y + 46)], fill=LINE, width=5)
        else:
            d.line([(gx - 6, y + 36), (gx + 46, y + 8)], fill=(200, 50, 44), width=5)


PROPS.update({"solar_still": solar_still, "spear": spear, "flare": flare, "rain": rain, "tally": tally})
PLATE_TINT.update({"sea/sloop_storm": (0.72, 0.78, 0.92), "sea/cabin_flood": (0.9, 0.86, 0.78), "sea/raft_storm": (0.8, 0.84, 0.9),
                   "sea/raft_inside": (1.0, 0.96, 0.9), "sea/ship_night": (0.68, 0.74, 0.95), "sea/island_night": (0.68, 0.74, 0.95),
                   "sea/squall": (0.82, 0.86, 0.92), "sea/fishing_boat": (1.0, 0.98, 0.92), "sea/birds": (1.0, 0.97, 0.9)})

PLATE_TINT.update({"jungle/floor": (0.9, 0.98, 0.86), "jungle/wreck": (0.9, 0.98, 0.86), "jungle/rain": (0.74, 0.84, 0.86),
                   "jungle/shelter": (0.88, 0.96, 0.84), "jungle/camp": (0.86, 0.92, 0.86), "jungle/clearing": (1.0, 0.98, 0.86)})


# -- episode 4: Tham Luang cave ---------------------------------------------------------------------

# the route from the entrance (left) to the ledge (right), in layout pixels; the dips hold the sumps
CAVE_ROUTE = [(120, 250), (190, 286), (270, 312), (370, 300), (450, 352), (540, 430), (630, 438), (700, 372),
              (770, 330), (850, 392), (930, 452), (1010, 420), (1070, 350), (1110, 332), (1150, 318)]
CAVE_MARKS = {"ENTRANCE": 0.0, "CHAMBER 3": 0.21, "PATTAYA BEACH": 0.83, "THE LEDGE": 1.0}


def _route_lengths():
    seg = [math.dist(a, b) for a, b in zip(CAVE_ROUTE, CAVE_ROUTE[1:])]
    return seg, sum(seg)


def route_point(f: float):
    """The point a fraction f (0..1) of the way along the cave route."""
    seg, total = _route_lengths()
    s = max(0.0, min(1.0, f)) * total
    for (a, b), L in zip(zip(CAVE_ROUTE, CAVE_ROUTE[1:]), seg):
        if s <= L:
            u = s / L if L else 0
            return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
        s -= L
    return CAVE_ROUTE[-1]


def cave_map(img, d, lt, water: float = 360, progress: float = 0.0, trail: bool = True, marks=None,
             dot_color=(246, 200, 40), fade: float = 0.6, **_):
    """Side-on cutaway of the cave under the mountain: the passage in dark rock, flooded wherever it
    dips below the water line, and an optional dot travelling from the entrance toward the ledge."""
    dot_color = tuple(dot_color)
    a = ease(lt / fade) if fade else 1.0
    k = img.width / W
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = draw(layer)
    # mountain and rock body
    ridge = [(0, 210), (90, 150), (220, 120), (360, 70), (520, 110), (640, 60), (780, 96), (930, 52), (1080, 104),
             (1200, 84), (1280, 130), (1280, 720), (0, 720)]
    ld.polygon(ridge, fill=(112, 84, 58, 235), outline=LINE, width=4)
    ld.line(ridge[:-2], fill=(70, 120, 58), width=16)  # jungle on the ridge
    for i in range(1, 5):  # rock strata
        y = 220 + i * 90
        ld.line([(0, y), (420, y - 14), (860, y + 10), (1280, y - 8)], fill=(96, 72, 50, 200), width=3)
    # the passage
    tun = Image.new("L", img.size, 0)
    tdr = draw(tun, "L")
    tdr.line(CAVE_ROUTE, fill=255, width=40, joint="curve")
    for p in CAVE_ROUTE:
        tdr.ellipse([p[0] - 20, p[1] - 20, p[0] + 20, p[1] + 20], fill=255)
    dark = Image.new("RGBA", img.size, (30, 24, 22, 255))
    layer.paste(dark, (0, 0), tun)
    # floodwater: the passage below the water line
    wmask = Image.new("L", img.size, 0)
    draw(wmask, "L").rectangle([0, water, W, H], fill=255)
    from PIL import ImageChops
    wm = ImageChops.multiply(wmask, tun)
    layer.paste(Image.new("RGBA", img.size, (54, 120, 186, 255)), (0, 0), wm)
    ld.line(CAVE_ROUTE, fill=(0, 0, 0, 0), width=1)
    # outline the passage
    edge = tun.filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 40 else 0)
    layer.paste(Image.new("RGBA", img.size, LINE + (255,)), (0, 0), edge)
    # entrance mouth and the ledge
    ld.ellipse([90, 222, 150, 278], fill=(14, 12, 10), outline=LINE, width=4)
    lx, ly = CAVE_ROUTE[-1]
    ld.polygon([(lx - 40, ly + 16), (lx + 30, ly + 4), (lx + 40, ly + 20), (lx - 36, ly + 26)], fill=(150, 112, 70),
               outline=LINE, width=3)
    # labels
    f = font("body", 22, 700)
    for name, at_f in (marks or CAVE_MARKS).items():
        x, y = route_point(at_f)
        tw = ld.textlength(name, font=f)
        ty = y - 58 if name != "THE LEDGE" else y - 62
        ld.text((min(W - tw - 70, max(70, x - tw / 2)), ty), name, font=f, fill=INK, stroke_width=4, stroke_fill=LINE)
    # the travelling dot
    if progress > 0:
        if trail:
            pts = [route_point(progress * i / 40) for i in range(41)]
            ld.line(pts, fill=dot_color + (200,), width=6)
        x, y = route_point(progress)
        r = 11 + 2 * math.sin(lt * 6)
        ld.ellipse([x - r, y - r, x + r, y + r], fill=dot_color, outline=LINE, width=4)
    if a < 1:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(layer)


def water_rise(img, d, lt, level: float = 720, color=(92, 78, 58), alpha: int = 170, **_):
    """Muddy floodwater filling the frame from the bottom up to `level`, with a moving surface line."""
    k = img.width / W
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = draw(layer)
    pts = [(x, level + 5 * math.sin(x / 60 + lt * 2.4)) for x in range(0, W + 41, 40)]
    col = tuple(color)
    ld.polygon(pts + [(W, H), (0, H)], fill=col + (alpha,))
    ld.line(pts, fill=(230, 220, 196, 200), width=4)
    for i in range(14):  # foam flecks riding the surface
        r = random.Random(i * 31)
        x = (r.uniform(0, W) + lt * r.uniform(20, 50)) % W
        y = level + 4 * math.sin(x / 60 + lt * 2.4) + r.uniform(4, 30)
        ld.ellipse([x - 6, y - 2, x + 6, y + 2], fill=(236, 228, 210, 150))
    img.alpha_composite(layer)


def bubbles(img, d, lt, x: float = 640, y: float = 600, n: int = 18, spread: float = 120, **_):
    """Exhaled air rising through dark water."""
    for i in range(n):
        r = random.Random(i * 97)
        ph = (lt * r.uniform(0.25, 0.5) + r.random()) % 1.0
        bx = x + r.uniform(-spread, spread) + 10 * math.sin(lt * 2 + i)
        by = y - ph * 520
        s = r.uniform(3, 9) * (0.6 + ph * 0.6)
        d.ellipse([bx - s, by - s, bx + s, by + s], outline=(220, 236, 246, int(200 * (1 - ph))), width=2)


PROPS.update({"cave_map": cave_map, "water_rise": water_rise, "bubbles": bubbles})
PLATE_TINT.update({"cave/passage": (1.0, 0.9, 0.76), "cave/ledge": (0.62, 0.68, 0.86), "cave/ledge_lit": (0.86, 0.88, 0.94),
                   "cave/flooding": (0.74, 0.8, 0.9), "cave/camp_night": (0.78, 0.8, 0.94), "cave/exit_night": (0.78, 0.82, 0.96),
                   "cave/chamber3": (0.94, 0.86, 0.74), "cave/sump": (0.82, 0.8, 0.82), "cave/pattaya": (0.76, 0.8, 0.94),
                   "cave/stretcher": (0.98, 0.88, 0.74), "cave/slope": (0.94, 0.84, 0.74), "cave/storm": (0.78, 0.84, 0.9),
                   "cave/vigil": (0.86, 0.9, 0.9), "cave/ambulances": (0.74, 0.76, 0.96), "cave/memorial": (1.0, 0.9, 0.82),
                   "cave/surge": (0.8, 0.82, 0.9), "cave/underwater": (0.86, 0.74, 0.6)})


# -- episode 5: the Andes ---------------------------------------------------------------------------

def snowfall(img, d, lt, n: int = 140, wind: float = 30, alpha: int = 200, size: float = 1.0, **_):
    """Snowflakes drifting down; `wind` pushes them sideways (px per second), a blizzard is high n and wind."""
    for i in range(n):
        r = random.Random(i * 7349)
        sp = r.uniform(30, 90)
        x = (r.uniform(-200, W + 200) + lt * wind * r.uniform(0.6, 1.4) + 12 * math.sin(lt * r.uniform(0.6, 1.6) + i)) % (W + 200) - 100
        y = (r.uniform(0, H) + lt * sp) % (H + 20) - 10
        s = r.uniform(1.2, 3.4) * size
        d.ellipse([x - s, y - s, x + s, y + s], fill=(250, 252, 255, int(alpha * r.uniform(0.5, 1.0))))


PROPS.update({"snowfall": snowfall})
PLATE_TINT.update({"andes/interior": (0.86, 0.9, 1.0), "andes/interior_night": (0.62, 0.68, 0.86), "andes/buried": (0.8, 0.86, 1.0),
                   "andes/wreck": (0.95, 0.97, 1.0), "andes/blizzard": (0.82, 0.86, 0.94), "andes/avalanche": (0.66, 0.72, 0.9),
                   "andes/rock_night": (0.62, 0.66, 0.86), "andes/tail_inside": (0.86, 0.86, 0.9), "andes/river": (0.86, 0.8, 0.86),
                   "andes/climb": (0.92, 0.95, 1.0), "andes/summit": (0.95, 0.97, 1.0), "andes/memorial": (1.0, 0.94, 0.82)})


# -- painted style (episode 6 on) ------------------------------------------------------------------

def note(img, d, lt, text: str = "Dramatized illustrations", x: float | None = None, y: float = 676, size: int = 18,
         fade: float = 0.6, start: float = 0.0, end: float | None = 6.0, **_):
    """A small, quiet disclosure line (bottom right by default): no panel, light text with a soft outline."""
    a = _fade_in_out(lt, fade, start, end, out=0.8)
    if a <= 0:
        return
    f = font("body", size, 500)
    tw = d.textlength(text, font=f)
    x = W - tw - 34 if x is None else x
    d.text((x, y), text, font=f, fill=(236, 230, 218, int(215 * a)), stroke_width=2, stroke_fill=(0, 0, 0, int(150 * a)))


def flicker(img, d, lt, strength: float = 0.12, speed: float = 1.0, color=(255, 214, 160), seed: int = 0, **_):
    """Unsteady light: the whole frame brightens warm and dips dark, like firelight or sun through moving cloud."""
    s = lt * speed + seed * 1.7
    n = 0.55 * math.sin(s * 7.3) + 0.3 * math.sin(s * 13.1 + 1.3) + 0.15 * math.sin(s * 23.7 + 0.4)
    if n >= 0:
        img.alpha_composite(Image.new("RGBA", img.size, tuple(color)[:3] + (int(110 * strength * n),)))
    else:
        img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(255 * strength * -n))))


def motes(img, d, lt, n: int = 40, color=(255, 232, 190), alpha: int = 120, rise: float = 8.0, size: float = 1.0, **_):
    """Dust hanging in a beam of light, drifting slowly."""
    col = tuple(color)[:3]
    for i in range(n):
        r = random.Random(i * 7919 + 3)
        x = (r.uniform(0, W) + lt * r.uniform(-10, 10) + 6 * math.sin(lt * r.uniform(0.3, 0.9) + i)) % W
        y = (r.uniform(0, H) - lt * r.uniform(0.3, 1.0) * rise) % H
        s = r.uniform(0.8, 2.4) * size
        a = int(alpha * (0.55 + 0.45 * math.sin(lt * r.uniform(0.5, 1.5) + i)))
        d.ellipse([x - s, y - s, x + s, y + s], fill=col + (max(0, a),))


def haze(img, d, lt, color=(214, 170, 120), alpha: int = 40, **_):
    """A flat wash of dusty air (heat haze in the desert)."""
    img.alpha_composite(Image.new("RGBA", img.size, tuple(color)[:3] + (int(alpha),)))


PROPS.update({"note": note, "flicker": flicker, "motes": motes, "haze": haze})
