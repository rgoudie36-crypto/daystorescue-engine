"""Private test: the first 23 seconds of the Grand Canyon story, picture to go with mix3.

Real canyon footage (National Park Service, public domain), then one unbroken climb out of the
canyon into the night he jumped. Only the sky, plane and town lights are drawn.
Usage: python opening.py CLIPS_DIR SOUND.mp3 FONT.ttf OUT.mp4 [--sheet SHEET.jpg]
"""
import math
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, LEN = 720, 1280, 24, 23.4
CLIMB, FALL, OPEN, BLINK, CRASH = 8.65, 15.85, 16.87, 19.75, 22.02
WORDS = [
    (0.2, 2.1, "I jumped out of a plane\nlast night."), (2.25, 5.2, "I have no idea\nwhere I am."),
    (5.34, 7.1, "Two of my crew\njumped too."), (7.19, 8.3, "HEY!"),
    (8.65, 11.3, "I was aiming\nfor a town."), (11.45, 13.3, "I saw the lights."),
    (13.43, 15.8, "BAIL OUT, NOW!"), (17.72, 19.7, "There's the town!"), (20.4, 21.95, "Where'd they go?"),
]
rng = np.random.default_rng(7)


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def clip(path, start, secs, cx, speed=1.0):
    """Vertical crop of a landscape clip; cx is the crop center, 0 to 1."""
    x = f"(iw-ih*9/16)*{cx}"
    vf = f"setpts=(PTS-STARTPTS)/{speed},fps={FPS},crop=ih*9/16:ih:{x}:0,scale={W}:{H}"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(secs * speed + .5), "-i", path,
                          "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def grade(a, light=1.0):
    """First light: a touch cooler and deeper, never murky."""
    a = a.astype(np.float32) / 255
    a = np.clip((a - .5) * 1.18 + .5, 0, 1)
    return np.clip(a * np.array([.98, .95, 1.04]) * light, 0, 1) * 255


def night(h, w=W):
    y = np.linspace(0, 1, h)[:, None, None]
    top, low = np.array([10, 14, 38.]), np.array([44, 52, 98.])
    return np.broadcast_to(top + (low - top) * y ** 1.5, (h, w, 3)).copy()


def stars(img, n):
    h, w = img.shape[:2]
    ys, xs, b = (rng.random(n) ** 1.3 * h).astype(int), rng.integers(1, w - 2, n), rng.random(n) ** 2.2
    for y, x, v in zip(ys, xs, b):
        img[y:y + 2, x:x + 2] += 70 + 185 * v
        if v > .5:
            img[max(0, y - 1):y + 3, x - 1:x + 3] += 60 * v
    return np.clip(img, 0, 255)


def plane(t, s=1.0, burn=1.0):
    """A B-24 seen from below: long thin wing, four engines, twin tail. One engine burns."""
    c = Image.new("RGBA", (1000, 1000))
    d = ImageDraw.Draw(c)
    k = (13, 14, 24, 255)
    fire = Image.new("RGBA", c.size)
    f = ImageDraw.Draw(fire)
    r = np.random.default_rng(int(t * FPS))
    for i in range(46):                                         # flame and smoke stream back from the wing
        q = i / 46
        x, y = 330 + r.normal(0, 5 + 26 * q), 440 + 520 * q * burn
        z = (13 + 36 * q) * (.35 + .65 * burn)
        col = (255, int(225 - 150 * q), int(130 - 110 * q), int(235 * (1 - q) ** 1.1))
        f.ellipse((x - z, y - z, x + z, y + z), fill=col)
    glow = fire.filter(ImageFilter.GaussianBlur(42))
    fire = fire.filter(ImageFilter.GaussianBlur(9))
    c.alpha_composite(glow)
    c.alpha_composite(fire)
    d.polygon([(500, 395), (60, 432), (60, 452), (500, 482), (940, 452), (940, 432)], fill=k)
    d.rounded_rectangle((470, 230, 530, 800), 30, fill=k)
    d.polygon([(476, 700), (524, 700), (510, 850), (490, 850)], fill=k)
    d.rounded_rectangle((370, 770, 630, 806), 10, fill=k)
    for x in (372, 628):
        d.ellipse((x - 13, 745, x + 13, 850), fill=k)
    for x in (215, 330, 670, 785):
        d.rounded_rectangle((x - 17, 372, x + 17, 455), 14, fill=k)
    lit = Image.new("RGBA", c.size)                              # soft firelight on the metal near the flames
    ImageDraw.Draw(lit).ellipse((250, 380, 500, 780), fill=(255, 128, 48, int(120 * burn)))
    lit = lit.filter(ImageFilter.GaussianBlur(45))
    body = c.getchannel("A").point(lambda v: 255 if v > 250 else 0)
    c = Image.composite(Image.alpha_composite(c, lit), c, body)
    z = int(1000 * s)
    return c.rotate(-24 + 1.5 * math.sin(t * 2.2), resample=Image.BICUBIC).resize((z, z), Image.LANCZOS)


