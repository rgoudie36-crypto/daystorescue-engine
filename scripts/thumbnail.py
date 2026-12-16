"""Episode thumbnails, built from the same art as the video.

    python scripts/thumbnail.py            # writes episodes/ep01-thumbnail.jpg and a small-size preview
    python scripts/thumbnail.py variants   # A/B/C candidates in episodes/thumbs/ plus a contact sheet

YouTube: 1280x720, JPG/PNG under 2 MB. Most people see it at ~168-360 px wide, so everything
important must read at that size: one face, two or three words, the day badge.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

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


def ep09() -> Image.Image:
    """63 DAYS HUNTED: the sled and the reindeer on the open plateau, small in the white. No face: a real person."""
    Boil.set_time(0.0)
    size = (W * K, H * K)
    bg = scenery.plate_image("ep09/160_pulk_reindeer", size).convert("RGB")
    # zoom toward the sled, keeping the plateau and its tracks below and the grey sky above for the words
    z = 1.3
    cw, ch = size[0] / z, size[1] / z
    x0, y0 = size[0] * 0.5 - cw * 0.52, size[1] - ch
    bg = bg.resize(size, Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
    bg = ImageEnhance.Contrast(ImageEnhance.Brightness(bg).enhance(0.95)).enhance(1.25)
    img = bg.convert("RGBA")
    shade = Image.new("RGBA", size, (0, 0, 0, 0))
    sd = draw(shade)
    sd.rectangle([0, 0, W, 230], fill=(10, 12, 16, 170))
    img.alpha_composite(shade.filter(ImageFilter.GaussianBlur(60 * K)))
    d = draw(img)
    f2 = font("display", 132, 700)
    num, rest = "63 ", "DAYS HUNTED"
    tw = d.textlength(num + rest, font=f2)
    x = (W - tw) / 2
    d.text((x, 34), num, font=f2, fill=YELLOW, stroke_width=11, stroke_fill=LINE)
    d.text((x + d.textlength(num, font=f2), 34), rest, font=f2, fill=(246, 244, 238), stroke_width=11, stroke_fill=LINE)
    return img.convert("RGB").resize((1280, 720), Image.LANCZOS)


def ep10() -> Image.Image:
    """49 DAYS ADRIFT: the empty barge low on grey swell, the carrier's bow over it. No figure: the four were real people."""
    Boil.set_time(0.0)
    size = (W * K, H * K)
    bg = scenery.plate_image("ep10/thumb_barge_carrier", size).convert("RGB")
    # a little zoom, kept low so the barge and the bow stay big and the grey sky above takes the words
    z = 1.08
    cw, ch = size[0] / z, size[1] / z
    x0, y0 = (size[0] - cw) / 2, size[1] - ch
    bg = bg.resize(size, Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
    bg = ImageEnhance.Contrast(ImageEnhance.Brightness(bg).enhance(1.0)).enhance(1.25)
    img = bg.convert("RGBA")
    shade = Image.new("RGBA", size, (0, 0, 0, 0))
    sd = draw(shade)
    sd.rectangle([0, 0, W, 230], fill=(8, 12, 18, 170))
    img.alpha_composite(shade.filter(ImageFilter.GaussianBlur(60 * K)))
    d = draw(img)
    f2 = font("display", 132, 700)
    num, rest = "49 ", "DAYS ADRIFT"
    tw = d.textlength(num + rest, font=f2)
    x = (W - tw) / 2
    d.text((x, 34), num, font=f2, fill=YELLOW, stroke_width=11, stroke_fill=LINE)
    d.text((x + d.textlength(num, font=f2), 34), rest, font=f2, fill=(246, 244, 238), stroke_width=11, stroke_fill=LINE)
    return img.convert("RGB").resize((1280, 720), Image.LANCZOS)


def ep11() -> Image.Image:
    """8 DAYS STRANDED: the truck alone in the drift under a storm sky. No figure: the family are living people."""
    Boil.set_time(0.0)
    size = (W * K, H * K)
    bg = scenery.plate_image("ep11/thumb_truck_snow", size).convert("RGB")
    # zoom toward the truck (lower right) so it reads at phone size; the empty storm sky above takes the words
    z = 1.3
    cw, ch = size[0] / z, size[1] / z
    x0, y0 = size[0] - cw, size[1] - ch
    bg = bg.resize(size, Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
    bg = ImageEnhance.Contrast(ImageEnhance.Brightness(bg).enhance(1.0)).enhance(1.25)
    img = bg.convert("RGBA")
    shade = Image.new("RGBA", size, (0, 0, 0, 0))
    sd = draw(shade)
    sd.rectangle([0, 0, W, 230], fill=(8, 12, 18, 170))
    img.alpha_composite(shade.filter(ImageFilter.GaussianBlur(60 * K)))
    d = draw(img)
    f2 = font("display", 132, 700)
    num, rest = "8 ", "DAYS STRANDED"
    tw = d.textlength(num + rest, font=f2)
    x = (W - tw) / 2
    d.text((x, 34), num, font=f2, fill=YELLOW, stroke_width=11, stroke_fill=LINE)
    d.text((x + d.textlength(num, font=f2), 34), rest, font=f2, fill=(246, 244, 238), stroke_width=11, stroke_fill=LINE)
    return img.convert("RGB").resize((1280, 720), Image.LANCZOS)


def ep12() -> Image.Image:
    """24 DAYS ADRIFT: two rafts close and the smallest drifting off on its line. Wide: nobody has a face."""
    Boil.set_time(0.0)
    size = (W * K, H * K)
    bg = _zoomed("ep12/thumb_rafts", 0.5, 0.58, 1.35)
    bg = ImageEnhance.Contrast(ImageEnhance.Brightness(bg).enhance(1.0)).enhance(1.25)
    img = bg.convert("RGBA")
    shade = Image.new("RGBA", size, (0, 0, 0, 0))
    sd = draw(shade)
    sd.rectangle([0, 0, W, 230], fill=(8, 12, 18, 170))
    img.alpha_composite(shade.filter(ImageFilter.GaussianBlur(60 * K)))
    d = draw(img)
    f2 = font("display", 132, 700)
    num, rest = "24 ", "DAYS ADRIFT"
    tw = d.textlength(num + rest, font=f2)
    x = (W - tw) / 2
    d.text((x, 34), num, font=f2, fill=YELLOW, stroke_width=11, stroke_fill=LINE)
    d.text((x + d.textlength(num, font=f2), 34), rest, font=f2, fill=(246, 244, 238), stroke_width=11, stroke_fill=LINE)
    return img.convert("RGB").resize((1280, 720), Image.LANCZOS)


def ep13() -> Image.Image:
    """46 DAYS LOST: the glider lifting off the valley floor toward the tow plane. Wide: nobody has a face."""
    Boil.set_time(0.0)
    size = (W * K, H * K)
    bg = _zoomed("ep13/thumb_glider", 0.48, 0.66, 1.3)
    bg = ImageEnhance.Contrast(ImageEnhance.Brightness(bg).enhance(1.0)).enhance(1.25)
    img = bg.convert("RGBA")
    shade = Image.new("RGBA", size, (0, 0, 0, 0))
    sd = draw(shade)
    sd.rectangle([0, 0, W, 230], fill=(8, 12, 18, 170))
    img.alpha_composite(shade.filter(ImageFilter.GaussianBlur(60 * K)))
    d = draw(img)
    f2 = font("display", 132, 700)
    num, rest = "46 ", "DAYS LOST"
    tw = d.textlength(num + rest, font=f2)
    x = (W - tw) / 2
    d.text((x, 34), num, font=f2, fill=YELLOW, stroke_width=11, stroke_fill=LINE)
    d.text((x + d.textlength(num, font=f2), 34), rest, font=f2, fill=(246, 244, 238), stroke_width=11, stroke_fill=LINE)
    return img.convert("RGB").resize((1280, 720), Image.LANCZOS)


# --- A/B/C candidates for YouTube Studio's Test & Compare -----------------------------------------
# A is the episode's original thumbnail (the functions above). B and C are built from the same painted
# plates, cropped hard onto one subject so it still reads at phone size. Living people are only ever a
# silhouette, from behind, or in shadow; nothing graphic.

YELLOW = (250, 196, 46)


def _zoomed(name: str, cx: float, cy: float, z: float) -> Image.Image:
    """The plate zoomed z times around (cx, cy), given as fractions of the frame; the crop stays inside it."""
    size = (W * K, H * K)
    bg = scenery.plate_image(name, size).convert("RGB")
    cw, ch = size[0] / z, size[1] / z
    x0 = min(max(0.0, cx * size[0] - cw / 2), size[0] - cw)
    y0 = min(max(0.0, cy * size[1] - ch / 2), size[1] - ch)
    return bg.resize(size, Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))


def _grade(bg: Image.Image, bright: float = 1.0, contrast: float = 1.2, sat: float = 1.2) -> Image.Image:
    bg = ImageEnhance.Brightness(bg).enhance(bright)
    bg = ImageEnhance.Contrast(bg).enhance(contrast)
    return ImageEnhance.Color(bg).enhance(sat).convert("RGBA")


def _vignette(img: Image.Image, cx: float, cy: float, strength: int = 170, tint=(0, 0, 0)) -> None:
    """Darken everything away from the subject at (cx, cy) in layout units, so the eye lands there."""
    mask = Image.new("L", img.size, strength)
    md = draw(mask, "L")
    r = 430
    md.ellipse([cx - r * 1.25, cy - r, cx + r * 1.25, cy + r], fill=0)
    mask = mask.filter(ImageFilter.GaussianBlur(110 * K))
    img.alpha_composite(Image.composite(Image.new("RGBA", img.size, tint + (255,)), Image.new("RGBA", img.size, (0, 0, 0, 0)), mask))


def _shade(img: Image.Image, box, alpha: int = 160, tint=(8, 6, 4), blur: int = 60) -> None:
    """A soft dark patch behind the words."""
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw(sh).rectangle(box, fill=tint + (alpha,))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur * K)))


