"""Importing painted plates: trim letterbox bars, fit to 1280x720, spot near-duplicates.

Generated images arrive at odd sizes (1344x768 from Gemini at 16:9) and often with black (sometimes white)
bars baked in.
`import_plate` trims the bars, crops to 16:9 around the centre and saves a 1280x720 JPEG under
plates/<episode>/, which is what `scenery.plate_image` reads.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from .look import H, W, font

BAR_LEVEL = 24      # a row/column whose 98th-percentile brightness is below this is part of a bar
BAR_MAX = 0.2       # never trim more than this fraction of the height (or width) from one side


def find_bars(im: Image.Image, level: int = BAR_LEVEL) -> tuple[int, int, int, int]:
    """(left, top, right, bottom) thickness in pixels of flat near-black or near-white bars along each edge."""
    g = np.asarray(im.convert("L"), dtype=np.float32)
    # a bar line is uniformly near-black (98th percentile dark) or uniformly near-white (2nd percentile light)
    rows = (np.percentile(g, 98, axis=1) < level) | (np.percentile(g, 2, axis=1) > 255 - level)
    cols = (np.percentile(g, 98, axis=0) < level) | (np.percentile(g, 2, axis=0) > 255 - level)

    def run(vals: np.ndarray, limit: int) -> int:
        n = 0
        while n < min(len(vals), limit) and vals[n]:
            n += 1
        return n if n >= 3 else 0  # a dark line or two is part of the painting, not a bar

    h, w = g.shape
    return (run(cols, int(w * BAR_MAX)), run(rows, int(h * BAR_MAX)),
            run(cols[::-1], int(w * BAR_MAX)), run(rows[::-1], int(h * BAR_MAX)))


def trim_bars(im: Image.Image, level: int = BAR_LEVEL) -> Image.Image:
    l, t, r, b = find_bars(im, level)
    if not any((l, t, r, b)):
        return im
    # cut a couple of pixels more, so the soft edge of the bar does not survive the resize
    pad = 2
    return im.crop((l + (pad if l else 0), t + (pad if t else 0),
                    im.width - r - (pad if r else 0), im.height - b - (pad if b else 0)))


def fit(im: Image.Image, size: tuple[int, int] = (W, H)) -> Image.Image:
    """Centre-crop to the target aspect, then resize."""
    tw, th = size
    want = tw / th
    w, h = im.size
    if w / h > want:
        nw = round(h * want)
        im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    elif w / h < want:
        nh = round(w / want)
        im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    return im.convert("RGB").resize(size, Image.LANCZOS)


def import_plate(src: Path, dest: Path, quality: int = 90) -> dict:
    """Trim, fit and save one plate as JPEG. Returns what was done, for the QA report."""
    im = Image.open(src)
    bars = find_bars(im)
    out = fit(trim_bars(im))
    dest.parent.mkdir(parents=True, exist_ok=True)
    out.save(dest, "JPEG", quality=quality, optimize=True)
    return {"src": str(src), "dest": str(dest), "src_size": im.size, "bars": bars}


def dhash(im: Image.Image, size: int = 8) -> int:
    """Difference hash: 64 bits that barely change under resizing, grading or small edits."""
    g = np.asarray(im.convert("L").resize((size + 1, size), Image.LANCZOS), dtype=np.int16)
    bits = (g[:, 1:] > g[:, :-1]).flatten()
    return int("".join("1" if b else "0" for b in bits), 2)


def hamming(a: int, b: int) -> int:
    return bin(a ^ b).count("1")


def near_duplicates(paths: list[Path], threshold: int = 10) -> list[tuple[str, str, int]]:
    """Pairs of images whose hashes differ in at most `threshold` of 64 bits."""
    hashes = [(str(p), dhash(Image.open(p))) for p in paths]
    out = []
    for i, (pa, ha) in enumerate(hashes):
        for pb, hb in hashes[i + 1:]:
            d = hamming(ha, hb)
            if d <= threshold:
                out.append((pa, pb, d))
    return out


def contact_sheet(items: list[tuple[Path, str]], dest: Path, cols: int = 3, thumb_w: int = 480,
                  title: str = "") -> Path:
    """A grid of thumbnails with a caption under each, for a human (or model) to check faces and hands."""
    tw, th = thumb_w, round(thumb_w * 9 / 16)
    cap, head = 30, 44 if title else 0
    rows = max(1, -(-len(items) // cols))
    sheet = Image.new("RGB", (cols * (tw + 8) + 8, head + rows * (th + cap + 8) + 8), (18, 16, 15))
    d = ImageDraw.Draw(sheet)
    if title:
        d.text((10, 10), title, font=font("body", 24, 700), fill=(242, 234, 216))
    f = font("body", 16, 600)
    for i, (p, caption) in enumerate(items):
        r, c = divmod(i, cols)
        x, y = 8 + c * (tw + 8), head + 8 + r * (th + cap + 8)
        sheet.paste(Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 2, y + th + 5), caption[:60], font=f, fill=(220, 214, 200))
    dest.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dest, "JPEG", quality=88)
    return dest
