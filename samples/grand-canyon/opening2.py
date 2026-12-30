"""Private test, second cut: the reason to watch comes first. They jumped, then the plane landed safely.

Sources for the turn: nps.gov/articles/wwiiplanecrashes.htm and the Sharlot Hall Museum "Greetings" article.
Picture to go with mix4. Usage: python opening2.py CLIPS_DIR SOUND.mp3 FONT OUT.mp4 SHEET.jpg
"""
import math
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import opening as o
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, LEN = o.W, o.H, o.FPS, 25.4
OUT, BACK = 2.44, 5.9
o.FALL = o.OPEN = 10.78
o.BLINK, o.CRASH = 14.7, 16.52
DAWN, REVEAL, LAST = 17.82, 19.92, 22.2
o.WORDS = [
    (0.1, 2.4, "BAIL OUT, NOW!"), (2.89, 4.95, "So three of us jumped."),
    (5.12, 7.6, "Then the engines\ncame back on."), (7.74, 9.05, "The plane landed.\nSafely."), (9.05, 10.75, "Without us."),
    (11.23, 13.2, "Me? I'm falling\ntoward a town."), (13.2, 14.7, "I can see the lights."), (15.2, 16.5, "Where'd they go?"),
    (18.07, 19.8, "Then the sun\ncomes up."), (20.27, 22.0, "I'm in the\nGrand Canyon."),
    (22.33, 24.4, "And nobody knows\nhow to get us out."),
]
SKY = o.stars(o.night(H + 500), 420)


def canopy(size, tilt):
    """A pale round parachute with its lines and the man as a small dark shape beneath."""
    c = Image.new("RGBA", (400, 560))
    d = ImageDraw.Draw(c)
    for x in range(40, 361, 40):
        d.line((x, 170, 200, 440), fill=(196, 204, 226, 150), width=3)
    d.pieslice((20, 20, 380, 330), 180, 360, fill=(226, 230, 240, 255))
    for i, x in enumerate(range(20, 380, 72)):
        d.ellipse((x, 152, x + 72, 196), fill=(226, 230, 240, 255))
        if i % 2:
            d.polygon([(x, 174), (x + 72, 174), (212, 22), (188, 22)], fill=(188, 196, 218, 255))
    d.ellipse((186, 432, 214, 462), fill=(20, 22, 36, 255))
    d.rounded_rectangle((180, 458, 220, 535), 16, fill=(20, 22, 36, 255))
    c = c.rotate(tilt, resample=Image.BICUBIC)
    return c.resize((int(400 * size), int(560 * size)), Image.LANCZOS)


def above(t):
    """One held sky: the plane burns, three men drop out of it, and it flies on without them."""
    drift = int(60 + 14 * t + 170 * o.ease((t - OUT) / 1.6))
    img = Image.fromarray(SKY[500 - drift:500 - drift + H].astype(np.uint8))
    leave = o.ease((t - OUT) / 1.7)
    gone = max(0, t - BACK) / (o.FALL - BACK)
    s = 1.05 + .05 * t if t < OUT else 1.17 - .62 * leave
    s *= 1 - .62 * o.ease(gone)
    x, y = W / 2 + 10 + 330 * gone ** 1.6, 470 - 130 * leave - 250 * gone ** 1.4
    shake = 7 * (1 - o.ease((t - BACK) / .8))                     # the shudder stops when the engines catch
    p = o.plane(t, s, 1 - .8 * o.ease((t - BACK) / 1.2))
    img.paste(p, (int(x - p.width / 2 + shake * math.sin(t * 41)), int(y - p.height / 2 + shake * math.sin(t * 33))), p)
    for n, (cx, start, size) in enumerate([(150, 2.75, .32), (570, 3.25, .36), (360, 3.8, .42)]):
        if t < start:
            continue
        q = t - start
        grow = o.ease(q / .55)
        c = canopy(size * (.12 + .88 * grow) * (1 + .03 * q), 5 * math.sin(q * 1.7 + n))
        yy = 380 + 120 * o.ease(q / .9) + 9 * q + (0, 46, 118)[n]
        img.paste(c, (int(cx - c.width / 2 + 10 * math.sin(q * 1.2 + n)), int(yy)), c)
    return img


def main():
    d, sound, face, out, sheet = sys.argv[1:6]
    font, small = ImageFont.truetype(face, 62), ImageFont.truetype(face, 27)
    wall = o.clip(f"{d}/10_44f52145.mp4", 14, 2.4, .35, 1.0)
    wide = o.clip(f"{d}/08_042a6d87.mp4", 2, 2.6, .42, 1.6)
    drop = o.clip(f"{d}/08_4cf27085.mp4", 8, 3.6, .5, 1.6)

    def frame(i):
        t = i / FPS
        if t < o.FALL:
            img = above(t)
        elif t < o.CRASH:
            img = o.fall(t)
        elif t < DAWN:
            img = Image.new("RGB", (W, H), (6, 6, 13))
        else:
            c, s = (wall, DAWN) if t < REVEAL else (wide, REVEAL) if t < LAST else (drop, LAST)
            light = .1 + .9 * o.ease((t - DAWN) / 1.9)
            img = Image.fromarray(o.grade(c[min(len(c) - 1, int((t - s) * FPS))], light).astype(np.uint8))
        img = o.words(img, t if t < o.CRASH else max(t, 0), font, small) if t < o.CRASH or t > DAWN else img
        if t >= LAST:                                             # our day counter runs under the last line
            day = 1 + int(9 * o.ease((t - 22.5) / 1.9))
            ImageDraw.Draw(img).text((W / 2, 300), f"DAY {day}", font=font.font_variant(size=120), fill=(255, 196, 92),
                                     anchor="mm", stroke_width=9, stroke_fill=(8, 9, 18))
        return img

    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-i", sound, "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac",
                            "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
    n, keep = int(LEN * FPS), []
    with ThreadPoolExecutor(4) as pool:
        for a in range(0, n, 24):
            for i, img in enumerate(pool.map(frame, range(a, min(n, a + 24))), a):
                enc.stdin.write(img.tobytes())
                if i % 20 == 10:
                    keep.append(img.resize((216, 384)))
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("ffmpeg failed")
    s = Image.new("RGB", (216 * 8, 384 * math.ceil(len(keep) / 8)))
    for i, k in enumerate(keep):
        s.paste(k, (216 * (i % 8), 384 * (i // 8)))
    s.save(sheet)


if __name__ == "__main__":
    main()
