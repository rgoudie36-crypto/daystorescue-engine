"""The pictures of the Short "Day 6: He Walked Out Alone for Help" (short-ep11-walk) in the Body heat look.

Facts pictured (episodes/ep11-stolpa-script.md): high sagebrush desert under deep snow with low dark rimrock; Jim in a
padded winter coat, jeans and light canvas shoes, seen from behind, turned away, small or with his face lost in shadow;
Jennifer in a hooded sweatshirt under a winter coat with the baby fully wrapped; a small cave under a rock ledge; snow
for water; a county road worker and a road grader. Nobody has a recognisable face. Warmth (heat.warmth) belongs to
living people only, and the colour leaves blue only when he is seen, and only half way, because the family has not been
found yet.

A motion comic: every figure is one finished drawing that holds still. The walk is told by cuts between poses and
sizes. What moves is the camera, through separate layers, and the weather, both at the Short's full frame rate.
"""

from __future__ import annotations

import copy
import math
import subprocess
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops

from . import heat
from .heat import (BLUE, CREAM, GLOW, GLOW2, PAD, H, W, Cut, Figure, Grains, Puffs, Snow, Sweep, View, bend, ink, mix,
                   palette, sheet, shown, warmth)

FPS = 24
EAST, WEST = 0.0, math.pi
LOOK = 2.51  # how long he looks back; the gust that carries the next cut starts half a second before it ends
L, R, B = -PAD - 9, W + PAD + 9, H + PAD + 9  # the edges of a layer


def inks(p: dict, coat=None, jeans=None, thing=None) -> dict:
    return {1: CREAM, 2: mix(CREAM, (112, 62, 84), 0.38), 3: p["ink"], 4: coat or p["sea"], 5: jeans or p["sea2"],
            6: thing or p["foam"]}


