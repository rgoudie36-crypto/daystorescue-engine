"""The pictures of the Short "Day 5: A Garment Bag Became Their Sled" (short-ep11-sled) in the Body heat look, with
people who really walk.

Facts pictured (episodes/ep11-stolpa-script.md): on day 5 they zip the baby into a garment bag, Jim ties it on and
pulls it over waist-high snow like a sled, Jennifer walks too, both in light shoes, and at the end of the day they find
a small cave under a rock ledge. The baby is never shown, only the bag and its warmth. Nobody has a recognisable face.

The walks are flat drawings made one frame at a time from a posed 3D figure (assets/heat/ep11-sled/<take>/NNN.png, the
same ink classes as every other figure; tNNN.png is the body without the legs, for the glow). `gait.Take` gives both
the drawings and the ground their timing, so a planted foot stays where it stands.
"""

from __future__ import annotations

import copy
import math
from functools import lru_cache

import numpy as np
from PIL import Image

from . import gait, heat
from . import heat_ep11_walk as walk
from .gait import HAUL, HERS, WADE, ZIP
from .heat import (BLUE, CREAM, GLOW, GLOW2, PAD, RES, H, W, Cut, Figure, View, dabs, finished, ink, mix, over, palette,
                   sheet, shown, warmth)
from .heat_ep11_walk import (BREATH, B, FPS, L, R, WEST, Glow, Layer, Shot, drifts, ease, inks, line, person, rimrock, sage,
                             snowfall, stormy, talus, tracks, under)

TAKES = {"haul": HAUL, "wade": WADE, "hers": HERS, "zip": ZIP}
METRE, YAW = 1500 / 2.1, math.radians(36)  # drawing pixels in a metre; how far they walk away from us
ALONG, ACROSS = math.cos(YAW), math.sin(YAW)
ROPE, BAG = 1.02, 0.98  # metres
MARGIN = 8


def patch(f: Figure) -> tuple[Image.Image, tuple[int, int]]:
    """A figure on a small sheet of its own, ready to be moved, and where that sheet's corner is."""
    g = copy.copy(f)
    g.at = (MARGIN, MARGIN)
    im = Image.new("RGBA", (f.body.width + 2 * MARGIN, f.body.height + 2 * MARGIN))
    g.draw(im)
    return finished(im), (f.at[0] - MARGIN, f.at[1] - MARGIN)


def moved(view: View, way: float, depth: float, dy: float = 0.0) -> View:
    """The view in which something that has gone `way` pixels stands where it was drawn."""
    s = view.scale(depth)
    return View(view.x - way * s / depth, view.y - dy * s / depth, view.zoom, view.about)


@lru_cache(None)
def canvas(who: str) -> tuple[int, int, int, int]:
    """The part of the drawing that the body fills at some moment of the take. The glow is worked out on all of it for
    every frame: its texture hangs on the size of the sheet, and would flicker on one cut to each pose."""
    m = np.any([np.asarray(Image.open(f)) > 0 for f in sorted((heat.ASSETS / "ep11-sled" / who).glob("t*.png"))], axis=0)
    y, x = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]
    return int(x[0]), int(y[0]), int(x[-1]) + 1, int(y[-1]) + 1


