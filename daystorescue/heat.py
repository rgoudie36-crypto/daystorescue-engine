"""The "Body heat" print look: flat opaque inks, one calm colour family per picture, and one warm colour that only
living people carry. Pillow and numpy only.

A picture is a stack of separate layers (sky, ground, people, near snow) painted larger than the frame. The people are
drawings and hold still; the camera moves through the layers and the weather moves, both at the full frame rate.

Figures are indexed PNGs (assets/heat/<episode>/): 0 ground, 1 skin, 2 shaded skin, 3 ink, 4 coat, 5 trousers,
6 thing held or worn. They are re-cut at the size they are drawn, so their edges stay clean at any scale.
"""

from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets" / "heat"
W, H, SS = 1080, 1920, 2
RES, PAD = 1.5, 130  # layers are painted at this many pixels per frame pixel, with this much spare round the frame
CW, CH = round((W + 2 * PAD) * RES), round((H + 2 * PAD) * RES)


def rgb(s: str) -> tuple[int, int, int]:
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


GLOW, GLOW2, CREAM = rgb("ff8648"), rgb("d8573f"), rgb("fce9cd")
_BLUE = dict(ink="0b1030", dark="1b2256", sea="26357a", sea2="34488f", sky="3f57a0", pale="6f8cc6", foam="b4c8e6")
_PLUM = dict(ink="1d0a2e", dark="3a1748", sea="4d2560", sea2="67366f", sky="7a3f78", pale="b0688f", foam="e0a9b4")
BLUE = {k: rgb(v) for k, v in _BLUE.items()}  # alone, or in danger
PLUM = {k: rgb(v) for k, v in _PLUM.items()}  # safe, with someone


def mix(a: tuple, b: tuple, k: float) -> tuple[int, int, int]:
    return tuple(round(x + (y - x) * k) for x, y in zip(a, b))


def palette(k: float) -> dict:
    """0 = blue, 1 = plum, in between = on the way to safety."""
    return {n: mix(BLUE[n], PLUM[n], k) for n in BLUE}


class Cut:
    """One mask over a layer, in frame coordinates, drawn at double size and scaled down for clean edges."""

    def __init__(self):
        self.im = Image.new("L", (CW * SS, CH * SS), 0)
        self.d = ImageDraw.Draw(self.im)

    def poly(self, pts, f=255):
        k = RES * SS
        self.d.polygon([((x + PAD) * k, (y + PAD) * k) for x, y in pts], fill=f)
        return self

    def ell(self, x, y, a, b, f=255):
        k = RES * SS
        self.d.ellipse([(x - a + PAD) * k, (y - b + PAD) * k, (x + a + PAD) * k, (y + b + PAD) * k], fill=f)
        return self

    def gouge(self, x, y, length, width, ang, bend=0.0, f=255):
        """One knife stroke centred on (x, y): thin, thick, thin."""
        t = np.linspace(0, 1, 9)
        a = ang + bend * (t - 0.5)
        px, py = np.cumsum(np.cos(a)) * length / 9, np.cumsum(np.sin(a)) * length / 9
        px, py = x + px - px.mean(), y + py - py.mean()
        q = np.sin(np.pi * t ** 0.75) ** 0.8 * width / 2
        nx, ny = -np.sin(a) * q, np.cos(a) * q
        return self.poly(list(zip(px + nx, py + ny)) + list(zip(px - nx, py - ny))[::-1], f)

    def mask(self) -> Image.Image:
        return self.im.reduce(SS)


def ink(im: Image.Image, mask, colour, at=(0, 0)) -> None:
    im.paste((*colour, 255)[:len(im.getbands())], tuple(at), mask.mask() if isinstance(mask, Cut) else mask)


def sheet(colour=None) -> Image.Image:
    """An empty layer: clear, or one flat ink."""
    return Image.new("RGBA", (CW, CH), (*colour, 255) if colour else (0, 0, 0, 0))


