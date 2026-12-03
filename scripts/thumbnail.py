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
from daystorescue.rig import STAND_ANGLES, figure_clip, role_style  # noqa: E402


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


def ep02() -> Image.Image:
    """9 SHIPS MISSED HIM: a lit ship far away, the raft small in the dark, one gaunt bearded face."""
    Boil.set_time(0.0)
    size = (W * K, H * K)
    bg = scenery.plate_image("sea/ship_night", size).convert("RGB")
    z = 1.08
    cw, ch = size[0] / z, size[1] / z
    bg = bg.resize(size, Image.LANCZOS, box=(0, size[1] * 0.02, cw, size[1] * 0.02 + ch))
    bg = ImageEnhance.Contrast(ImageEnhance.Brightness(bg).enhance(1.15)).enhance(1.1)
    img = bg.convert("RGBA")
    scenery.flare(img, draw(img), 3.0, x0=570, y0=470, x1=560, y1=200, start=0.5, dur=1.6)
    shade = Image.new("RGBA", size, (0, 0, 0, 0))
    sd = draw(shade)
    sd.rectangle([800, 0, W, H], fill=(4, 6, 14, 80))
    sd.ellipse([-260, -220, 640, 420], fill=(4, 6, 14, 110))
    img.alpha_composite(shade.filter(ImageFilter.GaussianBlur(60 * K)))
    cast = Image.new("RGBA", size, (0, 0, 0, 0))
    figure_clip(draw(cast), 1080, 1400, 1120, "walk", 0, face=-1, expr="worried", lamp=False, angles=STAND_ANGLES,
                beard=1.0, thin=0.8, **role_style("sailor"))
    r, g, b, a = cast.split()
    cast = Image.merge("RGBA", (r.point(lambda v: int(v * 0.82)), g.point(lambda v: int(v * 0.86)), b.point(lambda v: int(v * 0.98)), a))
    img.alpha_composite(cast)
    d = draw(img)
    f = font("display", 120, 700)
    tw = d.textlength("9 SHIPS", font=f)
    d.rounded_rectangle([40, 40, 40 + tw + 90, 200], 22, fill=INK, outline=LINE, width=8)
    d.rectangle([46, 46, 74, 194], fill=RED)
    d.text((100, 44), "9 SHIPS", font=f, fill=DARK)
    f2 = font("display", 120, 700)
    d.text((44, 214), "MISSED", font=f2, fill=(250, 196, 46), stroke_width=11, stroke_fill=LINE)
    d.text((44, 340), "HIM", font=f2, fill=(250, 196, 46), stroke_width=11, stroke_fill=LINE)
    return img.convert("RGB").resize((1280, 720), Image.LANCZOS)


def ep03() -> Image.Image:
    """SHE WAS 13: the wreck in the jungle, and Lesly's determined face."""
    Boil.set_time(0.0)
    size = (W * K, H * K)
    bg = scenery.plate_image("jungle/wreck", size).convert("RGB")
    bg = ImageEnhance.Contrast(ImageEnhance.Brightness(bg).enhance(1.05)).enhance(1.12)
    img = bg.convert("RGBA")
    shade = Image.new("RGBA", size, (0, 0, 0, 0))
    sd = draw(shade)
    sd.rectangle([0, 0, 640, H], fill=(6, 12, 6, 120))
    img.alpha_composite(shade.filter(ImageFilter.GaussianBlur(80 * K)))
    cast = Image.new("RGBA", size, (0, 0, 0, 0))
    figure_clip(draw(cast), 990, 1420, 1120, "walk", 0, face=-1, expr="determined", lamp=False, angles=STAND_ANGLES,
                thin=0.6, **role_style("girl"))
    img.alpha_composite(cast)
    d = draw(img)
    f = font("display", 110, 700)
    d.text((48, 70), "SHE WAS", font=f, fill=(250, 196, 46), stroke_width=11, stroke_fill=LINE)
    f2 = font("display", 330, 700)
    d.text((40, 180), "13", font=f2, fill=INK, stroke_width=16, stroke_fill=LINE)
    return img.convert("RGB").resize((1280, 720), Image.LANCZOS)