class Walker:
    """Somebody who walks to the right, their hips over (x, `top`) at the start. `top`: the snow's surface in frame pixels,
    `sink`: metres of loose snow over the firm. `first`: the frame of the take it starts on."""

    def __init__(self, who: str, x: float, top: float, scale: float, inks_: dict, depth=1.0, first=0, sink=.27, deep=50,
                 cut=False):
        self.who, self.take, self.first, self.depth, self.x, self.top = who, TAKES[who], first, depth, x, top
        self.scale, self.inks, self.deep, self.cut = scale, inks_, deep, cut
        self.pace = METRE * scale * ALONG  # pixels in a metre walked
        self.foot = top + (sink * METRE + 138) * scale  # the bottom edge of the drawing
        self.sink = sink
        self._glow = lru_cache(2)(self._warmth)

    def number(self, t: float) -> int:
        return min(self.take.frames - 1, self.first + int(t * FPS + 1e-6))

    def way(self, t: float) -> float:
        return self.pace * (self.take.way(self.number(t)) - self.take.way(self.first))

    def camera(self, t: float) -> float:
        return self.pace * (self.take.camera(self.number(t)) - self.take.camera(self.first))

    def figure(self, n: int, torso=False) -> Figure:
        return Figure(f"ep11-sled/{self.who}/{'t' if torso else ''}{n:03d}", self.x, self.foot, self.scale, self.inks)

    def _warmth(self, n: int) -> heat.Warmth:
        f, full = self.figure(n, True), self.figure(n)
        f.floor = min(f.at[1] + f.body.getbbox()[3] + 12, (self.top + PAD) * RES)
        l, u, r, d = canvas(self.who)
        k = f.scale
        at = (round((self.x + PAD) * RES + (l - 600) * k), round((self.foot + PAD) * RES + (u - 1500) * k))
        still = Image.new("L", (round((r - l) * k) + 6, round((d - u) * k) + 6))
        still.paste(f.body, (f.at[0] - at[0], f.at[1] - at[1]))
        f.body, f.at = still, at
        g = warmth([f], WEST, self.deep, seed=8)
        size = (g.there.shape[1], g.there.shape[0])
        body, real = Image.new("L", size), Image.new("L", size)
        body.paste(f.body, (f.at[0] - g.at[0], f.at[1] - g.at[1]))
        real.paste(full.body, (full.at[0] - g.at[0], full.at[1] - g.at[1]))
        g.there = g.there * ~((np.asarray(body) > 127) & (np.asarray(real) < 8))  # none in the crook of an arm
        return g

    def draw(self, out, t, view):
        n, v = self.number(t), moved(view, self.way(t), self.depth)
        Glow(self._glow(n), self.depth).draw(out, t, v)
        im, at = patch(self.figure(n))
        if self.cut:  # nothing drawn in front of them: the snow itself hides their legs
            im = im.crop((0, 0, im.width, min(im.height, round((self.top + PAD) * RES) - at[1])))
        if v.place(at[0] / RES - PAD, 0, self.depth)[0] < W and v.place((at[0] + im.width) / RES - PAD, 0, self.depth)[0] > 0:
            im, at = shown(im, v, self.depth, at)
            over(out, im, at)

    def waist(self, t: float) -> tuple[float, float]:
        """Where a rope tied round them leaves the coat, in the picture as it was drawn."""
        n = self.number(t)
        s, ph = n / FPS, 2 * math.pi * self.take.phase(n)
        up = .985 - .040 * math.cos(2 * ph + .9) - .155 * self.take.dip(s)
        return self.x + self.way(t) - .17 * METRE * self.scale, self.top + (self.sink - up) * METRE * self.scale


class Shape:
    """Anything with a body that can carry warmth."""

    def __init__(self, body: Image.Image, at, scale: float, floor=None):
        self.body, self.at, self.scale, self.floor, self.hips = body, at, scale, floor, None


def bag_line(n: int = 40):
    """The upper outline of the garment bag from its tail to its nose, in metres: length along, height."""
    x = np.array([-.50, -.47, -.36, -.18, .02, .20, .34, .44, .50])
    y = np.array([.02, .10, .185, .225, .25, .245, .19, .115, .05])
    u, k = np.linspace(0, 1, n), np.linspace(0, 1, len(x))
    ys = np.interp(u, k, y)
    ys[1:-1] = (ys[:-2] + 2 * ys[1:-1] + ys[2:]) / 4
    return np.interp(u, k, x) * BAG, ys