def _words(d, lines, x: float, y: float, size: int, fill=YELLOW, gap: float = 1.08, right: bool = False) -> None:
    f = font("display", size, 700)
    for k, word in enumerate(lines):
        tx = x - d.textlength(word, font=f) if right else x
        d.text((tx, y + k * size * gap), word, font=f, fill=fill, stroke_width=max(8, size // 12), stroke_fill=LINE)


def _ring(d, box, width: int = 14) -> None:
    """A hand-drawn-looking red ring: dark outline under a red stroke."""
    x0, y0, x1, y1 = box
    d.ellipse([x0 - 3, y0 - 3, x1 + 3, y1 + 3], outline=LINE, width=width + 8)
    d.ellipse(box, outline=RED, width=width)


def _arrow(d, x0: float, y0: float, x1: float, y1: float, width: int = 22) -> None:
    """A thick red arrow from (x0, y0) with its head at (x1, y1)."""
    import math

    a = math.atan2(y1 - y0, x1 - x0)
    head = width * 2.8
    bx, by = x1 - head * math.cos(a), y1 - head * math.sin(a)
    px, py = -math.sin(a), math.cos(a)
    tri = [(x1, y1), (bx + px * head * 0.75, by + py * head * 0.75), (bx - px * head * 0.75, by - py * head * 0.75)]
    for col, extra in ((LINE, 10), (RED, 0)):
        d.line([(x0, y0), (bx, by)], fill=col, width=width + extra)
        if extra:
            ox, oy = math.cos(a) * 7, math.sin(a) * 7
            d.polygon([(tri[0][0] + ox, tri[0][1] + oy), (tri[1][0] - ox + px * 7, tri[1][1] - oy + py * 7),
                       (tri[2][0] - ox - px * 7, tri[2][1] - oy - py * 7)], fill=col)
        else:
            d.polygon(tri, fill=col)


def _out(img: Image.Image) -> Image.Image:
    return img.convert("RGB").resize((1280, 720), Image.LANCZOS)


def ep06b() -> Image.Image:
    """TOLD NO ONE: one silhouette, head bowed, beside the wedged boulder, lit from the gap behind him."""
    img = _grade(_zoomed("ep06/51_head_bowed", 0.36, 0.62, 1.6), 1.0, 1.25, 1.25)
    _vignette(img, 930, 560, 150, (20, 8, 4))
    _shade(img, [0, 0, 470, H], 170, (20, 8, 4))
    _words(draw(img), ("TOLD", "NO", "ONE"), 44, 60, 170, gap=1.0)
    return _out(img)


def ep06c() -> Image.Image:
    """800 LB: the boulder overhead at night, a dark figure under it, an arrow on the rock. Weight as reported [LAT]."""
    img = _grade(_zoomed("ep06/117_dark_figure", 0.6, 0.45, 1.3), 1.05, 1.25, 1.2)
    _vignette(img, 600, 280, 120)
    _shade(img, [0, 430, 640, H], 170)
    d = draw(img)
    _words(d, ("800 LB",), 40, 520, 150)
    _arrow(d, 430, 500, 540, 320, 26)
    return _out(img)


def ep07b() -> Image.Image:
    """NOBODY SAW HER: from behind, waving a red shirt on an oar at a ship that sails on. Ringed: the ship."""
    img = _grade(_zoomed("ep07/103_tshirt_oar", 0.40, 0.45, 1.35), 1.0, 1.2, 1.25)
    _vignette(img, 760, 380, 140, (4, 10, 28))
    _shade(img, [0, 0, 560, H], 150, (4, 10, 28))
    d = draw(img)
    _words(d, ("NOBODY", "SAW HER"), 36, 380, 130)
    _ring(d, [860, 400, 1050, 500])
    return _out(img)


def ep07c() -> Image.Image:
    """1,500 MILES OUT: from behind, she lashes a pole between the snapped mast stumps."""
    img = _grade(_zoomed("ep07/076_pole_hold", 0.38, 0.45, 1.4), 1.0, 1.25, 1.3)
    _vignette(img, 800, 420, 130, (4, 10, 28))
    _shade(img, [0, 0, 500, H], 120, (4, 10, 28))
    _words(draw(img), ("1,500", "MILES", "OUT"), 40, 70, 150, gap=1.0)
    return _out(img)


def ep08b() -> Image.Image:
    """4 FT OF AIR: one man from behind, up to his shoulders, the steel ceiling just above him."""
    img = _grade(_zoomed("ep08/005_back_waterline", 0.5, 0.62, 1.5), 1.15, 1.3, 1.2)
    _vignette(img, 640, 520, 140)
    d = draw(img)
    _words(d, ("4 FT", "OF AIR"), 40, 40, 150)
    return _out(img)


def ep08c() -> Image.Image:
    """AIR RUNNING OUT: a curled silhouette on a raft of mattresses in the flooded cabin."""
    img = _grade(_zoomed("ep08/065_curled_dark", 0.35, 0.5, 1.5), 1.15, 1.3, 1.15)
    _vignette(img, 960, 380, 150)
    _shade(img, [0, 0, 480, H], 150)
    _words(draw(img), ("AIR", "RUNNING", "OUT"), 40, 100, 128, gap=1.05)
    return _out(img)


VARIANTS = {
    "ep06": {"A": ep06, "B": ep06b, "C": ep06c},
    "ep07": {"A": ep07, "B": ep07b, "C": ep07c},
    "ep08": {"A": ep08, "B": ep08b, "C": ep08c},
}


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


def save_variants(eps: list[str]) -> None:
    """episodes/thumbs/<ep>-A|B|C.jpg, each with a phone-size check in out/, and one labelled contact sheet."""
    folder = ROOT / "episodes" / "thumbs"
    folder.mkdir(parents=True, exist_ok=True)
    (ROOT / "out").mkdir(exist_ok=True)
    for ep in eps:
        for v, fn in VARIANTS[ep].items():
            thumb = fn()
            out = folder / f"{ep}-{v}.jpg"
            thumb.save(out, quality=90)
            thumb.resize((320, 180), Image.LANCZOS).save(ROOT / "out" / f"{ep}-{v}-320.png")
            print(out, round(out.stat().st_size / 1e6, 2), "MB")
    contact_sheet(folder)


def contact_sheet(folder: Path) -> None:
    """All candidates in one image: a row per episode, A/B/C across, each at feed size (320x180)."""
    eps = sorted(VARIANTS)
    tw, th, pad, lab = 320, 180, 12, 30
    sheet = Image.new("RGB", (pad + 3 * (tw + pad), pad + len(eps) * (th + lab + pad)), (24, 22, 21))
    d = ImageDraw.Draw(sheet)
    f = font("body", 20, 600)
    for r, ep in enumerate(eps):
        for c, v in enumerate("ABC"):
            x, y = pad + c * (tw + pad), pad + r * (th + lab + pad)
            d.text((x, y + 2), f"{ep}-{v}", font=f, fill=INK)
            sheet.paste(Image.open(folder / f"{ep}-{v}.jpg").resize((tw, th), Image.LANCZOS), (x, y + lab))
    sheet.save(folder / "sheet.jpg", quality=88)
    print(folder / "sheet.jpg")


def main() -> None:
    if sys.argv[1:2] == ["variants"]:   # python scripts/thumbnail.py variants [ep06 ep07 ep08]
        save_variants(sys.argv[2:] or sorted(VARIANTS))
        return
    which = sys.argv[1:] or ["ep01", "ep02", "ep03", "ep04", "ep05", "ep06", "ep07", "ep08", "ep09", "ep10", "ep11", "ep12", "ep13"]
    for name in which:
        save({"ep01": ep01, "ep02": ep02, "ep03": ep03, "ep04": ep04, "ep05": ep05, "ep06": ep06, "ep07": ep07, "ep08": ep08, "ep09": ep09, "ep10": ep10, "ep11": ep11, "ep12": ep12, "ep13": ep13}[name](), name)


if __name__ == "__main__":
    main()