def ep04() -> Image.Image:
    """NO WAY OUT: the flooded passage, one boy in the Wild Boars' red kit, lit by a diver's torch."""
    Boil.set_time(0.0)
    size = (W * K, H * K)
    bg = scenery.plate_image("cave/flooding", size).convert("RGB")
    bg = ImageEnhance.Contrast(ImageEnhance.Brightness(bg).enhance(1.05)).enhance(1.15)
    img = bg.convert("RGBA")
    shade = Image.new("RGBA", size, (0, 0, 0, 0))
    sd = draw(shade)
    sd.rectangle([0, 0, 660, H], fill=(4, 8, 16, 130))
    img.alpha_composite(shade.filter(ImageFilter.GaussianBlur(70 * K)))
    cast = Image.new("RGBA", size, (0, 0, 0, 0))
    figure_clip(draw(cast), 1010, 1400, 1120, "walk", 0, face=-1, expr="worried", lamp=False, angles=STAND_ANGLES,
                thin=0.5, **role_style("boar"))
    img.alpha_composite(cast)
    # floodwater rising over the bottom of the frame, in front of the boy
    scenery.water_rise(img, draw(img), 0.7, level=660, alpha=200)
    d = draw(img)
    f = font("display", 110, 700)
    tw = d.textlength("18 DAYS", font=f)
    d.rounded_rectangle([40, 40, 40 + tw + 90, 190], 22, fill=INK, outline=LINE, width=8)
    d.rectangle([46, 46, 74, 184], fill=RED)
    d.text((100, 46), "18 DAYS", font=f, fill=DARK)
    f2 = font("display", 150, 700)
    d.text((40, 210), "NO WAY", font=f2, fill=(250, 196, 46), stroke_width=12, stroke_fill=LINE)
    d.text((40, 370), "OUT", font=f2, fill=(250, 196, 46), stroke_width=12, stroke_fill=LINE)
    return img.convert("RGB").resize((1280, 720), Image.LANCZOS)


def ep05() -> Image.Image:
    """DAY 11 / SEARCH CALLED OFF: the wreck in the Valley of Tears, one gaunt, bearded survivor."""
    Boil.set_time(0.0)
    size = (W * K, H * K)
    bg = scenery.plate_image("andes/wreck", size).convert("RGB")
    # zoom toward the wreck so the fuselage, the one thing that says "plane crash", survives at feed size
    z = 1.45
    cw, ch = size[0] / z, size[1] / z
    x0, y0 = size[0] * 0.36 - cw / 2, size[1] * 0.6 - ch / 2
    bg = bg.resize(size, Image.LANCZOS, box=(max(0, x0), max(0, y0), max(0, x0) + cw, max(0, y0) + ch))
    bg = ImageEnhance.Contrast(ImageEnhance.Brightness(bg).enhance(0.95)).enhance(1.15)
    img = bg.convert("RGBA")
    shade = Image.new("RGBA", size, (0, 0, 0, 0))
    sd = draw(shade)
    sd.rectangle([0, 0, 560, H], fill=(10, 18, 34, 150))
    img.alpha_composite(shade.filter(ImageFilter.GaussianBlur(70 * K)))
    scenery.snowfall(img, draw(img), 1.0, n=120, wind=0, alpha=200)
    cast = Image.new("RGBA", size, (0, 0, 0, 0))
    figure_clip(draw(cast), 1050, 1270, 960, "walk", 0, face=-1, expr="worried", lamp=False, angles=STAND_ANGLES,
                thin=0.35, beard=0.25, **role_style("passengers", 1))  # day 11: stubble, not a beard
    img.alpha_composite(cast)
    d = draw(img)
    f = font("display", 110, 700)
    tw = d.textlength("DAY 11", font=f)
    d.rounded_rectangle([40, 40, 40 + tw + 90, 190], 22, fill=INK, outline=LINE, width=8)
    d.rectangle([46, 46, 74, 184], fill=RED)
    d.text((100, 46), "DAY 11", font=f, fill=DARK)
    f2 = font("display", 120, 700)
    for k, word in enumerate(("SEARCH", "CALLED", "OFF")):
        d.text((40, 205 + k * 125), word, font=f2, fill=(250, 196, 46), stroke_width=11, stroke_fill=LINE)
    return img.convert("RGB").resize((1280, 720), Image.LANCZOS)


def ep06() -> Image.Image:
    """NOBODY KNEW: looking up the slot canyon at the wedged boulder. No figure: he is a living person."""
    Boil.set_time(0.0)
    size = (W * K, H * K)
    bg = scenery.plate_image("ep06/35_boulder", size).convert("RGB")
    # zoom from the left edge so the boulder sits right of centre and the left wall takes the words
    z = 1.3
    cw, ch = size[0] / z, size[1] / z
    bg = bg.resize(size, Image.LANCZOS, box=(0, 0, cw, ch))
    bg = ImageEnhance.Contrast(ImageEnhance.Brightness(bg).enhance(1.0)).enhance(1.15)
    img = bg.convert("RGBA")
    shade = Image.new("RGBA", size, (0, 0, 0, 0))
    sd = draw(shade)
    sd.rectangle([0, 0, 560, H], fill=(20, 8, 4, 170))
    img.alpha_composite(shade.filter(ImageFilter.GaussianBlur(70 * K)))
    d = draw(img)
    f2 = font("display", 150, 700)
    for k, word in enumerate(("NOBODY", "KNEW")):
        d.text((40, 190 + k * 175), word, font=f2, fill=(250, 196, 46), stroke_width=13, stroke_fill=LINE)
    return img.convert("RGB").resize((1280, 720), Image.LANCZOS)