def bag(im, x: float, y: float, m: float, p: dict, shut: float = 1.0) -> Image.Image:
    """The garment bag lying on the snow, its middle at (x, y), `m` pixels to a metre. `shut`: how far the zip is closed,
    from the tail. Gives the bag's own shape back, for its warmth."""
    u, v = bag_line()
    top = [(x + a * m, y - b * m) for a, b in zip(u, v)]
    foot = [(x + .47 * BAG * m, y + .02 * m), (x - .47 * BAG * m, y + .03 * m)]
    body = Cut().poly(top + foot)
    cloth, shade = mix(p["sky"], p["pale"], .25), p["sea2"]
    edge = max(2.0, .008 * m)
    ink(im, Cut().poly([(x + (a - x) * 1.012, b - edge) for a, b in top] + [(a, b + edge) for a, b in foot]), p["ink"])
    ink(im, body, cloth)
    c = Cut().poly([(x + a * m, y - b * .42 * m - .012 * m * math.sin(9 * a)) for a, b in zip(u, v)] + foot)
    ink(im, c, mix(shade, p["sky"], .45))
    c = Cut()
    for a, h, ln, ang in ((-.33, .10, .15, 1.2), (-.12, .13, .13, 1.75), (.12, .12, .14, 1.35), (.30, .10, .12, 1.95)):
        c.gouge(x + a * BAG * m, y - h * m, ln * m, .016 * m, ang, .5)
    ink(im, c, shade)
    # the zip runs the length of it, a little below the ridge
    q = [(x + a * m, y - b * .80 * m) for a, b in zip(u, v)][3:-3]
    k = max(1, round(shut * (len(q) - 1)))
    c = Cut()
    for (a, b), (d, e) in zip(q[:k], q[1:k + 1]):
        c.gouge((a + d) / 2, (b + e) / 2, math.hypot(d - a, e - b) * 1.7, .017 * m, math.atan2(e - b, d - a))
    ink(im, c, p["foam"])
    if k < len(q) - 1:
        rest = q[k:]
        g = [.034 * m * math.sin(math.pi * min(1, i / (len(rest) - 1) * .9 + .1)) for i in range(len(rest))]
        ink(im, Cut().poly([(a, b - h) for (a, b), h in zip(rest, g)] + [(a, b + h * .7) for (a, b), h in zip(rest, g)][::-1]), p["ink"])
    return body.mask()


class Sled:
    """The bag at the end of its rope behind `who`. It follows a moment late, rocks a little, and the rope goes slack
    each time the one who pulls sags and tight when he pushes off."""

    def __init__(self, who: Walker, p: dict, rope: float = ROPE, deep: float = 26, line_=True):
        self.who, self.p, self.line = who, p, line_
        self.m = METRE * who.scale
        self.x = who.x - (.17 + (rope + BAG / 2) * ALONG) * self.m
        im = sheet()
        shape = bag(im, self.x, who.top + 5, self.m * ALONG, p)
        box = shape.getbbox()
        self.patch = Layer(im, who.depth)
        s = Shape(shape.crop(box), box[:2], who.scale * RES, (who.top + 2 + PAD) * RES)
        self.glow = Glow(warmth([s], -math.pi * .62, deep, seed=3), who.depth)

    def way(self, t: float) -> float:
        w = [(self.who.way(max(0.0, t - k / FPS)), math.exp(-k / 5)) for k in range(14)]
        late = sum(a * b for a, b in w) / sum(b for _, b in w)
        return late + .030 * self.m * min(1.0, t * 2)

    def draw(self, out, t, view):
        way = self.way(t)
        rock = .010 * self.m * math.sin(way / (.10 * self.m)) * min(1.0, t * 3)
        v = moved(view, way, self.who.depth, rock)
        self.glow.draw(out, t, v)
        self.patch.draw(out, t, v)
        if self.line:
            a, b = (self.x + (.49 * BAG * ALONG) * self.m + way, self.who.top - .045 * self.m + rock), self.who.waist(t)
            now = self.who.way(t) - way
            sag = self.m * max(.02, .10 - 1.3 * now / self.m)
            r = max(1.3, .0062 * self.m)
            n = round(math.hypot(b[0] - a[0], b[1] - a[1]) / (1.6 * r)) + 2  # beads closer than they are wide: one line
            q = [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + sag * 4 * u * (1 - u)) for u in np.linspace(0, 1, n)]
            q = [view.place(*c, self.who.depth) for c in q]
            dabs(out, [(*c, d[0] - c[0], d[1] - c[1], r) for c, d in zip(q, q[1:])], self.p["ink"])