def _blur(a: np.ndarray, r: int) -> np.ndarray:
    """Two box blurs of radius `r`."""
    a = a.astype(np.float64)
    for ax in (0, 1, 0, 1):
        pad = [(0, 0), (0, 0)]
        pad[ax] = (r + 1, r)
        c = np.cumsum(np.pad(a, pad, mode="edge"), axis=ax)
        n = a.shape[ax]
        a = (np.take(c, range(2 * r + 1, n + 2 * r + 1), ax) - np.take(c, range(n), ax)) / (2 * r + 1)
    return a.astype(np.float32)


@lru_cache(None)
def noise(w: int, h: int, cell: int, seed: int) -> np.ndarray:
    """Smooth value noise, 0 to 1."""
    r = np.random.default_rng(seed).random((h // cell + 3, w // cell + 3)).astype(np.float32)
    big = Image.fromarray(r).resize(((w // cell + 3) * cell, (h // cell + 3) * cell), Image.BICUBIC)
    return np.clip(np.asarray(big)[cell // 2:cell // 2 + h, cell // 2:cell // 2 + w], 0, 1)


@lru_cache(None)
def _grain() -> np.ndarray:
    r = np.random.default_rng(7)
    fine = r.normal(0, 1, (H, W)).astype(np.float32)
    fine = _blur(fine, 1) * 2
    return 1 + 0.030 * fine[..., None] + 0.035 * (noise(W, H, 240, 9)[..., None] - 0.5)


def press(im: Image.Image) -> Image.Image:
    """The paper: a light still grain over the finished picture."""
    return Image.fromarray(np.clip(np.asarray(im.convert("RGB"), np.float32) * _grain(), 0, 255).astype(np.uint8))


@lru_cache(8)
def _source(path: str) -> np.ndarray:
    return np.asarray(Image.open(path))


@lru_cache(12)  # a walk has a new drawing every frame, and each is several megabytes
def _classes(path: str, scale: float, flip: bool, rot: float):
    """Each ink of a figure at `scale`, as masks on a tight patch, and the patch's offset from the source's corner."""
    a = _source(path)
    if flip:
        a = a[:, ::-1]
    h, w = a.shape
    co, si = math.cos(rot), math.sin(rot)
    ax, ay = w / 2, h  # turn about the feet
    corners = [((x - ax) * co - (y - ay) * si, (x - ax) * si + (y - ay) * co) for x in (0, w) for y in (0, h)]
    x0, y0 = min(c[0] for c in corners) * scale - 4, min(c[1] for c in corners) * scale - 4
    pw = math.ceil(max(c[0] for c in corners) * scale + 4 - x0)
    ph = math.ceil(max(c[1] for c in corners) * scale + 4 - y0)
    k = 1 / (scale * SS)
    soft = max(1.6, 0.45 / (scale * SS))
    # only the part of the sheet with somebody on it, moved by whole pixels so that nothing shifts
    ys, xs = np.nonzero(a.any(1))[0], np.nonzero(a.any(0))[0]
    edge = math.ceil(4 * soft) + 3
    l, u, r, d = max(0, xs[0] - edge), max(0, ys[0] - edge), min(w, xs[-1] + 1 + edge), min(h, ys[-1] + 1 + edge)
    a, ax, ay = a[u:d, l:r], ax - l, ay - u
    corners = [((x - ax) * co - (y - ay) * si, (x - ax) * si + (y - ay) * co) for x in (0, r - l) for y in (0, d - u)]
    dx = max(0, math.floor(min(c[0] for c in corners) * scale - 4 - x0))
    dy = max(0, math.floor(min(c[1] for c in corners) * scale - 4 - y0))
    pw = min(pw - dx, math.ceil(max(c[0] for c in corners) * scale + 4 - x0 - dx))
    ph = min(ph - dy, math.ceil(max(c[1] for c in corners) * scale + 4 - y0 - dy))
    x0, y0 = x0 + dx, y0 + dy
    m = (co * k, si * k, ax + (x0 * co + y0 * si) / scale, -si * k, co * k, ay + (-x0 * si + y0 * co) / scale)
    best, idx = None, None
    for i in range(7):
        if i and not (a == i).any():
            continue
        c = Image.fromarray(((a == i) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(soft))
        v = np.asarray(c.transform((pw * SS, ph * SS), Image.AFFINE, m, Image.BICUBIC, fillcolor=255 if i == 0 else 0))
        if best is None:
            best, idx = v.copy(), np.zeros(v.shape, np.uint8)
        else:
            up = v > best
            best[up], idx[up] = v[up], i
    masks = [Image.fromarray(((idx == i) * 255).astype(np.uint8)).resize((pw, ph), Image.BOX) for i in range(7)]
    body = Image.fromarray(((idx > 0) * 255).astype(np.uint8)).resize((pw, ph), Image.BOX)
    return masks, body, (x0, y0)


class Figure:
    """A person placed with the middle of their feet at (x, y) of the frame. `inks` maps class number to colour. `at`,
    `scale` and `floor` are kept in layer pixels. `hips`: how far down the figure (0 to 1) the legs begin, for one who stands."""

    def __init__(self, name: str, x: float, y: float, scale: float, inks: dict, flip=False, rot=0.0,
                 floor: float | None = None, hips: float | None = None):
        self.masks, self.body, (ox, oy) = _classes(str(ASSETS / f"{name}.png"), round(scale * RES, 4), flip, round(rot, 4))
        self.at = (round((x + PAD) * RES + ox), round((y + PAD) * RES + oy))
        self.inks, self.scale, self.hips = inks, scale * RES, hips
        self.floor = None if floor is None else (floor + PAD) * RES

    def draw(self, im: Image.Image) -> None:
        ink(im, self.body, self.inks[3], self.at)
        for i in (1, 2, 4, 5, 6):
            ink(im, self.masks[i], self.inks[i], self.at)


def _near(m: np.ndarray):
    """Distance to the nearest body point and the way there, by jump flooding."""
    h, w = m.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    X, Y = np.where(m, xx, -1e5).astype(np.float32), np.where(m, yy, -1e5).astype(np.float32)
    D = (X - xx) ** 2 + (Y - yy) ** 2
    st = 1 << max(0, math.ceil(math.log2(max(h, w))) - 1)

    def cut(d, n):
        return slice(max(0, d), min(n, n + d)), slice(max(0, -d), min(n, n - d))

    while st >= 1:
        for dy in (-st, 0, st):
            for dx in (-st, 0, st):
                if (dx == dy == 0) or abs(dy) >= h or abs(dx) >= w:
                    continue
                (ya, yb), (xa, xb) = cut(dy, h), cut(dx, w)
                x2, y2 = np.full_like(X, -1e5), np.full_like(Y, -1e5)
                x2[ya, xa], y2[ya, xa] = X[yb, xb], Y[yb, xb]
                d = (x2 - xx) ** 2 + (y2 - yy) ** 2
                q = d < D
                X[q], Y[q], D[q] = x2[q], y2[q], d[q]
        st //= 2
    return np.sqrt(D), xx - X, yy - Y


def _smooth(x: np.ndarray) -> np.ndarray:
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


class Warmth:
    """A glow: `masks(k)` gives its two steps as masks, `k` a little above or below 1 lets it swell or draw in."""

    def __init__(self, field, slope, there, at):
        self.field, self.slope, self.there, self.at = field, slope, there, at

    def masks(self, k: float = 1.0):
        return [Image.fromarray((np.clip((v * k - self.field) / (self.slope * RES) + 0.5, 0, 1) * self.there * 255).astype(np.uint8))
                for v in (1.0, 0.58)]


def warmth(figs, lee: float, deep: float = 60, join: float = 0.0, seed: int = 1) -> Warmth:
    """The glow of the people in `figs`. It follows the body's own outline: full on the sheltered side (`lee`, the way
    the wind blows, radians, y down), over the head and shoulders and into the hollows between them, then thinning
    smoothly to nothing on the side the wind hits. None between the legs, and nothing below a figure's `floor`.
    `join` (0 to 1) lets two people's glows meet when they are close."""
    q = 4
    deep *= RES
    pad = round(deep * 2.2 + 12)
    x0 = min(f.at[0] for f in figs) - pad
    y0 = min(f.at[1] for f in figs) - pad
    x1 = max(f.at[0] + f.body.width for f in figs) + pad
    y1 = max(f.at[1] + f.body.height for f in figs) + pad
    w, h = math.ceil((x1 - x0) / q), math.ceil((y1 - y0) / q)
    lx, ly = math.cos(lee), math.sin(lee)
    cx, cy = lx, ly - 0.75  # the middle of the warm side: between the shelter and straight up
    cx, cy = cx / math.hypot(cx, cy), cy / math.hypot(cx, cy)
    yy, xx = np.mgrid[0:h, 0:w]
    fields, away, depth = [], [], np.zeros((h, w), np.float32)
    for n, f in enumerate(figs):
        full = Image.new("L", (w * q, h * q), 0)
        full.paste(f.body, (f.at[0] - x0, f.at[1] - y0))
        m = np.asarray(full.resize((w, h), Image.BOX)) > 110
        d, ox, oy = _near(m)
        r = np.hypot(ox, oy) + 1e-3
        nx, ny = ox / r, oy / r
        soft = max(2, round(9 * min(1.0, f.scale * 1.2)))
        sx, sy = _blur(_blur(nx, soft), soft), _blur(_blur(ny, soft), soft)  # the way each stretch of outline faces
        size = np.hypot(sx, sy) + 0.15
        side, turn = (sx * lx + sy * ly) / size, (sx * cx + sy * cy) / size
        hollow = np.clip(_blur(m.astype(np.float32), max(2, round(deep * 0.55 / q))) - 0.42, 0, 0.3)
        thick = deep * _smooth((turn + 0.42) / 0.95) * (0.66 + 0.34 * _smooth((side + 0.5) / 1.3)) * (1 + 1.6 * hollow)
        # a gap: walking on, away from the body or downwind, meets the body again. Below the hips it stays cold
        gap = np.zeros((h, w), bool)
        hips = yy * q + y0 > f.at[1] + f.body.height * 0.40
        for k in range(3, round(270 * f.scale / q) + 3, 2):
            px = np.clip((xx + nx * k).round().astype(int), 0, w - 1)
            py = np.clip((yy + ny * k).round().astype(int), 0, h - 1)
            near = k * q < 70 * f.scale
            gap |= m[py, px] & (hips | near)
            px = np.clip(np.arange(w) + round(lx * k), 0, w - 1)
            py = np.clip(np.arange(h) + round(ly * k), 0, h - 1)
            gap |= m[np.ix_(py, px)] & hips
        open_ = 1 - _blur((gap & ~m).astype(np.float32), 3)
        thick = thick * np.clip(open_ * 1.6 - 0.6, 0, 1) * (0.93 + 0.14 * noise(w, h, 60, 50 + seed + n))
        thick = _blur(thick, 2)
        if getattr(f, "hips", None) is not None:  # someone standing: nothing inside the outline of the two legs together
            inside = (np.maximum.accumulate(m, 1) & np.maximum.accumulate(m[:, ::-1], 1)[:, ::-1])
            thick = np.where(inside & (yy * q + y0 > f.at[1] + f.body.height * f.hips), 0, thick)
        if f.floor is not None:  # nothing below the snow or the rock they stand on
            left = f.floor - (yy * q + y0)
            thick = np.where(left < 0, 0, thick * (0.25 + 0.75 * _smooth(left / (190 * f.scale))))
        depth = np.maximum(depth, thick)
        away.append(d * q / deep)
        fields.append(np.where(m, 0, np.clip(d * q / np.maximum(thick, 0.5), 0, 6)))
    F = np.minimum.reduce(fields)
    if join > 0:  # the space between two people who are together; it draws back as `join` falls
        between = (away[0] + away[1]) / (1.5 * join)
        F = np.minimum(F, np.where(away[0] * away[1] > 0, between, F))
        depth = np.where(between < 1.3, deep, depth)
    F = np.asarray(Image.fromarray(F.astype(np.float32)).resize((w * q, h * q), Image.BILINEAR))
    # where it has thinned to a hair it is gone: no even line round the body
    depth = np.asarray(Image.fromarray(_blur(depth, 1)).resize((w * q, h * q), Image.BILINEAR))
    hair = min(9.0 * RES, deep * 0.12)
    there = np.clip((depth - hair) / (hair * 0.45), 0, 1)
    return Warmth(F, np.maximum(np.hypot(*np.gradient(F)), 1e-3), there, (x0, y0))


def lay(im: Image.Image, glow: Warmth, k: float = 1.0) -> None:
    """Two flat steps of the one warm colour."""
    for mask, colour in zip(glow.masks(k), (GLOW2, GLOW)):
        ink(im, mask, colour, glow.at)


def finished(im: Image.Image) -> Image.Image:
    """A painted sheet, ready to be moved: colours weighted by their cover, and every edge about one
    frame pixel soft, so that it glides between pixels instead of stepping."""
    return im.convert("RGBa").filter(ImageFilter.GaussianBlur(0.65))


# -- the camera and the weather --------------------------------------------------------------------


class View:
    """Where the camera is: (x, y) in frame pixels off centre, `zoom`, about the point (px, py)."""

    def __init__(self, x: float = 0.0, y: float = 0.0, zoom: float = 1.0, about=(W / 2, 1000)):
        self.x, self.y, self.zoom, self.about = x, y, zoom, about

    def scale(self, depth: float) -> float:
        return 1 + (self.zoom - 1) * depth

    def place(self, x, y, depth: float):
        """A layer's frame point -> where it is on screen. Depth 0 is infinitely far, 1 the subject, more is nearer."""
        s, (px, py) = self.scale(depth), self.about
        return px + (x - px) * s - self.x * depth, py + (y - py) * s - self.y * depth


def shown(layer: Image.Image, view: View, depth: float, at=(0, 0)) -> tuple[Image.Image, tuple[int, int]]:
    """A finished layer (or a patch of one, whose corner is at `at` in layer pixels) as the camera sees it, to sub-pixel accuracy."""
    s = view.scale(depth)
    ox, oy = view.place(at[0] / RES - PAD, at[1] / RES - PAD, depth)
    x0, y0 = max(0, math.floor(ox)), max(0, math.floor(oy))
    x1, y1 = min(W, math.ceil(ox + layer.width / RES * s)), min(H, math.ceil(oy + layer.height / RES * s))
    k = RES / s
    size = (max(1, x1 - x0), max(1, y1 - y0))
    return layer.transform(size, Image.AFFINE, (k, 0, (x0 - ox) * k, 0, k, (y0 - oy) * k), Image.BILINEAR), (x0, y0)


def over(out: Image.Image, im: Image.Image, at) -> None:
    """Lay a finished sheet on the picture: what it covers goes, what it carries is added. No rim round its edges."""
    box = (*at, at[0] + im.width, at[1] + im.height)
    r, g, b, a = im.split()
    left = Image.composite(Image.new("RGB", im.size), out.crop(box), a)
    out.paste(ImageChops.add(left, Image.merge("RGB", (r, g, b))), at)


def _dab(cov: np.ndarray, x: float, y: float, dx: float, dy: float, r: float, squash: float = 1.0, soft: float = 1.0,
         full: float = 1.0) -> None:
    """One stroke from (x, y) to (x + dx, y + dy), round ends, thickest in the middle, exact to the sub-pixel. `soft`:
    how many pixels its edge takes to fade; `full`: how much of what lies behind it covers."""
    pad = r + 0.5 * soft + 1
    x0, x1 = math.floor(min(x, x + dx) - pad), math.ceil(max(x, x + dx) + pad)
    y0, y1 = math.floor(min(y, y + dy) - pad), math.ceil(max(y, y + dy) + pad)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(cov.shape[1], x1), min(cov.shape[0], y1)
    if x0 >= x1 or y0 >= y1 or full <= 0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    ln = dx * dx + dy * dy
    t = np.clip(((xx - x) * dx + (yy - y) * dy) / ln, 0, 1) if ln > 1e-6 else 0.5
    d = np.hypot(xx - x - t * dx, (yy - y - t * dy) / squash)
    point = 0.75 * min(1.0, max(0.0, math.sqrt(ln) / (2 * r + 1e-6) - 1))  # a long stroke has pointed ends, a short one is round
    thick = r * (1 - point * (2 * t - 1) ** 2)
    part = cov[y0:y1, x0:x1]
    np.maximum(part, full * _smooth((thick - d) / soft + 0.5) if soft > 1 else full * np.clip(thick - d + 0.5, 0, 1), out=part)


def dabs(im: Image.Image, strokes, colour) -> None:
    cov = np.zeros((H, W), np.float32)
    for s in strokes:
        _dab(cov, *s)
    im.paste(tuple(colour), (0, 0), Image.fromarray((cov * 255).astype(np.uint8)))


# The wind comes in gusts. Snow, cloth and loose grains of one picture share them through `phase`.
GUSTS = ((0.42, 1.7, 1.0), (0.24, 2.9, 1.7))


def gust(t: float, phase: float = 0.0) -> float:
    """How hard it blows at `t`: about 0.3 in a lull, 1 on average, 1.7 at the height of a gust."""
    return 1 + sum(a * math.sin(w * t + q * phase) for a, w, q in GUSTS)


def blown(t: float, phase: float = 0.0) -> float:
    """How far that wind has carried something since 0: the area under `gust`, so nothing ever jumps."""
    return t + sum(a / w * (math.cos(q * phase) - math.cos(w * t + q * phase)) for a, w, q in GUSTS)


class Snow:
    """Falling snow with real depth: every flake has its own distance, and size, speed and parallax follow from it.
    `wind` is the speed in frame pixels a second of a flake level with the subject. `soft` blurs flakes that are out of
    focus. `clear` lists ellipses (x, y, half width, half height at the subject's distance) where flakes fade out."""

    def __init__(self, n: int, wind, near=(0.35, 1.0), size: float = 3.2, colour=CREAM, seed: int = 1, soft: float = 0.0,
                 full: float = 1.0, phase: float = 0.0, clear=()):
        r = np.random.default_rng(seed)
        self.z = np.sort(near[0] + (near[1] - near[0]) * r.random(n) ** 1.5)
        self.x, self.y = r.random(n) * (W + 400), r.random(n) * (H + 400)
        self.size = size * r.uniform(0.6, 1.4, n)
        self.wave, self.rate = r.uniform(0, 6.28, (2, n)), r.uniform(0.5, 1.3, (2, n))
        self.own = r.uniform(0.85, 1.15, n)
        self.wind, self.colour, self.soft, self.full, self.phase, self.clear = wind, colour, soft, full, phase, clear

    def draw(self, im: Image.Image, t: float, view: View) -> None:
        z, go, now = self.z, blown(t, self.phase), gust(t, self.phase)
        sway = 16 * z
        px = self.x + self.wind[0] * z * self.own * go + sway * np.sin(self.rate[0] * t + self.wave[0]) - view.x * z
        py = self.y + self.wind[1] * z * self.own * (0.5 * go + 0.5 * t) + .4 * sway * np.sin(self.rate[1] * t + self.wave[1]) - view.y * z
        px, py = px % (W + 400) - 200, py % (H + 400) - 200
        k = 1 + (view.zoom - 1) * z  # the camera coming closer spreads them, as it does everything else
        px, py = view.about[0] + (px - view.about[0]) * k, view.about[1] + (py - view.about[1]) * k
        vx, vy = self.wind[0] * z * self.own * now / 30, self.wind[1] * z * self.own * (0.5 + 0.5 * now) / 30
        full = np.full(len(z), self.full)
        for x, y, a, b in self.clear:
            s = view.scale(1.0)
            (cx, cy) = view.place(x, y, 1.0)
            full = full * _smooth(np.hypot((px - cx) / (a * s), (py - cy) / (b * s)) * 2 - 1.4)
        dabs(im, [(a, b, u, v, r, 1.0, max(1.0, self.soft * r), f) for a, b, u, v, r, f in
                  zip(px, py, vx, vy, self.size * z, full)], self.colour)


class Puffs:
    """Breath or exhaust: soft puffs that leave the point (x, y) small, grow, go with the air and thin out to nothing.
    `every`: seconds between breaths, `out`: how long one lasts (equal to `every` for an engine that never stops)."""

    def __init__(self, x, y, colour, depth=1.0, drift=(150, -60), size=1.0, every=3.2, out=0.8, life=1.9, n=9, first=0.0,
                 full=0.8, seed=1):
        r = np.random.default_rng(seed)
        self.x, self.y, self.colour, self.depth, self.drift, self.size = x, y, colour, depth, drift, size
        self.every, self.out, self.life, self.n, self.first, self.full = every, out, life, n, first, full
        self.rnd = r.uniform(-1, 1, (40, 5))

    def draw(self, im: Image.Image, t: float, view: View) -> None:
        cov = np.zeros((H, W), np.float32)
        ln = math.hypot(*self.drift)
        ax, ay = self.drift[0] / ln, self.drift[1] / ln
        z = view.scale(self.depth)
        for b in range(math.floor((t - self.first - self.life) / self.every) - 1, math.ceil((t - self.first) / self.every) + 1):
            for i in range(self.n):
                r = self.rnd[(b * self.n + i) % 40]
                a = (t - self.first - b * self.every - self.out * (i + 0.4 * r[0]) / self.n) / (self.life * (1 + 0.2 * r[1]))
                if not 0 < a < 1:
                    continue
                way = (1 - math.exp(-1.9 * a)) / (1 - math.exp(-1.9)) * (1 + 0.18 * r[2])
                off = 46 * self.size * (r[3] * a + 0.25 * a * math.sin(4 * a + 3 * r[4]))
                x = self.x + self.drift[0] * way - ay * off
                y = self.y + self.drift[1] * way + ax * off
                rad = self.size * (9 + 38 * a ** 0.75) * (1 + 0.2 * r[4]) * z
                f = self.full * float(_smooth(a / 0.05)) * (1 - a) ** 1.3
                px, py = view.place(x, y, self.depth)
                x0, y0 = max(0, math.floor(px - rad)), max(0, math.floor(py - rad))
                x1, y1 = min(W, math.ceil(px + rad) + 1), min(H, math.ceil(py + rad) + 1)
                if x0 >= x1 or y0 >= y1:
                    continue
                yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
                c = cov[y0:y1, x0:x1]
                c += (1 - c) * f * _smooth((1 - np.hypot(xx - px, yy - py) / rad) / 0.6)
        im.paste(tuple(self.colour), (0, 0), Image.fromarray((cov * 255).astype(np.uint8)))


class Grains:
    """Loose snow that a gust lifts off an edge: grains leave the line from `a` to `b`, go with `wind`, fall and are gone."""

    def __init__(self, a, b, wind, rate=40, life=0.9, fall=300, size=3.0, colour=CREAM, depth=1.0, phase=0.0, seed=1):
        self.a, self.b, self.wind, self.rate, self.life, self.fall = a, b, wind, rate, life, fall
        self.size, self.colour, self.depth, self.phase = size, colour, depth, phase
        self.rnd = np.random.default_rng(seed).random((997, 5))

    def draw(self, im: Image.Image, t: float, view: View) -> None:
        s, z = [], view.scale(self.depth)
        for n in range(math.floor((t - 1.4 * self.life) * self.rate), math.ceil(t * self.rate) + 1):
            r = self.rnd[n % 997]
            born, life = (n + r[4]) / self.rate, self.life * (0.6 + 0.8 * r[1])
            age = t - born
            if not 0 < age < life or r[2] > 0.25 + 0.75 * gust(born, self.phase) / 1.6:  # more of them in a gust
                continue
            k = 0.5 + 0.9 * r[3]
            go = blown(t, self.phase) - blown(born, self.phase)
            x = self.a[0] + (self.b[0] - self.a[0]) * r[0] + self.wind[0] * k * go
            y = self.a[1] + (self.b[1] - self.a[1]) * r[0] + self.wind[1] * k * age + 0.5 * self.fall * age * age
            u, v = self.wind[0] * k / 30, (self.wind[1] * k + self.fall * age) / 30
            px, py = view.place(x, y, self.depth)
            f = float(_smooth(age / 0.12) * _smooth((life - age) / (0.45 * life)))
            s.append((px, py, u * z, v * z, self.size * (0.6 + 0.8 * r[1]) * z, 1.0, 1.4, f))
        if s:
            dabs(im, s, self.colour)


class Sweep:
    """One gust full of snow that crosses the whole frame from `start` on, in `takes` seconds. Given to the end of one
    picture and the beginning of the next, it carries the cut."""

    def __init__(self, start: float, takes: float = 1.0, way: float = 1.0, n: int = 90, colour=CREAM, seed: int = 1, clear=()):
        r = np.random.default_rng(seed)
        self.clear = clear
        self.start, self.takes, self.way, self.colour = start, takes, way, colour
        self.lag, self.y = r.normal(0, 0.16, n), r.uniform(560, H, n)
        self.size, self.rise = r.uniform(3, 9, n), r.normal(0.10, 0.05, n)

    def draw(self, im: Image.Image, t: float, view: View) -> None:
        a = (t - self.start) / self.takes
        if not -0.6 < a < 1.6:
            return
        far = W + 500
        s = []
        for lag, y, r, up in zip(self.lag, self.y, self.size, self.rise):
            x = (a - lag) * far - 250
            step = far / self.takes / 30
            if self.way < 0:
                x, step = W - x, -step
            y, f = y + up * (a - lag) * far, 0.85 - 0.04 * r
            for ex, ey, ea, eb in self.clear:  # not across a face
                cx, cy = view.place(ex, ey, 1.0)
                f *= float(_smooth(math.hypot((x + step / 2 - cx) / ea, (y - cy) / eb) * 2 - 1.4))
            s.append((x, y, step, up * abs(step), r, 1.0, max(1.5, 0.9 * r), f))
        dabs(im, s, self.colour)


def bend(im: Image.Image, at, t: float, cloth, phase: float = 0.0) -> Image.Image:
    """The wind in the edges of cloth and hair. `im` is a sheet, or a mask, whose corner is at `at` in layer pixels.
    Each entry of `cloth` is (x, y, half width, half height, reach, angle) in frame pixels: inside that ellipse the
    drawing is pushed along `angle` by up to `reach`, harder in a gust, with a wave running through it, and it is still
    at the ellipse's rim. The same call on a person and on their glow moves both as one."""
    out = im
    for x, y, a, b, reach, ang in cloth:
        x0, y0 = round((x - a + PAD) * RES) - at[0], round((y - b + PAD) * RES) - at[1]
        w, h = round(2 * a * RES), round(2 * b * RES)
        cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(im.width, x0 + w), min(im.height, y0 + h)
        if cx0 >= cx1 or cy0 >= cy1:
            continue
        src = np.asarray(out.crop((cx0, cy0, cx1, cy1)), np.float32)
        flat = src.ndim == 2
        src = src[..., None] if flat else src
        yy, xx = np.mgrid[0:cy1 - cy0, 0:cx1 - cx0].astype(np.float32)
        fx, fy = (xx + cx0 - x0) / w * 2 - 1, (yy + cy0 - y0) / h * 2 - 1
        fall = _smooth((1 - np.hypot(fx, fy)) * 1.25)
        lx, ly = math.cos(ang), math.sin(ang)
        run = (fx * a * lx + fy * b * ly) / 34 + (fy * b * lx - fx * a * ly) / 70  # radians along the cloth
        g = gust(t, phase)
        push = 0.42 * (g - 1) + (0.16 + 0.24 * g) * np.sin(run - 6.0 * t) + 0.12 * g * np.sin(1.9 * run - 9.7 * t + 1)
        d = reach * RES * fall * push
        lift = reach * RES * fall * 0.35 * g * np.sin(run - 6.0 * t + 1.3)
        sx = np.clip(xx - d * lx + lift * ly, 0, src.shape[1] - 1.001)
        sy = np.clip(yy - d * ly - lift * lx, 0, src.shape[0] - 1.001)
        i, j = sx.astype(int), sy.astype(int)
        u, v = (sx - i)[..., None], (sy - j)[..., None]
        got = (src[j, i] * (1 - u) + src[j, i + 1] * u) * (1 - v) + (src[j + 1, i] * (1 - u) + src[j + 1, i + 1] * u) * v
        got = got.round().clip(0, 255).astype(np.uint8)
        out = out.copy() if out is im else out
        out.paste(Image.frombytes(im.mode, (got.shape[1], got.shape[0]), got.tobytes()), (cx0, cy0))
    return out


def lstar(im: Image.Image) -> np.ndarray:
    """Perceived lightness, 0 black to 100 white, per pixel."""
    a = np.asarray(im.convert("RGB"), float) / 255
    a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4) @ np.array([0.2126, 0.7152, 0.0722])
    return np.where(a > 0.008856, 116 * np.cbrt(a) - 16, 903.3 * a)