SKY_H = 2100
SKY = stars(night(SKY_H), 620)


def climb(foot, t):
    """One move: out of the canyon, up through the dawn and back into the night."""
    u = ease((t - CLIMB) / (12.9 - CLIMB))
    ground = grade(foot, 1 - .72 * u)
    hold = SKY * 1.0
    dawn = ground[4:14].mean((0, 1))
    m = np.linspace(0, 1, SKY_H)[:, None, None] ** 5            # sky picks up the footage's own sky color
    tall = np.concatenate([hold * (1 - m) + dawn * m, ground])
    fade = np.linspace(0, 1, 150)[:, None, None]
    tall[SKY_H:SKY_H + 150] = dawn * (1 - fade) + tall[SKY_H:SKY_H + 150] * fade
    y = int(SKY_H * (1 - u))
    img = Image.fromarray(np.clip(tall[y:y + H], 0, 255).astype(np.uint8))
    if t > 10.9:
        q = (t - 10.9) / (FALL - 10.9)
        s = .62 + .3 * q
        away = max(0, t - 15.0) / (FALL - 15.0)                 # he is out: the plane drops away above him
        s *= 1 - .72 * ease(away)
        p = plane(t, s)
        img.paste(p, (int(W / 2 - p.width / 2 + 90 - 130 * q), int(470 - 330 * ease(away) - p.height / 2 - y)), p)
    return img


GROUND_LIGHTS = [(rng.normal(0, 1), abs(rng.normal(0, .45)), rng.random(), rng.integers(0, 3)) for _ in range(230)]
RIM = np.cumsum(rng.normal(0, 7, 60))
RIM -= np.linspace(RIM[0], RIM[-1], 60) + 0
WALL = np.cumsum(rng.normal(0, 9, 60))
WALL -= np.linspace(WALL[0], WALL[-1], 60)
FSKY = stars(night(1700, 1300), 760)


def fall(t):
    """Through his eyes: the town ahead, then the canyon rim rises over it like a blind."""
    q = t - FALL
    free = max(0, 1 - max(0, t - OPEN) / .5) if t > OPEN else 1
    sway = math.sin((t - OPEN) * 1.9) * (1 - free)
    yy = int(330 + 90 * math.sin(q * 9) * free - 10 * abs(sway))
    xx = int(290 + 55 * sway + 130 * math.sin(q * 6) * free)
    img = Image.fromarray(FSKY[yy - 230:yy - 230 + H, xx:xx + W].astype(np.uint8))
    d = ImageDraw.Draw(img)
    hor = 700 - (yy - 330)
    d.rectangle((0, hor, W, H), fill=(15, 17, 34))
    near = 1 + .75 * ease((t - FALL) / (BLINK - FALL))
    glow = Image.new("RGB", (W, H))
    g = ImageDraw.Draw(glow)
    for x, y, b, c in GROUND_LIGHTS:
        px, py = W / 2 - (xx - 290) + x * 95 * near, hor + 16 + y * 95 * near
        r = (1.2 + 2 * b) * near
        col = [(255, 206, 128), (255, 232, 186), (255, 182, 92)][c]
        g.ellipse((px - r, py - r, px + r, py + r), fill=col)
    a = np.asarray(img, np.float32) + np.asarray(glow.filter(ImageFilter.GaussianBlur(11)), np.float32) * 1.5 + np.asarray(glow, np.float32)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    up = ease((t - BLINK) / .55)
    if up > 0:
        more = ease((t - BLINK) / (CRASH - BLINK))
        top = H + 60 - up * (H + 60 - hor + 45) - more * 330
        xs = np.linspace(-20, W + 20, 60)
        d = ImageDraw.Draw(img)
        d.polygon([(x, top + r) for x, r in zip(xs, RIM)] + [(W + 20, H + 400), (-20, H + 400)], fill=(6, 6, 13))
        side = more * 210                                       # walls close in on both sides
        ys = np.linspace(-20, H + 20, 60)
        d.polygon([(side + r * more - 20, y) for y, r in zip(ys, WALL)] + [(-60, H), (-60, 0)], fill=(6, 6, 13))
        d.polygon([(W - side - r * more + 20, y) for y, r in zip(ys, WALL[::-1])] + [(W + 60, H), (W + 60, 0)], fill=(6, 6, 13))
    if t < OPEN + .1:
        n = 3
        k = np.asarray(img, np.float32)
        img = Image.fromarray(np.mean([np.roll(k, i * 11, 0) for i in range(n)], 0).astype(np.uint8))
    return img