class Broken:
    """The snow a walker breaks: a notch where each leg goes in, and the crumbs it throws up."""

    def __init__(self, who: Walker, p: dict, fill, far=False):
        self.who, k = who, METRE * who.scale / 471
        self.k, self.marks, self.steps = k, [], []
        t0 = who.first / FPS
        for a, b, ahead, side in who.take.prints():
            x = who.x + who.pace * (ahead - who.take.way(who.first)) - side * .095 * METRE * who.scale * ACROSS
            a, b = a - t0, b - t0
            self.steps.append((a, b, x))
            r = np.random.default_rng(int((a + 20) * 100))
            im, top = sheet(), who.top - 7 * k
            pts = [(300 + u * 66 * k + r.normal(0, 3 * k), who.top + (4 + v + r.normal(0, 2)) * k)
                   for u, v in ((-1, 0), (-.72, 9), (-.3, 7), (-.05, 15), (.45, 12), (.7, 5), (1.05, 1))]
            ink(im, Cut().poly([(300 - 64 * k, top)] + pts + [(300 + 68 * k, top)]), fill)
            c = Cut()
            for _ in range(7):
                c.ell(300 + r.uniform(-1.5, 1.5) * 56 * k, who.top + r.uniform(6, 24) * k, r.uniform(5, 12) * k, r.uniform(3, 5) * k)
            ink(im, c, CREAM)
            self.marks.append((a, x - 300, Layer(im, who.depth)))
        self.fall = None if who.take.fall is None else who.take.fall - t0

    def draw(self, out, t, view):
        for a, dx, mark in self.marks:
            if t >= a - .02:
                v = moved(view, dx, self.who.depth)
                if -200 < v.place(300, 0, self.who.depth)[0] < W + 200:
                    mark.draw(out, t, v)
        r, s, k, z = np.random.default_rng(1), [], self.k, view.scale(self.who.depth)
        for t0, t1, x in self.steps:
            burst = self.fall + .06 if self.fall is not None and t0 < self.fall < t1 else -9
            for at, n, vx, vy in ((t0, 30, 90, -240), (t1 + .03, 34, 210, -330), (t1 + .16, 20, 260, -250), (burst, 80, 350, -430)):
                for _ in range(n):
                    a, b, c, d, e = r.random(5)
                    age = t - at - .06 * e
                    if 0 < age < .65:
                        px = x + ((a - .5) * 90 - (70 if at > t0 else 0) + vx * (b - .35) * 2 * age) * k
                        py = self.who.top + (4 + vy * (.35 + .65 * c) * age + .5 * 980 * age * age) * k
                        if py < self.who.top + 26 * k:
                            s.append((*view.place(px, py, self.who.depth), 4 * k, 2 * k, (2.2 + 4.2 * d) * k * z, 1, 1.4, min(1, (.65 - age) / .2)))
        if s:
            dabs(out, s, CREAM)


class Trail:
    """A picture in which the camera goes along with `lead`. `pan(t)`: how far it also turns to one side."""

    def __init__(self, parts, lead: Walker, zoom=(1.0, 1.07), about=(500, 900), pan=None, dur=3.0):
        self.parts, self.lead, self.zoom, self.about, self.dur = parts, lead, zoom, about, dur
        self.pan = pan or (lambda t: 0.0)

    def view(self, t: float) -> View:
        z = self.zoom[0] * (self.zoom[1] / self.zoom[0]) ** min(1.0, t / self.dur)
        return View(self.lead.camera(t) + self.pan(t), 0, z, self.about)

    def frame(self, t: float, u: float) -> Image.Image:
        out, v = Image.new("RGB", (W, H), BLUE["ink"]), self.view(t)
        for part in self.parts:
            part.draw(out, t, v)
        return heat.press(out)


def strip(paint, depth: float, way: float, back: float = 0.0) -> list:
    """A layer long enough for the camera to go `way` to the right, and `back` to the left: sheets side by side.
    `paint(im, dx)` draws the same country moved left by dx."""
    out = []
    for k in range(-math.ceil(back * depth / W), math.ceil(way * depth / W) + 1):
        im = sheet()
        paint(im, k * W)
        if im.getbbox() is None:  # nothing of it here
            continue
        lay = Layer(im, depth)
        lay.at = (lay.at[0] + round(k * W * RES), lay.at[1])
        out.append(lay)
    return out


FROM, TO = -1500, 3300


def flat(im, y, amp, seed, colour, dx, n=26):
    pts = [(x - dx, q) for x, q in line(y, amp, seed, n, FROM, TO)]
    ink(im, Cut().poly(pts + [(pts[-1][0], B), (pts[0][0], B)]), colour)


