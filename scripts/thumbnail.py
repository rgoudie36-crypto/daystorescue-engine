"""Episode thumbnails, built from the same art as the video.

    python scripts/thumbnail.py            # writes episodes/ep01-thumbnail.jpg and a small-size preview

YouTube: 1280x720, JPG/PNG under 2 MB. Most people see it at ~168-360 px wide, so everything
important must read at that size: one face, two or three words, the day badge.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from daystorescue import scenery  # noqa: E402
from daystorescue.look import DARK, INK, LINE, RED, Boil, H, K, W, draw, font  # noqa: E402
from daystorescue.rig import STAND_ANGLES, figure_clip  # noqa: E402


def ep01() -> Image.Image:
    Boil.set_time(0.0)
    size = (W * K, H * K)
    bg = scenery.plate_image("mine/drill_note", size).convert("RGB")
    # zoom in 12% and slide the drill right, so the note sits clear between the words and the face
    z = 1.12
    cw, ch = size[0] / z, size[1] / z
    bg = bg.resize(size, Image.LANCZOS, box=(size[0] * 0.02, size[1] * 0.04, size[0] * 0.02 + cw, size[1] * 0.04 + ch))
    bg = ImageEnhance.Contrast(ImageEnhance.Brightness(bg).enhance(1.08)).enhance(1.12)
    img = bg.convert("RGBA")
    # darken the right side so the face pops, and the top-left so the text pops
    shade = Image.new("RGBA", size, (0, 0, 0, 0))
    sd = draw(shade)
    sd.rectangle([780, 0, W, H], fill=(10, 8, 6, 90))
    sd.ellipse([-260, -220, 620, 420], fill=(10, 8, 6, 120))
    img.alpha_composite(shade.filter(ImageFilter.GaussianBlur(60 * K)))

    # one big face: relieved joy, lit warm
    cast = Image.new("RGBA", size, (0, 0, 0, 0))
    figure_clip(draw(cast), 1075, 1500, 1180, "walk", 0, face=-1, expr="happy", lamp=True, angles=STAND_ANGLES)
    img.alpha_composite(cast)

    d = draw(img)
    # DAY 17 badge (same design as the video's counter, scaled up)
    f = font("display", 120, 700)
    tw = d.textlength("DAY 17", font=f)
    d.rounded_rectangle([40, 40, 40 + tw + 90, 200], 22, fill=INK, outline=LINE, width=8)
    d.rectangle([46, 46, 74, 194], fill=RED)
    d.text((100, 44), "DAY 17", font=f, fill=DARK)
    # ALIVE in big outlined letters
    f2 = font("display", 176, 700)
    d.text((40, 206), "ALIVE", font=f2, fill=(250, 196, 46), stroke_width=12, stroke_fill=LINE)
    return img.convert("RGB").resize((1280, 720), Image.LANCZOS)


def main() -> None:
    thumb = ep01()
    out = ROOT / "episodes" / "ep01-thumbnail.jpg"
    thumb.save(out, quality=92)
    # how it looks in a phone feed (~246 px) and in search (~360 px)
    prev = Image.new("RGB", (1280 + 380 + 40, 740), (255, 255, 255))
    prev.paste(thumb, (10, 10))
    prev.paste(thumb.resize((360, 202), Image.LANCZOS), (1310, 10))
    prev.paste(thumb.resize((246, 138), Image.LANCZOS), (1310, 230))
    prev.paste(thumb.resize((168, 94), Image.LANCZOS), (1310, 390))
    prev.save(ROOT / "out" / "ep01-thumbnail-preview.png")
    print(out, round(out.stat().st_size / 1e6, 2), "MB")


if __name__ == "__main__":
    main()