def words(img, t, font, small):
    d = ImageDraw.Draw(img)
    for a, b, s in WORDS:
        if a - .02 <= t < min([b + .12] + [w[0] - .02 for w in WORDS if w[0] > a]):
            col = (255, 196, 92) if s.isupper() else (255, 255, 255)
            d.multiline_text((W / 2, 930), s, font=font, fill=col, anchor="mm", align="center", spacing=12,
                             stroke_width=7, stroke_fill=(8, 9, 18))
    d.text((W / 2, 74), "Dramatized from a true story, 1944", font=small, fill=(255, 255, 255), anchor="mm",
           stroke_width=4, stroke_fill=(8, 9, 18))
    if CRASH + .35 < t < CRASH + 1.4:
        d.text((W / 2, H / 2), "DAY 1", font=font.font_variant(size=120), fill=(255, 196, 92), anchor="mm")
    return img


def main():
    d, sound, face, out = sys.argv[1:5]
    font, small = ImageFont.truetype(face, 62), ImageFont.truetype(face, 27)
    drop = clip(f"{d}/08_4cf27085.mp4", 8, 2.3, .5, 1.6)
    wide = clip(f"{d}/08_042a6d87.mp4", 2, 3.2, .5, 1.5)
    wall = clip(f"{d}/10_44f52145.mp4", 14, 3.6, .35, 1.3)
    rise = clip(f"{d}/08_042a6d87.mp4", 9, 7.4, .42, 1.0)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-i", sound, "-c:v", "libx264", "-crf", "19", "-preset", "medium",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out],
                           stdin=subprocess.PIPE)
    keep = []

    def frame(i):
        t = i / FPS
        if t < CLIMB:
            c, s = (drop, 0) if t < 2.2 else (wide, 2.2) if t < 5.28 else (wall, 5.28)
            img = Image.fromarray(grade(c[min(len(c) - 1, int((t - s) * FPS))]).astype(np.uint8))
        elif t < FALL:
            img = climb(rise[min(len(rise) - 1, int((t - CLIMB) * FPS))], t)
        elif t < CRASH:
            img = fall(t)
        else:
            img = Image.new("RGB", (W, H), (6, 6, 13))
        return words(img, t, font, small)

    n = int(LEN * FPS)
    with ThreadPoolExecutor(4) as pool:
        frames = (f for a in range(0, n, 24) for f in pool.map(frame, range(a, min(n, a + 24))))
        for i, img in enumerate(frames):
            enc.stdin.write(img.tobytes())
            if i % 14:
                continue
            keep.append(img.resize((180, 320)))
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("ffmpeg failed")
    if "--sheet" in sys.argv:
        s = Image.new("RGB", (180 * 10, 320 * math.ceil(len(keep) / 10)))
        for i, k in enumerate(keep):
            s.paste(k, (180 * (i % 10), 320 * (i // 10)))
        s.save(sys.argv[sys.argv.index("--sheet") + 1])


if __name__ == "__main__":
    main()