def country(p, way, back=0.0, horizon=905, seed=0, top=1326, grain=1.0):
    """The high desert as they pass it: hills, a low cliff, sagebrush, and the bank of snow they walk behind."""
    def hills(im, dx):
        flat(im, horizon - 135, 18, 8 + seed, mix(p["sky"], p["pale"], .45), dx)

    def cliff(im, dx):
        rimrock(im, 330 - 330 * seed - dx, 1500 - 250 * seed - dx, horizon, 80, {**p, "dark": p["sea"], "sea2": p["sky"]}, 15 + seed)

    def land(im, dx):
        flat(im, horizon, 8, 19 + seed, p["pale"], dx)
        drifts(im, horizon + 30, horizon + 425, 52, p["foam"], 23 + seed, FROM - dx, TO - dx, .9)
        r = np.random.default_rng(4 + seed)
        for i in range(16):
            x, f = r.uniform(FROM, TO) - dx, r.random()
            if -250 < x < W + 250:
                sage(im, x, horizon + 40 + 150 * f, 22 + 36 * f, p, i + 3)

    def front(im, dx):
        flat(im, top, 5, 6 + seed, p["foam"], dx)
        drifts(im, top + 124, 1990, 40, p["pale"], 27 + seed, FROM - dx, TO - dx, 1.1 * grain)

    behind = [Layer(sheet(p["sky"]), 0.0)] + strip(hills, .06, way, back) + strip(cliff, .12, way, back) + strip(land, .5, way, back)
    return behind, strip(front, 1.0, way, back)


def coats(p):
    """His dark coat and her lighter one, so that the two can be told apart when they are small."""
    return inks(p, p["dark"], p["sea"]), inks(p, p["sea2"], p["sea"])


def trail(p, who: Walker, others=(), sled=True, dur=3.0, seed=0, zoom=(1.0, 1.07), about=(500, 900), pan=None, back=0.0,
          snow=((-760, 250), 1.35, 4.4), clear=(), rope=ROPE, horizon=905, grain=1.0):
    behind, front = country(p, who.camera(dur) + 260, back, horizon, seed, who.top, grain)
    fill = p["pale"]
    pulled = [Sled(who, p, rope)] if sled else []
    far, mid, near = snowfall(snow[0], p, snow[1], snow[2], 36 + seed, clear)
    parts = behind + [far] + [q for o in others for q in (o,)] + pulled + [who, mid] + front + \
        [Broken(o, p, fill) for o in others] + [Broken(who, p, fill), near]
    return Trail(parts, who, zoom, about, pan, dur)


# -- the pictures --------------------------------------------------------------------------------


def pickup(im, x, y, s, p):
    """Their truck, snowed in to the doors: a plain shape, no make, no plate."""
    ink(im, Cut().poly([(x - 1.9 * s, y), (x - 1.9 * s, y - .62 * s), (x - .35 * s, y - .66 * s), (x - .28 * s, y - 1.26 * s),
                        (x + .52 * s, y - 1.28 * s), (x + .86 * s, y - .74 * s), (x + 1.62 * s, y - .62 * s), (x + 1.72 * s, y)]), p["dark"])
    ink(im, Cut().poly([(x - .12 * s, y - .74 * s), (x - .10 * s, y - 1.14 * s), (x + .44 * s, y - 1.15 * s), (x + .68 * s, y - .76 * s)]), p["sea2"])
    c = Cut()
    c.poly([(x - 1.95 * s, y - .58 * s), (x - 1.7 * s, y - .80 * s), (x - .8 * s, y - .84 * s), (x - .34 * s, y - .64 * s)])
    c.poly([(x - .34 * s, y - 1.22 * s), (x - .15 * s, y - 1.42 * s), (x + .38 * s, y - 1.43 * s), (x + .56 * s, y - 1.24 * s)])
    c.poly([(x + .84 * s, y - .72 * s), (x + 1.0 * s, y - .86 * s), (x + 1.45 * s, y - .80 * s), (x + 1.66 * s, y - .58 * s)])
    ink(im, c, p["foam"])


class Zipping:
    """The bag while his hand closes the zip."""

    def __init__(self, x, y, m, p, start, end):
        self.x, self.y, self.m, self.p, self.start, self.end = x, y, m, p, start, end
        self.sheet = lru_cache(3)(self._sheet)
        im = sheet()
        shape = bag(im, x, y, m, p)
        box = shape.getbbox()
        self.glow = Glow(warmth([Shape(shape.crop(box), box[:2], 1.0, (y - 2 + PAD) * RES)], -math.pi * .4, 30, seed=3), 1.0)

    def _sheet(self, k: int) -> Layer:
        im = sheet()
        bag(im, self.x, self.y, self.m, self.p, k / 40)
        return Layer(im, 1.0)

    def draw(self, out, t, view):
        self.glow.draw(out, t, view)
        self.sheet(round(40 * (self.start + (self.end - self.start) * gait.smooth(t / 2.5)))).draw(out, t, view)