def ep07() -> Image.Image:
    """NO MAST. NO RADIO.: the dismasted Hazana tiny on a deep-blue Pacific. No figure: she is a living person."""
    Boil.set_time(0.0)
    size = (W * K, H * K)
    bg = scenery.plate_image("ep07/120_vast", size).convert("RGB")
    # zoom toward the boat and slide it right of centre, keeping a strip of horizon; the open sea on the left takes the words
    z = 1.5
    cw, ch = size[0] / z, size[1] / z
    x0, y0 = size[0] * 0.035, size[1] * 0.12
    bg = bg.resize(size, Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
    bg = ImageEnhance.Contrast(ImageEnhance.Brightness(bg).enhance(1.05)).enhance(1.15)
    img = bg.convert("RGBA")
    shade = Image.new("RGBA", size, (0, 0, 0, 0))
    sd = draw(shade)
    sd.rectangle([0, 0, 560, H], fill=(4, 10, 28, 150))
    img.alpha_composite(shade.filter(ImageFilter.GaussianBlur(70 * K)))
    d = draw(img)
    f2 = font("display", 150, 700)
    for k, word in enumerate(("NO MAST.", "NO RADIO.")):
        d.text((40, 190 + k * 175), word, font=f2, fill=(250, 196, 46), stroke_width=13, stroke_fill=LINE)
    return img.convert("RGB").resize((1280, 720), Image.LANCZOS)


def ep08() -> Image.Image:
    """THEY CAME FOR BODIES: the divers' hoses going down toward one lamp in dark water. No figure: Okene is living."""
    Boil.set_time(0.0)
    size = (W * K, H * K)
    bg = scenery.plate_image("ep08/007_divers_descend", size).convert("RGB")
    # zoom a little toward the lamp and the hoses, keeping the light from the surface at the top
    z = 1.12
    cw, ch = size[0] / z, size[1] / z
    x0, y0 = (size[0] - cw) / 2, size[1] - ch
    bg = bg.resize(size, Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
    bg = ImageEnhance.Contrast(ImageEnhance.Brightness(bg).enhance(1.0)).enhance(1.2)
    img = bg.convert("RGBA")
    shade = Image.new("RGBA", size, (0, 0, 0, 0))
    sd = draw(shade)
    sd.rectangle([0, 0, W, 250], fill=(2, 10, 8, 150))
    img.alpha_composite(shade.filter(ImageFilter.GaussianBlur(60 * K)))
    d = draw(img)
    f2 = font("display", 118, 700)
    for k, word in enumerate(("THEY CAME", "FOR BODIES")):
        tw = d.textlength(word, font=f2)
        d.text(((W - tw) / 2, 22 + k * 128), word, font=f2, fill=(250, 196, 46), stroke_width=11, stroke_fill=LINE)
    return img.convert("RGB").resize((1280, 720), Image.LANCZOS)


def save(thumb: Image.Image, name: str) -> None:
    out = ROOT / "episodes" / f"{name}-thumbnail.jpg"
    thumb.save(out, quality=92)
    # how it looks in a phone feed (~246 px) and in search (~360 px)
    prev = Image.new("RGB", (1280 + 380 + 40, 740), (255, 255, 255))
    prev.paste(thumb, (10, 10))
    prev.paste(thumb.resize((360, 202), Image.LANCZOS), (1310, 10))
    prev.paste(thumb.resize((246, 138), Image.LANCZOS), (1310, 230))
    prev.paste(thumb.resize((168, 94), Image.LANCZOS), (1310, 390))
    (ROOT / "out").mkdir(exist_ok=True)
    prev.save(ROOT / "out" / f"{name}-thumbnail-preview.png")
    print(out, round(out.stat().st_size / 1e6, 2), "MB")


def main() -> None:
    which = sys.argv[1:] or ["ep01", "ep02", "ep03", "ep04", "ep05", "ep06", "ep07", "ep08"]
    for name in which:
        save({"ep01": ep01, "ep02": ep02, "ep03": ep03, "ep04": ep04, "ep05": ep05, "ep06": ep06, "ep07": ep07, "ep08": ep08}[name](), name)


if __name__ == "__main__":
    main()
