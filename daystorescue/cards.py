"""Source cards: a real source shown on screen as clean typography on an index card (never a scan or a
screenshot of anyone's page).

A painted frame can carry `card:`; over a plate the plate is darkened and softened behind it, without
a plate it sits on a dark desk texture:

    card:
      source: Reuters             # publication, agency or court (required)
      date: 2 Jun 2013            # as published
      title: Survivor found in sunken tug after nearly three days    # headline or document title (required)
      quote: "..."                # optional, under 25 words, verbatim from the source
      kind: News report           # optional tag top right (News report, Inquiry report, Court record ...)
      ref: reuters.com            # optional small line at the foot (site or document reference)

The card fades and rises in, then drifts very slowly (its own move, on top of the frame's camera).
"""

from __future__ import annotations

import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .look import H, W, draw, ease, font

QUOTE_MAX_WORDS = 25
CARD_W = 760  # layout px
PAPER = (236, 228, 210)
PAPER_EDGE = (214, 202, 178)
INK_DARK = (36, 30, 26)
INK_SOFT = (104, 88, 72)
RULE_RED = (176, 64, 52)
S = 2  # the card is drawn at S x layout size and scaled down per frame


def check(source: str = "", title: str = "", quote: str | None = None, **_) -> list[str]:
    """Problems with a card's text (empty list when fine)."""
    out = []
    if not str(source).strip():
        out.append("card needs a source (publication, agency or court)")
    if not str(title).strip():
        out.append("card needs a title (headline or document title)")
    if quote and len(str(quote).split()) >= QUOTE_MAX_WORDS:
        out.append(f"card quote is {len(str(quote).split())} words; keep quotes under {QUOTE_MAX_WORDS}")
    return out


def wrap(text: str, fnt, width: float, d) -> list[str]:
    lines, cur = [], ""
    for word in str(text).split():
        trial = f"{cur} {word}".strip()
        if cur and d.textlength(trial, font=fnt) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def _paper(size: tuple[int, int], seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    acc = np.zeros((size[1], size[0]), np.float32)
    for sc, w in ((4, 0.5), (16, 0.3), (220, 0.2)):
        g = rng.random((max(2, sc * size[1] // size[0] + 2), sc + 2)).astype(np.float32)
        acc += np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize(size, Image.BICUBIC), np.float32) / 255 * w
    yy, xx = np.mgrid[0:size[1], 0:size[0]].astype(np.float32)
    ex = np.minimum(xx, size[0] - 1 - xx) / (size[0] * 0.08)
    ey = np.minimum(yy, size[1] - 1 - yy) / (size[1] * 0.12)
    edge = 1 - np.clip(np.minimum(ex, ey), 0, 1)  # a little darker toward the edges, like handled card
    rgb = np.asarray(PAPER, np.float32) * (0.95 + 0.07 * acc[..., None])
    rgb = rgb + (np.asarray(PAPER_EDGE, np.float32) - rgb) * (edge[..., None] ** 2 * 0.8)
    return np.clip(rgb, 0, 255)


def _sd(img):
    """A layout-unit drawer at the card's own scale (S), whatever the canvas width."""
    d = draw(img)
    d.k = S
    return d


@lru_cache(maxsize=16)
def card_image(source: str, title: str, date: str = "", quote: str = "", kind: str = "", ref: str = "",
               tilt: float = -0.8) -> Image.Image:
    """The card with its shadow, at S x layout size, rotated by `tilt` degrees. Cached per text."""
    probe = draw(Image.new("RGBA", (W * S, H * S)))
    pad = 46
    inner = CARD_W - 2 * pad
    f_src = font("display", 24, 700)
    f_date = font("display", 21, 500)
    f_kind = font("display", 15, 700)
    f_title = font("serif", 40 if len(title) < 70 else 34, 600)
    f_quote = font("serif", 27, 400)
    f_ref = font("body", 15, 500)
    t_lines = wrap(title, f_title, inner, probe)[:4]
    q_lines = wrap(f"“{quote.strip().strip(chr(34))}”", f_quote, inner - 26, probe)[:5] if quote else []
    t_lh = (40 if len(title) < 70 else 34) * 1.22
    q_lh = 27 * 1.42
    head_h = 64
    h = pad * 0.7 + head_h + 22 + len(t_lines) * t_lh + (24 + len(q_lines) * q_lh if q_lines else 0) + (40 if ref else 10) + pad * 0.6
    h = int(math.ceil(h))
    margin = 60  # room for the shadow and the rotation
    cw, ch = CARD_W + 2 * margin, h + 2 * margin
    img = Image.new("RGBA", (cw * S, ch * S), (0, 0, 0, 0))
    # shadow
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    _sd(sh).rounded_rectangle([margin + 8, margin + 16, margin + CARD_W + 8, margin + h + 16], 8, fill=(0, 0, 0, 150))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16 * S)))
    # paper
    paper = Image.fromarray(_paper((CARD_W * S, h * S), hash((source, title)) % 9973).astype(np.uint8)).convert("RGBA")
    mask = Image.new("L", paper.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, paper.width - 1, paper.height - 1], 6 * S, fill=255)
    img.paste(paper, (margin * S, margin * S), mask)
    d = _sd(img)
    x0, y0 = margin + pad, margin + pad * 0.7
    # header: SOURCE · date, kind tag on the right, red rule under it
    src = source.upper()
    d.text((x0, y0 + 6), src, font=f_src, fill=INK_DARK)
    if date:
        sx = x0 + d.textlength(src, font=f_src)
        d.text((sx + 12, y0 + 8), "·  " + date.upper(), font=f_date, fill=INK_SOFT)
    if kind:
        kt = kind.upper()
        kw = d.textlength(kt, font=f_kind)
        kx = margin + CARD_W - pad - kw
        d.rounded_rectangle([kx - 10, y0 + 6, kx + kw + 10, y0 + 32], 4, outline=RULE_RED + (220,), width=1.5)
        d.text((kx, y0 + 10), kt, font=f_kind, fill=RULE_RED)
    ry = y0 + head_h - 8
    d.line([(margin + 18, ry), (margin + CARD_W - 18, ry)], fill=RULE_RED + (210,), width=2)
    y = ry + 22
    for i in range(len(t_lines)):
        d.text((x0, y + i * t_lh), t_lines[i], font=f_title, fill=INK_DARK)
    y += len(t_lines) * t_lh
    if q_lines:
        y += 24
        d.line([(x0 + 2, y + 4), (x0 + 2, y + len(q_lines) * q_lh - 6)], fill=RULE_RED + (190,), width=3)
        for i, ln in enumerate(q_lines):
            d.text((x0 + 22, y + i * q_lh), ln, font=f_quote, fill=(70, 58, 48))
        y += len(q_lines) * q_lh
    if ref:
        d.text((x0, margin + h - pad * 0.6 - 22), ref, font=f_ref, fill=INK_SOFT)
    if tilt:
        img = img.rotate(tilt, resample=Image.BICUBIC, expand=False)
    return img