def shot_zip():
    """They zip Clayton into a garment bag."""
    p = BLUE
    him = Walker("zip", 330, 1330, .84, coats(p)[0], sink=0.0, deep=48)
    him.foot = 1330 + 150 * .84  # his knees have sunk in
    hills, land, front = sheet(), sheet(), sheet()
    ink(hills, under(line(800, 14, 31)), mix(p["sky"], p["pale"], .45))
    pickup(hills, 850, 900, 104, p)
    ink(land, under(line(890, 7, 32)), p["pale"])
    drifts(land, 915, 1330, 15, p["foam"], 33, size=.9)
    for x, y, s in ((980, 960, 34), (90, 930, 26)):
        sage(land, x, y, s, p, x)
    ink(front, under(line(1322, 5, 34)), p["foam"])
    drifts(front, 1440, 1990, 10, p["pale"], 35, size=1.1)
    far, mid, near = snowfall((-420, 210), p, 1.1, .4, 52, ((560, 800, 110, 90),))
    bag_ = Zipping(668, 1332, 625, p, .22, .62)
    return Shot(stormy(p, 900, p["sky"], 12) + [Layer(hills, .3), Layer(land, .55), far, bag_, him, mid, Layer(front, 1.0), near],
                View(-30, 0, 1.0, (520, 1290)), View(30, 0, 1.06, (520, 1290)))


def shot_haul():
    """Jim ties it on, and pulls it over the snow, like a sled."""
    p = BLUE
    him = Walker("haul", 665, 1300, .68, coats(p)[0], sink=.62)
    return trail(p, him, dur=3.8, about=(500, 1150), clear=((700, 790, 90, 80),))


def shot_glide():
    """The motion keeps the baby calm: the bag alone, close, rocking along at the end of its rope."""
    p = BLUE
    him = Walker("haul", 1330, 1250, 1.12, coats(p)[0], first=22, sink=.45)
    s = trail(p, him, dur=2.6, seed=1, zoom=(1.0, 1.08), about=(420, 1150), snow=((-620, 230), 1.1, 1.8), horizon=880, grain=1.2)
    return s


def shot_wade():
    """They walk through waist-high snow: it gives way under him."""
    p = BLUE
    him = Walker("wade", 620, 1290, .86, coats(p)[0], sink=.80)
    return trail(p, him, dur=2.1, seed=2, zoom=(1.0, 1.10), about=(620, 1240), snow=((-860, 280), 1.6, 5.2), clear=((670, 760, 100, 90),))


def shot_shoes():
    """In light shoes."""
    p = BLUE
    him = Walker("haul", 470, 1236, 1.42, coats(p)[0], first=34, sink=.20)
    return trail(p, him, sled=False, dur=1.7, seed=3, zoom=(1.0, 1.08), about=(470, 1100), snow=((-760, 230), 1.1, 2.4), horizon=850, grain=1.3)


def small(p, top, x, scale, depth=1.0, gap=2.35, first=(0, 8), sink=.40, cut=False):
    """The two of them far off: he pulls, she follows the sled."""
    his, hers = coats(p)
    him = Walker("haul", x, top, scale, his, depth, first[0], sink, 26, cut)
    her = Walker("hers", x - gap * METRE * scale * ALONG, top, scale * .94, hers, depth, first[1], sink, 24, cut)
    return him, her


def shot_far():
    """How far that day? Two people and a bag, and all the sky there is."""
    p = BLUE
    him, her = small(p, 1180, 620, .24)
    s = trail(p, him, (her,), dur=3.5, seed=4, zoom=(1.16, 1.0), about=(500, 1120), snow=((-560, 220), 1.5, 3.0), horizon=985)
    return s


class Behind:
    """Marks in the snow that are there only where somebody has already passed: `upto(t)` is how far they have come."""

    def __init__(self, im, upto):
        self.lay, self.upto = Layer(im, 1.0), upto

    def draw(self, out, t, view):
        w = min(self.lay.im.width, round((self.upto(t) + PAD) * RES) - self.lay.at[0])
        if w > 1:
            im, at = shown(self.lay.im.crop((0, 0, w, self.lay.im.height)), view, 1.0, self.lay.at)
            over(out, im, at)