def ease(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


# -- the country ---------------------------------------------------------------------------------


def line(y: float, amp: float, seed: int, n: int = 9, x0: float = L, x1: float = R):
    r = np.random.default_rng(seed)
    xs = np.linspace(x0, x1, n)
    ys = y + r.normal(0, amp, n)
    x = np.linspace(x0, x1, 90)
    t = np.interp(x, xs, np.arange(n))
    i = np.clip(t.astype(int), 0, n - 2)
    u = t - i
    u = u * u * (3 - 2 * u)
    return list(zip(x, ys[i] * (1 - u) + ys[i + 1] * u))


def ground(im, y, amp, seed, colour):
    pts = line(y, amp, seed)
    c = Cut().poly(pts + [(R, B), (L, B)])
    ink(im, c, colour)
    return pts


def drifts(im, y0, y1, n, colour, seed, x0=L, x1=R, size=1.0):
    """Wind-cut snow: long flat plates that widen towards us."""
    r = np.random.default_rng(seed)
    c = Cut()
    for i in range(n):
        f = (i + r.random()) / n
        y, k = y0 + (y1 - y0) * f ** 1.2, (0.3 + 1.2 * f) * size
        x, a, b = r.uniform(x0, x1), r.uniform(150, 380) * k, r.uniform(9, 20) * k
        c.poly([(x - a * .5, y + b * .2), (x - a * .15, y - b * .45), (x + a * .2, y - b * .3), (x + a * .5, y),
                (x + a * .18, y + b * .5), (x - a * .1, y + b * .3)])
    ink(im, c, colour)


def rimrock(im, x0, x1, y, h, p, seed, snow=None):
    """A low cliff of dark basalt: a long broken edge with snow lying on it, upright cracks, drifts up its foot."""
    r = np.random.default_rng(seed)
    n = max(24, round((x1 - x0) / max(10, h * .16)))
    xs = np.linspace(x0, x1, n)
    step = np.repeat(r.uniform(-.06, .06, n), r.integers(3, 8, n))[:n]  # a few shallow steps, never battlements
    env = np.interp(xs, [x0, x0 + (x1 - x0) * .16, x0 + (x1 - x0) * .55, x1 - (x1 - x0) * .22, x1], [0, .88, 1, .8, 0])
    top = y - h * (env * (.92 + step) + r.normal(0, .012, n))
    ink(im, Cut().poly(list(zip(xs, top)) + [(x1, y + h * .1), (x0, y + h * .1)]), p["dark"])
    c = Cut()
    for i in range(2, n - 2):
        t = top[i]
        if y - t > h * .4 and r.random() < .55:
            ln = (y - t) * r.uniform(.25, .7)
            c.gouge(xs[i], t + h * .1 + ln / 2 + r.uniform(0, h * .2), ln, max(2.5, h * .03), math.pi / 2 + r.normal(0, .10))
    ink(im, c, p["sea2"])
    low = top + h * np.clip(.05 + r.normal(0, .025, n) + .06 * (r.random(n) < .12), .02, .16)
    ink(im, Cut().poly(list(zip(xs, top - h * .035)) + list(zip(xs, low))[::-1]), snow or p["foam"])


def talus(im, x0, x1, y, h, colour, seed):
    """Snow banked against the foot of a cliff: a few soft heaps."""
    pts = line(y - h * .45, h * .30, seed, max(4, round((x1 - x0) / (h * 1.3))), x0, x1)
    ink(im, Cut().poly(pts + [(x1, y + 40), (x0, y + 40)]), colour)


def sage(im, x, y, s, p, seed, caps=True):
    """A sagebrush: short dark strokes fanning up from one root, a little snow lying on them."""
    r = np.random.default_rng(seed)
    c, k = Cut(), Cut()
    for _ in range(15):
        a = -math.pi / 2 + r.normal(0, .55)
        ln = s * r.uniform(.6, 1.1)
        c.gouge(x + math.cos(a) * ln * .5, y + math.sin(a) * ln * .5, ln, s * .11, a, r.normal(0, .4))
        if caps and r.random() < .5:
            k.ell(x + math.cos(a) * ln * .95, y + math.sin(a) * ln * .95, s * .12, s * .06)
    ink(im, c, p["dark"])
    ink(im, k, p["foam"])


def tracks(im, path, p, lit=None):
    """Holes left by legs in deep snow: (x, y, size, side) from far to near. `lit` colours the lip nearest to us."""
    a, b, c = Cut(), Cut(), Cut()
    for n, (x, y, s, side) in enumerate(path):
        r = np.random.default_rng(n + 5)
        x = x + side * s * .62
        k = r.uniform(.82, 1.15, 9)
        hole = [(math.cos(t) * s * .40 * q, math.sin(t) * s * .34 * q - (s * .20 if math.sin(t) < -.5 else 0))
                for t, q in zip(np.linspace(0, 2 * math.pi, 9, endpoint=False), k)]
        a.poly([(x + u, y + v) for u, v in hole])
        b.poly([(x + u * .72 - side * s * .05, y + v * .66 - s * .10) for u, v in hole])
        c.poly([(x + u * 1.25, y + v * 1.25 + s * .10) for u, v in hole])
    if lit:
        ink(im, c, lit)
    ink(im, a, p["sea2"])
    ink(im, b, p["sea"])


def bank(im, y, x, half, colour, lip, seed=1, tilt=0.0):
    """The snow between us and a pair of legs at `x`: one long drift, heaped where they broke through it."""
    r = np.random.default_rng(seed)
    pts = []
    for u in np.linspace(L, R, 60):
        k = (u - x) / half
        pts.append((u, y + tilt * (u - x) + 46 * (1 - math.exp(-(k / 2.1) ** 2)) + 9 * math.sin(k * 1.7 + seed)
                    + r.normal(0, 1.5)))
    ink(im, Cut().poly(pts + [(R, B), (L, B)]), colour)
    c = Cut()
    for k in (-1.05, -.5, .1, .62, 1.15):
        c.gouge(x + half * k, y + 20 + abs(k) * 16 + tilt * half * k, half * r.uniform(.42, .7), 12, r.normal(0, .10) + tilt, .35)
    ink(im, c, lip)


# -- layers --------------------------------------------------------------------------------------


@dataclass
class Layer:
    """One sheet of the picture at its distance from us (`depth`: 0 the far sky, 1 the person, more is nearer).
    `cloth`: the places the wind moves, see heat.bend."""
    im: Image.Image
    depth: float
    cloth: tuple = ()
    phase: float = 0.0
    at: tuple = (0, 0)

    def __post_init__(self):
        self.im = heat.finished(self.im)
        if self.im.getextrema()[3][0] == 255:  # a full sheet: nothing behind it shows
            return
        x0, y0, x1, y1 = self.im.getbbox()
        m = 24 if self.cloth else 0  # room for cloth to blow out of its own outline
        self.at = (max(0, x0 - m), max(0, y0 - m))
        self.im = self.im.crop((*self.at, min(self.im.width, x1 + m), min(self.im.height, y1 + m)))

    def draw(self, out, t, view):
        im, at = shown(bend(self.im, self.at, t, self.cloth, self.phase), view, self.depth, self.at)
        heat.over(out, im, at)


BREATH = 3.2  # seconds from one breath to the next


@dataclass
class Glow:
    """Somebody's warmth, on their own layer. It swells a little as they breathe in, and moves with their clothes."""
    heat: heat.Warmth
    depth: float
    cloth: tuple = ()
    phase: float = 0.0

    def draw(self, out, t, view):
        k = 1 - 0.05 * math.cos(2 * math.pi * t / BREATH)
        for mask, colour in zip(self.heat.masks(k), (GLOW2, GLOW)):
            m, at = shown(bend(mask, self.heat.at, t, self.cloth, self.phase), view, self.depth, self.heat.at)
            out.paste(colour, at, m)


@dataclass
class Shot:
    parts: list  # far to near
    a: View  # the camera when the picture starts
    b: View  # and when it ends

    def frame(self, t: float, u: float) -> Image.Image:
        k = 0.45 * u + 0.55 * ease(u)  # it is already moving when we cut in, and slows without stopping
        a, b = self.a, self.b
        view = View(a.x + (b.x - a.x) * k, a.y + (b.y - a.y) * k, a.zoom * (b.zoom / a.zoom) ** k, a.about)
        out = Image.new("RGB", (W, H), BLUE["ink"])
        for part in self.parts:
            part.draw(out, t, view)
        return heat.press(out)


def person(f: Figure, depth: float, lee: float, deep: float, cloth=(), seed=1, phase=0.0) -> list:
    im = sheet()
    f.draw(im)
    return [Glow(warmth([f], lee, deep, seed=seed), depth, cloth, phase), Layer(im, depth, cloth, phase)]


def snowfall(wind, p, heavy=1.0, phase=0.0, seed=1, clear=()):
    """One wind, three depths: fine and slow far off, clear flakes about the subject, a few big soft ones close to us."""
    n = [round(k * heavy) for k in (230, 90, 13)]
    far = Snow(n[0], wind, (.22, .5), 6.5, mix(p["pale"], p["foam"], .7), seed, 0, .85, phase)
    mid = Snow(n[1], wind, (.6, 1.05), 5.6, p["foam"], seed + 1, 0, 1, phase, clear)
    near = Snow(n[2], wind, (1.5, 2.5), 6.2, CREAM, seed + 2, 1.5, .62, phase, clear)
    return far, mid, near


def under(pts):
    """Everything below a line."""
    return Cut().poly(list(pts) + [(R, B), (L, B)])


# -- the pictures --------------------------------------------------------------------------------
# hook band above y 600, captions 1290 to 1480, the app's buttons right of x 910


def stormy(p, horizon, far, seed):
    """A heavy sky in two sheets: torn bands of cloud, the nearer one moving a little more."""
    a = sheet(p["sea2"])
    ink(a, under(line(horizon - 255, 20, seed + 5)), mix(p["sea2"], p["sky"], .5))
    b = sheet()
    ink(b, under(line(horizon - 160, 26, seed + 1)), far)
    return [Layer(a, .06), Layer(b, .16)]


def shot_parting():
    """From inside the cave: the two who stay, the man who goes, the storm and all that empty snow."""
    p = BLUE
    snow = mix(p["pale"], p["foam"], .55)
    hills = sheet()
    rimrock(hills, 640, 960, 846, 36, {**p, "dark": p["sea2"], "sea2": p["sky"]}, 8)
    land = sheet()
    ink(land, under(line(842, 6, 14)), snow)
    drifts(land, 870, 1330, 15, p["foam"], 5, size=.8)
    for x, y, s in ((925, 935, 34), (600, 868, 14), (985, 885, 17)):
        sage(land, x, y, s, p, x)
    far, mid, near = snowfall((430, 170), p, 1.0, .6, 61, ((770, 770, 70, 80), (270, 880, 120, 110)))
    him = Figure("ep11-walk/walk", 700, 1478, .765, inks(p, p["dark"], p["sea"]), floor=1262, hips=0.38)
    front = sheet()
    ink(front, Cut().poly([(520, 1420), (540, 1286), (610, 1256), (700, 1250), (790, 1254), (880, 1284), (930, 1420)]), snow)
    c = Cut()
    for x, y, a in ((605, 1290, 90), (735, 1276, 110), (840, 1302, 70)):
        c.gouge(x, y, a, 10, .03, .3)
    ink(front, c, p["foam"])
    # the rock round the opening, with its floor, and her on it
    r = np.random.default_rng(4)
    rock = sheet()
    hole = [(22, 1362), (30, 1150), (52, 960), (112, 790), (226, 690), (420, 634), (690, 612), (862, 660), (958, 780),
            (1000, 960), (1016, 1160), (1032, 1300), (1038, 1400), (22, 1400)]
    c = Cut().poly([(L, 0 - PAD), (R, 0 - PAD), (R, B), (L, B)])
    c.poly([(x + r.normal(0, 5), y + r.normal(0, 5)) for x, y in hole], 0)
    ink(rock, c, p["dark"])
    c = Cut()
    for x, y, a, b in ((96, 700, 50, 34), (990, 690, 46, 40), (1052, 1010, 16, 90), (-4, 800, 18, 60)):
        c.poly([(x - a, y + b * .3), (x - a * .4, y - b), (x + a * .7, y - b * .6), (x + a, y + b * .2), (x + a * .1, y + b * .7)])
    ink(rock, c, mix(p["dark"], p["sea"], .7))
    floor = sheet()
    ink(floor, under([(L, 1374), (300, 1338), (700, 1352), (R, 1328)]), p["sea"])
    c = Cut()
    for _ in range(14):
        c.gouge(r.uniform(L, R), r.uniform(1400, 1900), r.uniform(120, 320), r.uniform(10, 22), r.normal(0, .06))
    ink(floor, c, p["sea2"])
    her = Figure("ep11-walk/jenback", 318, 1416, .76, inks(p, p["sea"], p["sea2"], p["pale"]), floor=1392)
    parts = stormy(p, 860, p["sky"], 4) + [
        Layer(hills, .28), Layer(land, .5), far,
        *person(him, .62, EAST - .5, 46, ((772, 700, 72, 60, 11, .2), (640, 790, 110, 74, 13, .2), (660, 1080, 150, 74, 16, .1)), 3, .6),
        Layer(front, .64), mid, Layer(rock, 1.12), Layer(floor, 1.0),
        *person(her, 1.0, EAST - .5, 48, seed=1)]
    return Shot(parts, View(-34, 4, 1.0, (700, 850)), View(44, -8, 1.2, (700, 850)))


def shot_cave():
    """Low inside the cave: rock close overhead, daylight at one side."""
    p = BLUE
    back = sheet(p["sky"])
    c = Cut()
    r = np.random.default_rng(3)
    for x, y, a in ((160, 1010, 1.2), (640, 850, 1.9), (610, 1020, 1.7), (690, 1130, 1.6), (-40, 1120, 1.4)):
        c.gouge(x, y, 120, 14, a, r.normal(0, .3))
    ink(back, c, p["sea2"])
    ink(back, Cut().poly([(760, 1500), (752, 1080), (800, 880), (900, 760), (R, 690), (R, 1500)]), p["foam"])
    ink(back, Cut().poly([(745, 1500), (752, 1120), (860, 1070), (R, 1000), (R, 1500)]), mix(p["foam"], CREAM, .55))
    floor = sheet()
    ink(floor, under([(L, 1332), (380, 1306), (760, 1330), (R, 1300)]), p["sea"])
    c = Cut()
    for _ in range(13):
        c.gouge(r.uniform(L, R), r.uniform(1380, 1900), r.uniform(120, 320), r.uniform(10, 22), r.normal(0, .06))
    ink(floor, c, p["sea2"])
    roof = sheet()
    ink(roof, Cut().poly([(L, -PAD), (R, -PAD), (R, 700), (985, 736), (900, 736), (846, 790), (700, 752), (520, 684),
                          (330, 700), (170, 790), (70, 950), (30, 1180), (-10, 1400), (L, 1420)]), p["dark"])
    c = Cut()
    for x, y, a, b in ((430, 656, 110, 18), (150, 732, 60, 40), (800, 712, 80, 24), (0, 1000, 20, 90), (990, 684, 60, 22)):
        c.poly([(x - a, y + b * .3), (x - a * .4, y - b), (x + a * .7, y - b * .6), (x + a, y + b * .2), (x + a * .1, y + b * .7)])
    ink(roof, c, mix(p["dark"], p["sea"], .7))
    her = Figure("ep11-walk/jen", 430, 1392, .82, inks(p, p["dark"], p["sea"], p["pale"]), floor=1384)
    parts = [Layer(back, .45), Layer(floor, .98), *person(her, 1.0, WEST + .28, 52, seed=4),
             Puffs(474, 908, p["foam"], 1.0, (215, -62), 1.0, BREATH, .9, 1.9, 15, .3, .7, 4), Layer(roof, 1.3)]
    return Shot(parts, View(-44, -8, 1.17, (430, 880)), View(38, 6, 1.0, (430, 880)))


def shot_hands():
    """Snow for water: two bare hands held level like a bowl, a heap of snow in the palms."""
    p = BLUE
    land = sheet()
    ink(land, under(line(846, 7, 24)), mix(p["pale"], p["foam"], .35))
    drifts(land, 870, 1100, 8, p["foam"], 25, size=.8)
    sage(land, 70, 900, 26, p, 90)
    rock = sheet()
    c = Cut().poly([(L, -PAD), (R, -PAD), (R, B), (L, B)])
    c.poly([(L, 700), (60, 640), (250, 612), (430, 640), (560, 716), (622, 830), (640, 950), (L, 966)], 0)
    ink(rock, c, p["sea2"])  # daylight on the wall, so that the picture is not dark
    for x, y, w in ((760, 700, 90), (900, 742, 60), (690, 660, 50)):
        ink(rock, Cut().poly([(x, y), (x + w, y - 22), (x + 1.5 * w, y + 12), (x + .6 * w, y + 34)]), p["sea"])
    ink(rock, under([(L, 1380), (380, 1400), (760, 1384), (R, 1404)]), p["sea"])
    hands = Figure("ep11-walk/hands", 645, 1290, .98, inks(p, p["sea"]))
    skin = copy.copy(hands)  # the snow is not warm: the glow belongs to the hands and sleeves alone
    skin.body = ImageChops.subtract(hands.body, hands.masks[6])
    im = sheet()
    hands.draw(im)
    parts = stormy(p, 846, p["sky"], 17) + [
        Layer(land, .45), Snow(150, (-190, 150), (.25, .6), 7, p["foam"], 71, phase=1.2), Layer(rock, .8),
        Glow(warmth([skin], -math.pi / 2, 28, seed=5), 1.05), Layer(im, 1.05),
        Grains((330, 880), (470, 806), (-330, -70), 62, .95, 260, 4.2, p["foam"], 1.05, 1.2, 6)]
    return Shot(parts, View(-40, 34, 1.0, (420, 960)), View(24, -22, 1.13, (420, 960)))


def shot_legs():
    """Light shoes and deep snow."""
    p = BLUE
    hills = sheet()
    rimrock(hills, 560, 1130, 905, 62, {**p, "dark": p["sea2"], "sea2": p["sky"]}, 15)
    land = sheet()
    ink(land, under(line(902, 8, 19)), p["pale"])
    drifts(land, 930, 1330, 14, p["foam"], 23, size=.9)
    for x, y, s in ((985, 965, 36), (60, 940, 22)):
        sage(land, x, y, s, p, x)
    far, mid, near = snowfall((-560, 170), p, 1.15, 2.2, 31)
    legs = Figure("ep11-walk/legs", 470, 1366, .95, inks(p, p["pale"], p["sea"], p["foam"]), floor=1284, hips=0.36)
    front = sheet()
    bank(front, 1284, 520, 330, p["foam"], CREAM, 5, .0)
    drifts(front, 1420, 1990, 10, p["pale"], 27, size=1.1)
    parts = stormy(p, 925, p["sky"], 21) + [
        Layer(hills, .25), Layer(land, .55), far, *person(legs, 1.0, WEST, 50, (), 6, 2.2), mid, Layer(front, 1.06),
        Grains((130, 1205), (245, 1262), (-90, 10), 26, .8, 620, 4.0, CREAM, 1.0, 2.2, 7),  # falling from the lifted heel
        Grains((560, 1284), (850, 1296), (-300, -150), 70, .9, 420, 4.5, CREAM, 1.06, 2.2, 8),
        Grains((110, 1292), (330, 1288), (-340, -120), 60, .9, 380, 4.2, CREAM, 1.06, 2.2, 9), near]
    return Shot(parts, View(-84, 0, 1.0, (470, 900)), View(80, 4, 1.07, (470, 900)))


def shot_ledge():
    """The cave from outside: one small dark mouth under a rock ledge, and one line of tracks away from it."""
    p = BLUE
    sky = sheet(p["sky"])
    far = sheet()
    ink(far, under(line(740, 16, 6)), mix(p["sky"], p["pale"], .5))
    cliff = sheet()
    ink(cliff, under(line(792, 12, 23)), p["pale"])
    rimrock(cliff, L - 40, R + 40, 1062, 262, p, 31)
    ink(cliff, Cut().poly([(296, 1090), (318, 1004), (372, 962), (470, 946), (590, 954), (654, 986), (690, 1040), (700, 1090)]), p["ink"])
    ink(cliff, Cut().poly([(250, 962), (330, 912), (520, 896), (690, 918), (752, 966), (690, 972), (590, 942), (470, 934), (360, 952), (300, 984)]), p["sea2"])
    ink(cliff, Cut().poly([(262, 950), (332, 908), (520, 892), (686, 914), (740, 954), (640, 922), (500, 908), (360, 926)]), p["foam"])
    her = Figure("ep11-walk/jenback", 500, 1082, .158, inks(p, p["sea2"], p["sky"], p["pale"]))
    land = sheet()
    talus(land, L, 300, 1075, 84, p["foam"], 5)
    talus(land, 700, R, 1075, 96, p["foam"], 6)
    ink(land, under(line(1066, 9, 33)), p["foam"])
    drifts(land, 1090, 1990, 22, p["pale"], 35, size=1.0)
    path = []
    for i in range(14):
        f = i / 12
        path.append((520 - 90 * f + 70 * math.sin(f * 3), 1100 + 800 * f ** 1.55, 15 + 86 * f ** 1.3, (-1) ** i))
    tracks(land, path, p, CREAM)
    for x, y, s in ((120, 1150, 62), (760, 1108, 40)):
        sage(land, x, y, s, p, x)
    bush = sheet()
    for x, y, s in ((935, 1215, 96), (1040, 1330, 120)):
        sage(bush, x, y, s, p, x)
    far_, mid, near = snowfall((230, 130), p, .8, 3.1, 41)
    parts = [Layer(sky, .05), Layer(far, .15), Layer(cliff, .5), *person(her, .5, -.6, 30, seed=5), Layer(land, .56),
             far_, mid, Layer(bush, 1.25), near]
    return Shot(parts, View(16, -84, 1.5, (500, 1010)), View(-12, 40, 1.0, (500, 1010)))


def shot_look():
    """He looks back once: the ledge is already small, and the two in it are one point of warmth."""
    p = BLUE
    sky = sheet(p["sky"])
    hill = sheet()
    ink(hill, under(line(770, 20, 8)), mix(p["sky"], p["pale"], .45))
    cliff = sheet()
    rimrock(cliff, -90, 350, 902, 84, {**p, "dark": p["sea"], "sea2": p["sky"]}, 15)
    ink(cliff, Cut().poly([(130, 906), (136, 874), (156, 860), (182, 864), (196, 906)]), p["ink"])
    two = Figure("ep11-walk/jenback", 164, 908, .042, inks(p, p["dark"], p["dark"]))
    land = sheet()
    ink(land, under(line(900, 8, 19)), p["pale"])
    drifts(land, 930, 1330, 14, p["foam"], 23, size=.9)
    path = [(165 + 330 * f ** 1.2, 914 + 420 * f ** 1.5, 6 + 46 * f, (-1) ** i) for i, f in enumerate(np.linspace(0, .9, 14))]
    tracks(land, path, p)
    for x, y, s in ((960, 960, 34), (840, 930, 20), (1010, 1090, 60)):
        sage(land, x, y, s, p, x)
    him = Figure("ep11-walk/look", 600, 1590, .90, inks(p, p["dark"], p["sea"]), floor=1312, hips=0.6)
    far, mid, near = snowfall((470, 160), p, 1.0, 4.4, 36, ((590, 740, 90, 75),))
    front = sheet()
    bank(front, 1306, 600, 180, p["foam"], CREAM, 5, -.02)
    drifts(front, 1420, 1990, 10, p["pale"], 27, size=1.1)
    parts = [Layer(sky, .05), Layer(hill, .15), Layer(cliff, .3), *person(two, .3, -math.pi / 2, 17, seed=2), Layer(land, .5),
             far, *person(him, 1.0, EAST, 52, ((606, 684, 100, 62, 12, .1), (715, 850, 90, 96, 14, .1), (690, 1165, 130, 90, 24, .1)),
                          6, 4.4), mid, Layer(front, 1.1), near, Sweep(LOOK - .5, seed=5, clear=((590, 750, 110, 95),))]
    return Shot(parts, View(92, 0, 1.0, (600, 660)), View(-88, 0, 1.05, (600, 660)))


def walk_at(f: float):
    """Where his track runs, from the cave (0) to the bottom of the picture (1)."""
    return 300 + 330 * f ** .9 + 62 * math.sin(f * 7.5), 772 + 560 * f ** 1.12


def shot_wide():
    """From high up: the ledge at the top, one line of tracks, one man, and all the snow there is. This one is held."""
    p = BLUE
    sky = sheet(p["sky"])
    ledge = sheet()
    ink(ledge, under(line(706, 8, 9)), p["pale"])
    rimrock(ledge, 90, 560, 760, 62, p, 25)
    ink(ledge, Cut().poly([(262, 764), (270, 736), (296, 724), (322, 730), (336, 764)]), p["ink"])
    two = Figure("ep11-walk/jenback", 300, 768, .052, inks(p, p["dark"], p["dark"]))
    land = sheet()
    ink(land, under(line(764, 5, 10)), p["pale"])
    drifts(land, 790, 1990, 36, mix(p["pale"], p["foam"], .6), 37, size=1.1)
    r = np.random.default_rng(8)
    for _ in range(18):
        f = r.random() ** .7
        x, y = r.uniform(L, R), 800 + 1080 * f
        if abs(x - walk_at(min(1, f * 1.9))[0]) > 130:
            sage(land, x, y, 9 + 40 * f, p, int(x) + 200)
    head, n = .74, 46
    tracks(land, [(*walk_at(i / n), 6 + 13 * i / n, (-1) ** i) for i in range(n) if i / n < head - .012], p)
    x, y = walk_at(head)
    him = Figure("ep11-walk/walk", x + 6, y + 58, .19, inks(p, p["ink"], p["dark"]), floor=y, hips=0.38)
    foot = sheet()
    ink(foot, Cut().poly([(x - 60, y + 6), (x - 20, y - 5), (x + 30, y - 4), (x + 66, y + 6), (x + 50, y + 74), (x - 50, y + 74)]), p["pale"])
    parts = [Layer(sky, .1), Layer(ledge, .5), *person(two, .5, -math.pi / 2, 20, seed=2), Layer(land, .56),
             *person(him, .56, EAST, 22, seed=6), Layer(foot, .56),
             *snowfall((300, 120), p, .8, 5.0, 44, ((512, 1125, 110, 110),)), Sweep(-.5, seed=5)]
    return Shot(parts, View(24, -20, 1.38, (505, 1080)), View(-18, 16, 1.0, (505, 1080)))


def shot_stop():
    p = BLUE
    land = sheet()
    ink(land, under(line(985, 10, 39)), p["pale"])
    drifts(land, 1010, 1340, 12, p["foam"], 43, size=1.0)
    for x, y, s in ((90, 1040, 40), (985, 1060, 46)):
        sage(land, x, y, s, p, x)
    him = Figure("ep11-walk/stop", 440, 1535, 1.0, inks(p, p["dark"], p["sea"]), floor=1330, hips=0.45)
    far, mid, near = snowfall((-680, 250), p, 2.0, 5.6, 51, ((640, 800, 100, 100),))
    front = sheet()
    bank(front, 1328, 425, 180, p["foam"], CREAM, 7, .03)
    drifts(front, 1430, 1990, 10, p["pale"], 47, size=1.1)
    tracks(front, [(230, 1385, 60, 1), (120, 1410, 64, -1), (0, 1440, 70, 1)], p, CREAM)
    parts = stormy(p, 960, p["sky"], 38) + [
        Layer(land, .5), far, *person(him, 1.0, WEST, 54, ((210, 1000, 130, 120, 28, WEST), (672, 842, 84, 74, 17, WEST),
                                                          (540, 735, 80, 90, 11, WEST)), 8, 5.6), mid, Layer(front, 1.1),
        Grains((150, 1345), (620, 1345), (-460, -90), 90, .9, 260, 4.2, CREAM, 1.1, 5.6, 10), near]
    return Shot(parts, View(26, 6, 1.0, (520, 720)), View(-24, 4, 1.15, (520, 720)))


def shot_road():
    p = BLUE
    sky = sheet(mix(p["pale"], p["foam"], .25))
    hill = sheet()
    ink(hill, under(line(842, 14, 62)), mix(p["foam"], CREAM, .35))
    cliff = sheet()
    rimrock(cliff, 540, R + 60, 962, 74, {**p, "dark": p["sky"], "sea2": p["pale"]}, 63, CREAM)
    land = sheet()
    ink(land, under(line(958, 7, 64)), p["foam"])
    drifts(land, 980, 1160, 9, p["pale"], 65, size=.7)
    for x, y, s in ((60, 1030, 34), (970, 1050, 40)):
        sage(land, x, y, s, p, x)
    # a gravel county road, ploughed, with a bank of snow on each side
    road = sheet()
    ink(road, Cut().poly([(L, 1190), (R, 1102), (R, 1260), (L, 1380)]), p["sky"])
    ink(road, Cut().poly([(L, 1164), (260, 1146), (640, 1108), (R, 1072), (R, 1108), (L, 1200)]), CREAM)
    Figure("ep11-walk/grader", 455, 1262, .66, {1: CREAM, 2: CREAM, 3: p["ink"], 4: p["foam"], 5: p["pale"], 6: p["sea"]}).draw(road)
    man = Figure("ep11-walk/worker", 850, 1330, .37, inks(p, p["dark"], p["sea"]), floor=1322, hips=0.58)
    near = sheet()
    ink(near, under([(L, 1376), (300, 1336), (700, 1300), (R, 1236)]), p["foam"])
    drifts(near, 1430, 1990, 11, p["pale"], 67, size=1.1)
    parts = [Layer(sky, .05), Layer(hill, .15), Layer(cliff, .28), Layer(land, .5), Layer(road, .8),
             Puffs(745, 984, p["sea2"], .8, (95, -250), 1.1, .5, .5, 1.9, 6, 0, .65, 7),  # the engine is running
             *person(man, .8, .1, 28, ((875, 1155, 62, 54, 11, .1),), 9, .3), Layer(near, 1.05), *snowfall((90, 90), p, .45, .3, 66, ((845, 1000, 90, 80),))]
    return Shot(parts, View(-76, 0, 1.0, (790, 980)), View(46, -8, 1.2, (790, 980)))


def far_country(p, seed=72):
    sky = sheet(p["pale"])
    hill = sheet()
    ink(hill, under(line(786, 16, seed)), mix(p["foam"], CREAM, .25))
    cliff = sheet()
    rimrock(cliff, -100, 520, 908, 86, {**p, "dark": p["sky"], "sea2": p["pale"]}, 73, CREAM)
    return [Layer(sky, .05), Layer(hill, .15), Layer(cliff, .28)]


def shot_seen():
    """The worker sees somebody out there."""
    p = palette(.5)
    land = sheet()
    ink(land, under(line(902, 8, 74)), p["foam"])
    drifts(land, 930, 1330, 14, mix(p["foam"], p["pale"], .6), 75, size=.9)
    for x, y, s in ((60, 1010, 40), (500, 950, 22), (40, 1210, 66)):
        sage(land, x, y, s, p, x)
    tracks(land, [(262 + 28 * f, 915 + 160 * f, 7 + 20 * f, (-1) ** i) for i, f in enumerate(np.linspace(0, .72, 7))], p)
    him = Figure("ep11-walk/front", 290, 1172, .30, inks(p, p["dark"], p["sea"]), floor=1096, hips=0.55)
    foot = sheet()
    ink(foot, Cut().poly([(180, 1116), (235, 1094), (290, 1088), (345, 1093), (400, 1118), (380, 1190), (200, 1190)]), p["foam"])
    man = Figure("ep11-walk/worker", 690, 1690, .96, inks(p, p["sea"], p["sea2"]), flip=True, floor=1396, hips=0.58)
    near = sheet()
    bank(near, 1392, 690, 210, mix(p["foam"], CREAM, .45), CREAM, 9, -.02)
    drifts(near, 1600, 1990, 8, p["pale"], 80, size=1.1)
    parts = far_country(p) + [
        Layer(land, .5), *person(him, .52, 2.9, 30, seed=11), Layer(foot, .52), *snowfall((-110, 90), p, .45, 1.5, 81)[:2],
        *person(man, 1.0, .2, 46, ((850, 1255, 110, 84, 16, WEST),), 12, 1.5), Layer(near, 1.08)]
    return Shot(parts, View(-20, 0, 1.0, (290, 820)), View(18, 0, 1.17, (290, 820)))


def shot_found():
    """A man comes out of the snow."""
    p = palette(.5)
    land = sheet()
    ink(land, under(line(902, 8, 74)), p["foam"])
    drifts(land, 930, 1330, 14, mix(p["foam"], p["pale"], .6), 78, size=.9)
    for x, y, s in ((60, 1010, 40), (880, 985, 36), (985, 1130, 70)):
        sage(land, x, y, s, p, x)
    tracks(land, [(300 + 150 * f, 915 + 330 * f, 7 + 44 * f, (-1) ** i) for i, f in enumerate(np.linspace(0, .86, 10))], p)
    him = Figure("ep11-walk/front", 480, 1650, 1.0, inks(p, p["dark"], p["sea"]), floor=1318, hips=0.55)
    far, mid, near = snowfall((-130, 100), p, .55, 2.6, 82, ((470, 720, 110, 110),))
    front = sheet()
    bank(front, 1310, 480, 190, mix(p["foam"], CREAM, .45), CREAM, 6, .01)
    drifts(front, 1560, 1990, 8, p["pale"], 83, size=1.1)
    parts = far_country(p) + [
        Layer(land, .5), far, *person(him, 1.0, 2.9, 52, ((340, 1175, 110, 90, 22, WEST), (372, 785, 80, 80, 13, WEST)), 13, 2.6),
        mid, Layer(front, 1.1), near]
    return Shot(parts, View(14, 0, 1.0, (480, 760)), View(-10, 0, 1.16, (480, 760)))


# (starts at this second of the untrimmed Short, picture); cut on the words of the narration
SHOTS = [
    (0.00, shot_parting),  # "In the morning, Jim sets out alone."
    (2.58, shot_cave),     # "Jennifer and Clayton stay in the cave."
    (5.33, shot_hands),    # "They have no food. No water but snow."
    (7.99, shot_legs),     # "Here's what he has going for him,"
    (10.18, shot_ledge),   # "and it's our reading, not a source's."
    (12.59, shot_look),    # "He knows exactly where his family is."
    (15.10, shot_wide),    # "He's the only person in the world who does."
    (18.33, shot_stop),    # "If he stops, nobody finds the cave."
    (20.96, shot_road),    # "Day eight. Wednesday, the sixth of January."
    (24.03, shot_seen),    # "A county road worker"
    (25.40, shot_found),   # "sees a man come out of the snow."
]


@lru_cache(2)
def shot(i: int) -> Shot:
    return SHOTS[i][1]()


def cuts(dur: float, lead: float, shots=None) -> list[tuple[float, float]]:
    """Each picture's start and end in the finished Short, whose first `lead` seconds were trimmed."""
    a = [max(0.0, s - lead) for s, _ in shots or SHOTS] + [dur]
    return list(zip(a, a[1:]))


def frame(n: int, dur: float, lead: float, shots=None, make=None) -> Image.Image:
    """Frame number `n` of the Short."""
    t = n / FPS
    spans = cuts(dur, lead, shots)
    i = max(k for k, (a, _) in enumerate(spans) if t >= a - 1e-6)
    a, b = spans[i]
    return (make or shot)(i).frame(t - a, min(1.0, (t - a) / (b - a)))


def _raw(a) -> bytes:
    return frame(*a).tobytes()


def render(out: Path, dur: float, lead: float = 0.0, workers: int = 2, raw_=None) -> Path:
    """The whole picture track, silent, 1080x1920."""
    import multiprocessing as mp
    n = math.ceil(dur * FPS) + 1
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-vf",
           "scale=out_color_matrix=bt709:out_range=tv", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
           "-color_primaries", "bt709", "-color_trc", "bt709", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with mp.get_context("fork").Pool(workers) as pool:
        for raw in pool.imap(raw_ or _raw, [(i, dur, lead) for i in range(n)], chunksize=8):
            p.stdin.write(raw)
    p.stdin.close()
    if p.wait():
        raise RuntimeError("ffmpeg failed")
    return out
