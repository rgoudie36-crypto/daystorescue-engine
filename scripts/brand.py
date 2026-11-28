"""Channel art for Day Count Files: profile logo, banner, and a thumbnail-style day badge.

    python scripts/brand.py            # writes brand/logo.png, brand/banner.png

YouTube specs: profile picture 800x800 (shown as a circle, as small as 98 px); banner 2560x1440,
with everything important inside the centre 1546x423 (the only part every device shows).
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from daystorescue.look import DARK, HELMET, INK, LINE, NIGHT, RED, ROCK, font, wline  # noqa: E402
from daystorescue.rig import figure_clip  # noqa: E402

OUT = ROOT / "brand"


def tally(d: ImageDraw.ImageDraw, x: float, y: float, h: float, w: int, groups: int = 1, color=LINE) -> float:
    """Hand-drawn tally marks: four strokes and a slash per group. Returns the right edge."""
    gap = h * 0.22
    for g in range(groups):
        x0 = x + g * (gap * 5.2)
        for i in range(4):
            wline(d, [(x0 + i * gap, y), (x0 + i * gap + h * 0.03, y + h)], w, fill=color, amt=1.5)
        wline(d, [(x0 - gap * 0.45, y + h * 0.78), (x0 + gap * 3.5, y + h * 0.18)], w, fill=RED, amt=1.5)
    return x + groups * gap * 5.2


def logo(size: int = 800) -> Image.Image:
    s = size / 800
    img = Image.new("RGB", (size, size), NIGHT)
    d = ImageDraw.Draw(img)
    # cream counter badge, the same one that sits on every video
    d.rounded_rectangle([110 * s, 190 * s, 690 * s, 610 * s], int(40 * s), fill=INK, outline=LINE, width=int(10 * s))
    d.rectangle([118 * s, 198 * s, 168 * s, 602 * s], fill=RED)
    f = font("display", int(140 * s), 700)
    cx = (168 * s + 690 * s) / 2  # centre of the cream area, right of the red bar
    d.text((cx - d.textlength("DAY", font=f) / 2, 215 * s), "DAY", font=f, fill=DARK)
    th = 170 * s
    tw = th * 0.22 * 3 + th * 0.03
    tally(d, cx - tw / 2, 400 * s, th, int(22 * s))
    return img


def banner() -> Image.Image:
    W, H = 2560, 1440
    img = Image.new("RGBA", (W, H), NIGHT + (255,))
    d = ImageDraw.Draw(img)
    # warm rock band through the middle, a horizon that reads at phone size too
    d.rectangle([0, 470, W, 970], fill=ROCK)
    wline(d, [(0, 470), (W, 470)], 8)
    wline(d, [(0, 970), (W, 970)], 8)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([700, 380, 1860, 1060], fill=(255, 225, 150, 70))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120)))
    d = ImageDraw.Draw(img)

    # title block, centred inside the safe area (x 507-2053, y 508-931)
    title = "DAY COUNT FILES"
    ft = font("display", 150, 700)
    tw = d.textlength(title, font=ft)
    d.text(((W - tw) / 2, 515), title, font=ft, fill=INK, stroke_width=8, stroke_fill=LINE)
    tag = "Real survival stories, told one day at a time."
    fg = font("body", 54, 700)
    d.text(((W - d.textlength(tag, font=fg)) / 2, 688), tag, font=fg, fill=HELMET, stroke_width=5, stroke_fill=LINE)

    # day badges and a few of the cast walking across the bottom of the safe area
    for x, label in ((620, "DAY 1"), (1940, "DAY 69")):
        fb = font("display", 46, 700)
        bw = d.textlength(label, font=fb) + 40
        d.rounded_rectangle([x - bw / 2, 836, x + bw / 2, 908], 10, fill=INK, outline=LINE, width=4)
        d.rectangle([x - bw / 2 + 3, 839, x - bw / 2 + 13, 905], fill=RED)
        d.text((x - bw / 2 + 24, 842), label, font=fb, fill=DARK)
    cast = [  # (x, clip time, suit, helmet, scarf)
        (980, 0.1, (214, 112, 56), True, (196, 52, 44)),    # miner
        (1160, 0.55, (60, 92, 140), False, (230, 230, 230)),  # sailor
        (1400, 0.3, (96, 120, 70), False, (196, 52, 44)),   # explorer
        (1580, 0.8, (214, 112, 56), True, (196, 52, 44)),   # miner
    ]
    for x, t, suit, helmet, scarf in cast:
        figure_clip(d, x, 925, 150, "walk", t, face=1, expr="worried", suit=suit, helmet=helmet, scarf=scarf, lamp=False)
    return img.convert("RGB")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    logo().save(OUT / "logo.png")
    banner().save(OUT / "banner.png")
    # previews: the logo as YouTube crops it, and at its smallest size
    lg = logo()
    mask = Image.new("L", lg.size, 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 800, 800], fill=255)
    prev = Image.new("RGB", (1000, 820), (255, 255, 255))
    prev.paste(lg, (10, 10), mask)
    small = lg.resize((98, 98), Image.LANCZOS)
    m2 = mask.resize((98, 98), Image.LANCZOS)
    prev.paste(small, (860, 360), m2)
    prev.save(OUT / "logo_preview.png")
    print("wrote", *sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