def shot_high():
    """From high up: one long line of tracks, still going."""
    p = BLUE
    land = sheet(p["pale"])
    drifts(land, -PAD, 1990, 46, mix(p["pale"], p["foam"], .6), 47, size=1.1)
    r = np.random.default_rng(12)

    def at(f):
        return -60 + 760 * f, 940 + 700 * abs(1 - min(f, 1)) ** 1.9

    for _ in range(26):
        f = r.random()
        x, y = r.uniform(L, R), 500 + 1450 * f
        if min(abs(x - at(k)[0]) + abs(y - at(k)[1]) for k in np.linspace(0, 1.3, 30)) > 150:
            sage(land, x, y, 14 + 40 * f, p, int(x) + 300)
    pts = [at(f) for f in np.linspace(-.2, 1.4, 60)]
    drag, holes = sheet(), sheet()
    ink(drag, Cut().poly([(x - 2, y - 11) for x, y in pts] + [(x + 2, y + 11) for x, y in pts][::-1]), p["sky"])
    tracks(holes, [(*at(f), 15 + 9 * max(0, 1 - f), (-1) ** i) for i, f in enumerate(np.linspace(1.4, -.2, 62))], p)
    x, y = at(1.0)
    him, her = small(p, y, x, .24, gap=2.75, sink=.42, cut=True)
    sled = Sled(him, p)
    parts = [Layer(land, 1.0), Behind(holes, lambda t: him.x + him.way(t) - 14), Behind(drag, lambda t: sled.x + sled.way(t)),
             her, sled, him, *snowfall((-420, 260), p, 1.3, 6.0, 49)]
    return Shot(parts, View(-20, -60, 1.42, (560, 990)), View(10, -10, 1.0, (560, 990)))


def shot_both():
    """And it isn't only Jim walking it. Jennifer walks it too: the camera drops back past the bag and finds her."""
    p = BLUE
    his, hers = coats(p)
    him = Walker("haul", 650, 1300, .66, his, first=6, sink=.60)
    her = Walker("hers", 650 - 2.55 * METRE * .66 * ALONG, 1300, .63, hers, sink=.56)
    return trail(p, him, (her,), dur=3.5, seed=5, about=(500, 1150), pan=lambda t: -800 * ease((t - 1.15) / 1.35), back=900,
                 snow=((-700, 240), 1.2, 7.1))


def shot_hers():
    """In light shoes: hers, the way we saw his."""
    p = BLUE
    her = Walker("hers", 500, 1236, 1.40, coats(p)[1], first=40, sink=.20)
    return trail(p, her, sled=False, dur=1.7, seed=6, zoom=(1.0, 1.09), about=(500, 1100), snow=((-820, 260), 1.4, 8.0), horizon=850, grain=1.3)


def shot_ledge():
    """At the end of it, they find a small cave, under a rock ledge."""
    p = palette(.18)
    sky = sheet(p["sky"])
    far = sheet()
    ink(far, under(line(740, 16, 6)), mix(p["sky"], p["pale"], .5))
    cliff = sheet()
    rimrock(cliff, 60, R + 340, 1100, 300, p, 33)
    ink(cliff, Cut().poly([(610, 1120), (626, 1034), (676, 986), (770, 968), (880, 976), (944, 1010), (976, 1066), (984, 1120)]), p["ink"])
    ink(cliff, Cut().poly([(570, 984), (650, 930), (830, 912), (990, 936), (1046, 986), (984, 994), (884, 962), (770, 954), (664, 974), (610, 1006)]), p["sea2"])
    ink(cliff, Cut().poly([(582, 970), (652, 926), (830, 908), (986, 932), (1034, 974), (940, 942), (800, 926), (664, 944)]), p["foam"])
    land = sheet()
    talus(land, L, 600, 1118, 60, p["foam"], 5)
    ink(land, under(line(1112, 6, 33)), p["foam"])
    drifts(land, 1140, 1990, 24, p["pale"], 35, size=1.0)
    for x, y, s in ((90, 1180, 60), (960, 1230, 72)):
        sage(land, x, y, s, p, x)
    him, her = small(p, 1100, 420, .235, .56, first=(10, 0), sink=.34)
    parts = [Layer(sky, .05), Layer(far, .15), Layer(cliff, .5), her, Sled(him, p, deep=18), him, Layer(land, .56),
             *snowfall((-300, 170), p, 1.0, 3.1, 41)]
    return Shot(parts, View(-70, 26, 1.0, (640, 1060)), View(56, -16, 1.5, (640, 1060)))