def card(img: Image.Image, d, lt: float, source: str = "", title: str = "", date: str = "", quote: str = "",
         kind: str = "", ref: str = "", y: float | None = None, x: float | None = None, tilt: float = -0.8,
         start: float = 0.3, fade: float = 0.7, drift: float = 0.006, end: float | None = None, **_) -> None:
    """Draw the source card into a frame (any size; layout coordinates). Raises on a quote of 25+ words."""
    problems = check(source, title, quote)
    if problems:
        raise ValueError("; ".join(problems))
    a = ease((lt - start) / fade) if fade else float(lt >= start)
    if end is not None:
        a *= 1 - ease((lt - (end - 0.4)) / 0.4)
    if a <= 0:
        return
    c = card_image(str(source), str(title), str(date or ""), str(quote or ""), str(kind or ""), str(ref or ""), float(tilt))
    k = img.width / W
    scale = (0.985 + 0.015 * a + drift * max(0.0, lt - start)) * k / S
    cw, ch = max(1, int(c.width * scale)), max(1, int(c.height * scale))
    im = c.resize((cw, ch), Image.LANCZOS)
    if a < 1:
        im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    cx = (W / 2 if x is None else x) * k
    cy = ((300 if y is None else y) + 14 * (1 - a)) * k  # rises into place as it fades in
    img.alpha_composite(im, (int(cx - cw / 2), int(cy - ch / 2)))


@lru_cache(maxsize=2)
def desk(size: tuple[int, int] = (W * 2, H * 2)) -> Image.Image:
    """A dark, warm, softly textured backdrop for a card with no plate behind it."""
    rng = np.random.default_rng(7)
    acc = np.zeros((size[1], size[0]), np.float32)
    for sc, w in ((3, 0.5), (10, 0.3), (400, 0.2)):
        g = rng.random((max(2, sc * size[1] // size[0] + 2), sc + 2)).astype(np.float32)
        acc += np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize(size, Image.BICUBIC), np.float32) / 255 * w
    yy, xx = np.mgrid[0:size[1], 0:size[0]].astype(np.float32)
    r = np.hypot((xx - size[0] / 2) / (size[0] / 2), (yy - size[1] * 0.45) / (size[1] / 2))
    light = np.clip(1.15 - 0.55 * r, 0.35, 1.0)
    rgb = np.asarray((58, 46, 36), np.float32) * (0.75 + 0.45 * acc[..., None]) * light[..., None]
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert("RGBA")