def shot_inside():
    """It isn't much. But it's out of the open."""
    p = palette(.30)
    r = np.random.default_rng(9)
    s = stormy(p, 900, p["sky"], 4)
    land = sheet()
    ink(land, under(line(880, 6, 14)), mix(p["pale"], p["foam"], .55))
    drifts(land, 905, 1330, 12, p["foam"], 5, size=.8)
    for x, y, q in ((930, 935, 30), (850, 902, 14)):
        sage(land, x, y, q, p, x)
    rock = sheet()
    hole = [(560, 1400), (548, 1180), (566, 1000), (620, 850), (720, 752), (850, 716), (960, 748), (1030, 850), (R, 900), (R, 1400)]
    c = Cut().poly([(L, -PAD), (R, -PAD), (R, B), (L, B)])
    c.poly([(x + r.normal(0, 5), y + r.normal(0, 5)) for x, y in hole], 0)
    ink(rock, c, p["sea2"])
    ink(rock, Cut().poly([(L, -PAD), (R, -PAD), (R, 690), (900, 640), (700, 652), (500, 610), (300, 650), (120, 760), (30, 960), (L, 1100)]), p["dark"])
    c = Cut()
    for x, y, a in ((180, 900, 1.2), (330, 800, 1.8), (470, 980, 1.6), (90, 1140, 1.4), (420, 720, .3)):
        c.gouge(x, y, 120, 14, a, r.normal(0, .3))
    ink(rock, c, p["sea"])
    floor = sheet()
    ink(floor, under([(L, 1352), (300, 1330), (700, 1344), (R, 1326)]), p["sea"])
    c = Cut()
    for _ in range(13):
        c.gouge(r.uniform(L, R), r.uniform(1400, 1900), r.uniform(120, 320), r.uniform(10, 22), r.normal(0, .06))
    ink(floor, c, p["sea2"])
    him = Walker("zip", 770, 1352, .56, coats(p)[0], sink=0.0, deep=32)
    him.foot = 1352 + 60 * .56
    her = Figure("ep11-walk/jen", 330, 1404, .80, inks(p, p["dark"], p["sea"], p["pale"]), floor=1396)
    parts = s + [Layer(land, .45), *snowfall((-420, 200), p, 1.1, 2.0, 61)[:2], Layer(rock, .9), Layer(floor, .98),
                 him, *person(her, 1.0, WEST + .28, 52, seed=4),
                 heat.Puffs(374, 932, p["foam"], 1.0, (200, -58), 1.0, BREATH, .3, 1.9, 15, .3, .7, 4)]
    return Shot(parts, View(52, 0, 1.0, (420, 960)), View(-36, 6, 1.15, (420, 960)))


# (starts at this second of the untrimmed Short, picture); cut on the words of the narration
SHOTS = [
    (0.00, shot_zip),      # "They zip Clayton into a garment bag."
    (2.60, shot_haul),     # "Jim ties it on, and pulls it over the snow, like a sled."
    (6.30, shot_glide),    # "The motion keeps the baby calm."
    (8.85, shot_wade),     # "They walk through waist-high snow,"
    (10.88, shot_shoes),   # "in light shoes."
    (12.42, shot_far),     # "How far that day? The reports give twelve miles,"
    (15.75, shot_high),    # "sixteen, and seventeen."
    (17.65, shot_both),    # "And it isn't only Jim walking it. Jennifer walks it too,"
    (21.05, shot_hers),    # "in light shoes."
    (22.62, shot_ledge),   # "At the end of it, they find a small cave, under a rock ledge."
    (26.02, shot_inside),  # "It isn't much. But it's out of the open."
]


@lru_cache(2)
def shot(i: int):
    return SHOTS[i][1]()


def cuts(dur: float, lead: float) -> list[tuple[float, float]]:
    return walk.cuts(dur, lead, SHOTS)


def frame(n: int, dur: float, lead: float) -> Image.Image:
    return walk.frame(n, dur, lead, SHOTS, shot)


def _raw(a) -> bytes:
    return frame(*a).tobytes()


def render(out, dur: float, lead: float = 0.0, workers: int = 4):
    return walk.render(out, dur, lead, workers, _raw)
