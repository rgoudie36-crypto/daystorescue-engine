"""Cut a vertical YouTube Short (1080x1920) from a finished episode.

    python scripts/shorts.py ep04-thai-cave "415.35-431.75,436.73-443.6" "FOUND ALIVE AFTER 10 DAYS" out/shorts/x.mp4 [crop_x] [--end-note]

Segments are start-end times in seconds (or mm:ss) from the episode's .srt, joined in the order given, so a
Short can open on its strongest line. Cut each segment on whole sentences: start at a cue's start, end
just after a cue's end, never across a scene change.

Layout: the hook fills the top third in big white letters with a heavy black outline, on a dark band;
the picture fills the screen below it (scaled up and cropped to a 9:16 window at crop_x, 0..1, default
the centre), big 1-3 word captions low in the picture (clear of faces in the middle of the frame and
of the player's title and channel name over the bottom 420 px), and a blurred copy of the frame behind.
The channel tag sits under the hook with at least TAG_GAP px of clear space.

--end-note adds a gold "FULL VIDEO" badge with an arrow pointing down for the last 3 s, on the left
just above the player's UI, where the Related video link shows; captions in those seconds move up
to clear it. Off by default (publish/queue.yaml: settings shorts_end_note, per-item end_note).

The opening is built to stop the swipe (short-ep04-found kept only 24% of Shorts-feed viewers): frame 0
already shows the hook and the picture (no fade from black), the voice starts within about 0.05 s (the
first segment's lead-in before the voice is trimmed), the picture pushes in from 100% to 108% over the
first 1.5 s, and a dark opening frame is lifted for the first 2 s, easing back by 3 s.

--dashboard '<json>' draws the survival dashboard (daystorescue/dashboard.py: a day or hour counter and up to
three gauges) at the top left of the picture, just under the gold line. Its key times are seconds into the
Short or words of the narration (looked up in the Short's own subtitles). --source 'Source: AP, 9 Apr 1943'
adds a small source line at the bottom left of the picture for the last SOURCE_SECONDS; captions in those
seconds move up to clear it (and it sits above the end note when both show). Both are off unless given
(publish/queue.yaml: per-item `dashboard:` and `source:`).

--end-pointer (experiment 17, docs/intel/subscribers.md S2) replaces the end note: for the last
POINTER_SECONDS the clock hands off to the Subscribe button: the DAY card's gold accent bar (or, with no
dashboard, the hook band's gold rule) grows out and runs down the left margin as a thin gold line, eases
through one soft elbow and closes a gold ring, clockwise like a hand completing a lap, round POINTER_TARGET,
where the phone Shorts player shows the channel avatar beside the @handle and Subscribe pill. "MORE TRUE
STORIES" sits beside the line in the dashboard's panel style. The ring then breathes very slowly. Line and ring
match the episode end plate's leader line and ring (daystorescue/endplate.py), so Shorts and episodes share
one mark. It never draws
in the player's right-hand action column (x >= ACTION_X) or in the bottom UI band; the source line and
captions move up above it, as they do for the end note. Exclusive with --end-note.

--pictures NAME draws the picture from daystorescue/heat_NAME.py (made for the vertical frame, no crop and no
push-in) instead of cutting it from the episode; the narration, music and captions still come from the episode.
--accent cream sets the gold line, tag and badges in cream for this Short only (publish/queue.yaml: per-item
`pictures:` and `accent:`).
"""

from __future__ import annotations

import io
import json
import math
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageStat

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from daystorescue import dashboard  # noqa: E402

FONTS = ROOT / "daystorescue" / "fonts"
SW, SH = 1080, 1920
PIC_H, PIC_Y = 1150, 600  # the picture band, under the hook band (the top third)
HOOK_TOP, HOOK_BOTTOM = 150, 570  # the hook's box: below the Shorts top bar, above the picture
HOOK_SIZES = range(132, 71, -4)  # the hook takes the largest size that fits in 3 lines
HOOK_MARGIN = 56
TAG_TEXT, TAG_Y, TAG_SIZE = "Full story: @DayCountFiles", 540, 34  # the channel tag under the hook
TAG_GAP = 32  # clear space between the hook's outlined letters and the tag
UI_BOTTOM = 420  # the Shorts player covers the bottom of the frame: title, channel name, related video
# Captions sit in the lower third of the picture, clear of the frame's centre (faces) and above the
# player's UI: the bottom of a caption line is CAP_BOTTOM px from the top of the frame.
CAP_SIZE, CAP_OUTLINE, CAP_BOTTOM = 93, 21, SH - UI_BOTTOM - 20
# The optional end note (off unless asked for): a "FULL VIDEO" badge with an arrow pointing down at
# the Related video link, which the player shows on the left just above the channel name.
END_NOTE_SECONDS, END_NOTE_FADE = 3.0, 0.25
NOTE_X, NOTE_BOTTOM = 40, SH - UI_BOTTOM - 12
NOTE_TEXT, NOTE_TEXT_SIZE, NOTE_H, NOTE_PAD, NOTE_ARROW = "FULL VIDEO", 50, 86, 26, 40
NOTE_GAP = 26  # captions shown with the end note move up to clear the badge by this much
GOLD = (250, 196, 46)
ACCENTS = {"gold": GOLD, "cream": (252, 233, 205)}  # --accent: what GOLD is for one Short
INK = (14, 11, 10)
FPS = 24  # the engine's frame rate (daystorescue/look.py)
ZOOM, ZOOM_SECONDS = 1.08, 1.5  # the opening push-in
LIFT_SECONDS, LIFT_EASE = 2.0, 1.0  # a dark opening is lifted this long, then eased back
DARK_LUMA, TARGET_LUMA = 80, 92  # mean luma (0-255) under which the opening is lifted, and the aim
MAX_LEAD = 0.6  # never trim more than this before the first word
# The survival dashboard (optional): top left of the picture, under the gold line, at the Short's scale.
DASH_X, DASH_Y, DASH_SCALE = 36, PIC_Y + 26, 1.25
# The source line (optional): small, bottom left of the picture, for the last SOURCE_SECONDS.
SOURCE_SECONDS, SOURCE_FADE, SOURCE_MAX = 4.0, 0.4, 70
SRC_X, SRC_BOTTOM, SRC_SIZE, SRC_H, SRC_PAD, SRC_GAP = 40, SH - UI_BOTTOM - 14, 31, 50, 18, 22
# The subscribe pointer (experiment 17, optional, exclusive with the end note).
# Where to point: the phone Shorts player draws its channel row (round avatar, @handle, Subscribe pill) at the
# bottom left, inside the bottom UI_BOTTOM band: above the title/description lines and just under the Related
# video link. On a 1080x1920 frame the avatar's centre sits about 84 px from the left and 300 px from the
# bottom, and the row runs right from there to about x 520. This is an estimate from the player's layout on
# common phones (it moves a little with screen shape and app version), so the ring is drawn a little wider
# than the avatar (POINTER_RING) and left open in the middle: the player's own avatar shows through it.
POINTER_TARGET = (84, SH - 300)
# The player's like / dislike / comment / share / remix buttons run down the right edge, about 150 px wide
# from the middle of the frame to the bottom: nothing of the pointer may draw at or right of ACTION_X.
ACTION_X = SW - 170
POINTER_SECONDS = END_NOTE_SECONDS  # the end note's slot: the last 3 s
POINTER_LABEL_Y = SH - UI_BOTTOM - 170  # top of the label panel
POINTER_TEXT, POINTER_TEXT_SIZE, POINTER_H = "MORE TRUE STORIES", 44, 76  # the label
POINTER_LABEL_GAP = 34  # from the avatar's column to the label panel's left edge
# The mark, at the end plate's weight: its leader line and ring are 3 px on the 1280-wide layout, 4.5 px on
# its 1920-wide render. Shorts use 6 px: they are watched on a phone, where 4 px read as faint (owner, 16 Dec). The line leaves the DAY card's bar at the bar's width and tapers to
# POINTER_LINE over POINTER_TAPER px; it drops down the left margin at the bar's x, then one soft S-elbow
# (POINTER_ELBOW px tall) carries it right into the ring's 12 o'clock. A faint keyline under the gold keeps it
# readable on snow (no glow, no shadow).
POINTER_LINE, POINTER_TAPER, POINTER_RING, POINTER_ELBOW = 6, 70, 52, 150
POINTER_KEYLINE = 90  # alpha of the 1 px dark keyline either side of the gold
# Variant B: a watch bezel, POINTER_TICKS short ticks round the ring at low alpha (0 = none, variant A).
POINTER_TICKS, TICK_IN, TICK_OUT, TICK_W, TICK_ALPHA = 0, 9, 17, 2, 110
# With the pointer on, the source line moves right of the line's lane down the left margin.
SRC_X_POINTER = 66
POINTER_SS = 3  # the line and ring are drawn this many times larger, then scaled down, for clean curves
# timeline, seconds into the pointer: the line runs down (an ease in and out, like a hand-drawn stroke); the
# label fades in as the line passes it; the ring sweeps a full lap; then it breathes once every PT_BREATHE s
PT_LINE, PT_LINE_DRAW, PT_LABEL, PT_LABEL_FADE = 0.0, 1.15, 0.6, 0.4
PT_RING, PT_RING_DRAW, PT_BREATHE = 1.15, 0.8, 2.6


def ts(s: str) -> float:
    if ":" not in s:
        return float(s)
    p = [float(x) for x in s.replace(",", ".").split(":")]
    return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]


def srt_ts(t: float) -> str:
    t = max(0.0, t)
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def cues(src: Path):
    for block in src.read_text().strip().split("\n\n"):
        lines = block.split("\n")
        if len(lines) >= 3 and "-->" in lines[1]:
            a, b = (ts(x.strip()) for x in lines[1].split("-->"))
            yield a, b, " ".join(lines[2:])


def caption_chunks(src: Path, segments, words: int = 3) -> list[tuple[float, float, str]]:
    """Captions for the stitched clip: each cue split into chunks of up to `words` words, timed by length."""
    out, offset = [], 0.0
    for s0, s1 in segments:
        for a, b, text in cues(src):
            if b <= s0 or a >= s1:
                continue
            a, b = max(a, s0), min(b, s1)
            ws = text.split()
            chunks = [" ".join(ws[i:i + words]) for i in range(0, len(ws), words)]
            total = sum(len(c) for c in chunks) or 1
            t = a
            for c in chunks:
                d = (b - a) * len(c) / total
                out.append((offset + t - s0, offset + t + d - s0, c))
                t += d
        offset += s1 - s0
    return out


def ass_ts(t: float) -> str:
    cs = int(round(max(0.0, t) * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def caption_bottom(start: float, end: float, note_from: float | None, source_from: float | None = None,
                   note_on: bool = False, pointer: bool = False) -> int:
    """Where the bottom of a caption shown from `start` to `end` sits (px from the top): CAP_BOTTOM,
    or above the end-note badge (the subscribe pointer when `pointer`) and the source line when they are
    on screen at the same time. `note_from` is when the end note or the pointer shows."""
    bottom = CAP_BOTTOM
    if note_from is not None and end > note_from:
        bottom = end_slot_top(pointer) - NOTE_GAP
    if source_from is not None and end > source_from:
        bottom = min(bottom, source_box_top(note_on, pointer) - SRC_GAP)
    return bottom


def end_slot_top(pointer: bool = False) -> int:
    """Top (px) of what the Short shows in its end slot: the end-note badge, or the subscribe pointer's
    label (its line runs down the left margin, outside the captions' margins)."""
    return pointer_clear_top() if pointer else NOTE_BOTTOM - note_size()[1]


def captions(src: Path, segments, dst: Path, note_from: float | None = None, words: int = 3,
             source_from: float | None = None, note_on: bool = False, pointer: bool = False) -> None:
    """The burned-in captions as an .ass file on a 1080x1920 canvas, so every position is in frame
    pixels. `note_from`: when the end note (or with `pointer`, the subscribe pointer) shows, captions from
    then on are raised above it; `source_from` the same for the source line (`note_on`: the end note is on
    in this Short)."""
    head = ("[Script Info]\nScriptType: v4.00+\n"
            f"PlayResX: {SW}\nPlayResY: {SH}\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
            "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, "
            "Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            f"Style: Cap,Inter Tight,{CAP_SIZE},&H00FFFFFF,&H00FFFFFF,&H00100C0A,&H00000000,-1,0,0,0,100,100,"
            f"0,0,1,{CAP_OUTLINE},0,2,60,60,{SH - CAP_BOTTOM},1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    lines = []
    for a, b, text in caption_chunks(src, segments, words):
        text = text.replace("\\", "/").replace("{", "(").replace("}", ")")
        bottom = caption_bottom(a, b, note_from, source_from, note_on, pointer)
        lines.append(f"Dialogue: 0,{ass_ts(a)},{ass_ts(b)},Cap,,0,0,{SH - bottom},,{text}")
    dst.write_text(head + "\n".join(lines) + "\n")


def _font(name: str, size: int, weight: int) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONTS / name), size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def hook_layout(hook: str, max_lines: int = 3) -> dict:
    """The hook at the largest size whose wrapped lines fit the width and whose outlined letters fit
    between HOOK_TOP and TAG_GAP above the channel tag, centred in that space. Returns font, lines,
    line height, stroke, y (where the first line is drawn) and the ink's top and bottom."""
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    words = hook.upper().split()
    space_bottom = tag_box()[1] - TAG_GAP
    best = None
    for size in HOOK_SIZES:
        f = _font("InterTight-Variable.ttf", size, 900)
        lines, line = [], ""
        for w in words:
            trial = f"{line} {w}".strip()
            if d.textlength(trial, font=f) <= SW - 2 * HOOK_MARGIN:
                line = trial
            else:
                lines.append(line)
                line = w
        lines.append(line)
        lines = [l for l in lines if l]
        lh = round(size * 1.08)
        stroke = max(6, size // 11)
        boxes = [d.textbbox((0, 0), l, font=f, stroke_width=stroke) for l in lines]
        top, bottom = min(b[1] for b in boxes), (len(lines) - 1) * lh + max(b[3] for b in boxes)
        best = dict(font=f, lines=lines, lh=lh, stroke=stroke, ink=(top, bottom))
        if (len(lines) <= max_lines and all(d.textlength(l, font=f) <= SW - 2 * HOOK_MARGIN for l in lines)
                and bottom - top <= space_bottom - HOOK_TOP):
            break
    top, bottom = best["ink"]
    y = HOOK_TOP + (space_bottom - HOOK_TOP - (bottom - top)) / 2 - top
    best.update(y=y, ink_top=y + top, ink_bottom=y + bottom)
    return best


def fit_hook(hook: str, max_lines: int = 3) -> tuple[ImageFont.FreeTypeFont, list[str], int]:
    """(font, lines, line height) of hook_layout()."""
    h = hook_layout(hook, max_lines)
    return h["font"], h["lines"], h["lh"]


def tag_box() -> tuple[int, int, int, int]:
    """The channel tag's ink box (left, top, right, bottom) in frame pixels."""
    f = _font("InterTight-Variable.ttf", TAG_SIZE, 700)
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    w = d.textlength(TAG_TEXT, font=f)
    x0, y0, x1, y1 = d.textbbox(((SW - w) / 2, TAG_Y), TAG_TEXT, font=f)
    return round(x0), round(y0), round(x1), round(y1)


def overlay(hook: str, dst: Path) -> None:
    """The still layer: a dark band over the top third with the hook in big white letters, a heavy
    black outline and a drop shadow, and the channel tag in small gold letters under it."""
    img = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, SW, PIC_Y], fill=(*INK, 236))
    d.rectangle([0, PIC_Y - 8, SW, PIC_Y], fill=(*GOLD, 255))
    h = hook_layout(hook)
    f, lines, lh, stroke, y = h["font"], h["lines"], h["lh"], h["stroke"], h["y"]
    shadow = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    for i, line in enumerate(lines):
        w = d.textlength(line, font=f)
        sd.text(((SW - w) / 2 + 6, y + i * lh + 8), line, font=f, fill=(0, 0, 0, 200),
                stroke_width=stroke, stroke_fill=(0, 0, 0, 200))
    img.alpha_composite(shadow)
    for i, line in enumerate(lines):
        w = d.textlength(line, font=f)
        d.text(((SW - w) / 2, y + i * lh), line, font=f, fill=(255, 255, 255),
               stroke_width=stroke, stroke_fill=(0, 0, 0))
    tag = _font("InterTight-Variable.ttf", TAG_SIZE, 700)
    w = d.textlength(TAG_TEXT, font=tag)
    d.text(((SW - w) / 2, TAG_Y), TAG_TEXT, font=tag, fill=GOLD)
    img.save(dst)


def note_size() -> tuple[int, int]:
    """(width, height) of the end-note badge."""
    f = _font("InterTight-Variable.ttf", NOTE_TEXT_SIZE, 900)
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    w = d.textlength(NOTE_TEXT, font=f)
    return round(NOTE_PAD + w + NOTE_PAD * 0.7 + NOTE_ARROW + NOTE_PAD), NOTE_H


def end_note(dst: Path) -> tuple[int, int, int, int]:
    """The end-note layer: a gold badge, "FULL VIDEO" in heavy black letters and a black arrow
    pointing down, at the left just above the player's bottom UI, where the Related video link shows.
    Returns the badge's box (left, top, right, bottom) in frame pixels."""
    w, h = note_size()
    x0, y1 = NOTE_X, NOTE_BOTTOM
    x1, y0 = x0 + w, y1 - h
    img = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    sh = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0 - 4, y0 - 4, x1 + 4, y1 + 4], radius=h // 2 + 4, fill=(0, 0, 0, 150))
    img.alpha_composite(sh)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, y0, x1, y1], radius=h // 2, fill=(*GOLD, 255), outline=(*INK, 255), width=4)
    f = _font("InterTight-Variable.ttf", NOTE_TEXT_SIZE, 900)
    bx = d.textbbox((0, 0), NOTE_TEXT, font=f)
    ty = y0 + (h - (bx[3] - bx[1])) / 2 - bx[1]
    d.text((x0 + NOTE_PAD, ty), NOTE_TEXT, font=f, fill=(*INK, 255))
    # the arrow: a shaft and a head, pointing down at the Related video link
    ax = x0 + NOTE_PAD + d.textlength(NOTE_TEXT, font=f) + NOTE_PAD * 0.7 + NOTE_ARROW / 2
    top, tip = y0 + 18, y1 - 16
    shaft = 11
    d.rectangle([ax - shaft / 2, top, ax + shaft / 2, tip - 18], fill=(*INK, 255))
    d.polygon([(ax - NOTE_ARROW / 2, tip - 22), (ax + NOTE_ARROW / 2, tip - 22), (ax, tip)], fill=(*INK, 255))
    img.save(dst)
    return x0, y0, x1, y1


def source_box_top(note_on: bool = False, pointer: bool = False) -> int:
    """Top of the source line's panel (px): just above the player's UI, or above the end note or the
    subscribe pointer when one is on."""
    if pointer:
        bottom = pointer_clear_top() - SRC_GAP
    else:
        bottom = NOTE_BOTTOM - NOTE_H - SRC_GAP if note_on else SRC_BOTTOM
    return bottom - SRC_H


def source_font(text: str) -> ImageFont.FreeTypeFont:
    """The source line's font: SRC_SIZE, smaller if needed so the line fits inside the picture's margins."""
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    for size in range(SRC_SIZE, 21, -1):
        f = _font("InterTight-Variable.ttf", size, 650)
        if d.textlength(text, font=f) + 2 * SRC_PAD <= SW - 2 * SRC_X_POINTER:
            return f
    return f


def source_line(text: str, dst: Path, note_on: bool = False, pointer: bool = False) -> tuple[int, int, int, int]:
    """The source-line layer: the source in small light letters on a dark pill, bottom left of the picture;
    the words up to the first colon ("Source:") in gold. Returns the pill's box (left, top, right, bottom)."""
    f = source_font(text)
    img = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    w = d.textlength(text, font=f)
    x0, y0 = (SRC_X_POINTER if pointer else SRC_X), source_box_top(note_on, pointer)
    x1, y1 = round(x0 + SRC_PAD + w + SRC_PAD), y0 + SRC_H
    d.rounded_rectangle([x0, y0, x1, y1], radius=SRC_H // 2, fill=(*INK, 190))
    bx = d.textbbox((0, 0), text, font=f)
    ty = y0 + (SRC_H - (bx[3] - bx[1])) / 2 - bx[1]
    head, sep, rest = text.partition(":")
    if sep:
        d.text((x0 + SRC_PAD, ty), head + sep, font=f, fill=(*GOLD, 255))
        d.text((x0 + SRC_PAD + d.textlength(head + sep, font=f), ty), rest, font=f, fill=(240, 236, 228, 255))
    else:
        d.text((x0 + SRC_PAD, ty), text, font=f, fill=(240, 236, 228, 255))
    img.save(dst)
    return x0, y0, x1, y1


def _ease(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


HOOK_RULE = (40, PIC_Y - 8, 8)  # where the line leaves the hook band's gold rule: x, y (top of the rule), width


def dash_origin(dash, t: float) -> tuple[float, float, float]:
    """Where the line leaves the DAY card at `t` seconds into the Short: the middle of the card's gold accent
    bar, a corner radius above the bar's bottom (so the line grows out of it), and the bar's width."""
    m = dashboard.Metrics(DASH_SCALE)
    p = dashboard.panel(dash, t, DASH_SCALE)
    if p is None:
        return HOOK_RULE
    col = np.asarray(p)[:, m.bar // 2, 3]
    ys = np.where(col > 0)[0]
    bottom = DASH_Y + (int(ys.max()) if len(ys) else 0)
    return DASH_X + m.bar / 2, bottom - m.radius, m.bar


def _bezier(p0, p1, p2, p3, n: int = 40):
    return [tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d
                  for a, b, c, d in zip(p0, p1, p2, p3)) for t in (k / n for k in range(1, n + 1))]


def pointer_geometry(origin=None) -> dict:
    """The pointer's fixed layout in frame px: the label panel's box; the line's path from `origin` (x, y,
    width: the DAY card's bar from dash_origin(), or the hook band's rule by default) straight down the left
    margin, then one soft S-elbow into the ring's 12 o'clock; and the ring (centre, radius) round POINTER_TARGET."""
    ox, oy, ow = origin or HOOK_RULE
    cx, cy = POINTER_TARGET
    r = POINTER_RING
    f = _font("InterTight-Variable.ttf", POINTER_TEXT_SIZE, 900)
    w = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(POINTER_TEXT, font=f)
    bar, pad = 9, 24
    lx0, ly0 = cx + POINTER_LABEL_GAP, POINTER_LABEL_Y
    label = (lx0, ly0, round(lx0 + bar + pad * 2 + w), ly0 + POINTER_H)
    top = (cx, cy - r)
    ye = top[1] - POINTER_ELBOW
    path = [(ox, oy), (ox, ye)] + _bezier((ox, ye), (ox, ye + POINTER_ELBOW * 0.55),
                                          (cx, top[1] - POINTER_ELBOW * 0.45), top)
    return dict(label=label, font=f, bar=bar, pad=pad, origin=(ox, oy, ow), path=path, ring=(cx, cy, r))


def pointer_clear_top() -> int:
    """What captions and the source line keep clear of: the top of the label panel."""
    return POINTER_LABEL_Y - 2


def pointer_box(origin=None) -> tuple[int, int, int, int]:
    """The largest box the pointer covers (left, top, right, bottom), in frame px, over its whole animation."""
    g = pointer_geometry(origin)
    cx, cy, r = g["ring"]
    r += 3 + POINTER_LINE + TICK_OUT  # room for the bezel ticks, whichever variant draws
    ox, oy, ow = g["origin"]
    lx0, ly0, lx1, ly1 = g["label"]
    return (math.floor(min(cx - r, ox - ow / 2 - 2)), math.floor(min(oy, ly0) - 2),
            math.ceil(max(lx1 + 2, cx + r)), math.ceil(max(ly1 + 16, cy + r)))


def _partial(path, u: float):
    """The first fraction `u` of a polyline, by length, and the length drawn."""
    seg = [math.dist(a, b) for a, b in zip(path, path[1:])]
    left = total = sum(seg) * max(0.0, min(1.0, u))
    out = [path[0]]
    for (a, b), n in zip(zip(path, path[1:]), seg):
        if left >= n:
            out.append(b)
            left -= n
        else:
            k = left / n if n else 0
            out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
            break
    return out, total


def _ease_in_out(x: float) -> float:
    """A hand's stroke: slow off the mark, quick through the middle, settling at the end (smootherstep)."""
    x = max(0.0, min(1.0, x))
    return x * x * x * (x * (6 * x - 15) + 10)


def pointer_layer(lt: float, origin=None, ticks: int | None = None) -> Image.Image:
    """The subscribe pointer `lt` seconds after it starts, as a transparent full-frame RGBA layer. The line
    grows out of `origin` (the DAY card's gold bar) down the left margin and closes a ring round the channel
    avatar, clockwise from 12 like a clock hand's lap, with `ticks` faint bezel ticks (POINTER_TICKS when
    None); the "MORE TRUE STORIES" panel fades in beside the line as it passes; then the ring breathes."""
    ticks = POINTER_TICKS if ticks is None else ticks
    img = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    g = pointer_geometry(origin)
    # the label
    a = _ease((lt - PT_LABEL) / PT_LABEL_FADE)
    if a > 0:
        layer = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        rise = round(10 * (1 - a))
        x0, y0, x1, y1 = g["label"]
        y0, y1 = y0 + rise, y1 + rise
        r, bar = 14, g["bar"]
        d.rounded_rectangle([x0, y0, x1, y1], r, fill=(*INK, 205))
        d.rounded_rectangle([x0, y0, x0 + bar + r, y1], r, fill=(*GOLD, 255))
        d.rectangle([x0 + bar, y0, x0 + bar + r + 2, y1], fill=(*INK, 205))
        f = g["font"]
        bx = d.textbbox((0, 0), POINTER_TEXT, font=f)
        ty = y0 + (POINTER_H - (bx[3] - bx[1])) / 2 - bx[1]
        d.text((x0 + bar + g["pad"], ty), POINTER_TEXT, font=f, fill=(255, 255, 255, 255))
        if a < 1:
            layer.putalpha(layer.getchannel("A").point(lambda v: round(v * a)))
        img.alpha_composite(layer)
    # the line and the ring, drawn POINTER_SS times larger in the pointer's box, then scaled down
    u = _ease_in_out((lt - PT_LINE) / PT_LINE_DRAW)
    if u <= 0:
        return img
    bx0, by0, bx1, by1 = pointer_box(origin)
    k = POINTER_SS
    big = Image.new("RGBA", ((bx1 - bx0) * k, (by1 - by0) * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)

    def P(pt):
        return ((pt[0] - bx0) * k, (pt[1] - by0) * k)

    ox, oy, ow = g["origin"]
    pts, drawn = _partial(g["path"], u)
    cx, cy, r = g["ring"]
    sweep = _ease_in_out((lt - PT_RING) / PT_RING_DRAW)
    breath = 0.0
    if lt > PT_RING + PT_RING_DRAW:  # very slow: out and back once per PT_BREATHE
        breath = 0.5 - 0.5 * math.cos(2 * math.pi * (lt - PT_RING - PT_RING_DRAW) / PT_BREATHE)
    rr, ring_a = r + 2 * breath, 1 - 0.22 * breath
    lw = POINTER_LINE * k
    taper_to = min(drawn, POINTER_TAPER)
    for keyline in (True, False):
        grow = 2 * k if keyline else 0
        colour = (0, 0, 0, POINTER_KEYLINE) if keyline else (*GOLD, 255)
        # the taper out of the card's bar, then the line at the end plate's weight
        if taper_to > 0:
            w0, w1 = ow * k + grow, (ow + (POINTER_LINE - ow) * taper_to / POINTER_TAPER) * k + grow
            (x, y0), y1 = P((ox, oy)), P((ox, oy + taper_to))[1]
            d.polygon([(x - w0 / 2, y0), (x + w0 / 2, y0), (x + w1 / 2, y1), (x - w1 / 2, y1)], fill=colour)
        if drawn > POINTER_TAPER:
            tail, _ = _partial(g["path"], POINTER_TAPER / max(drawn, 1) * u)
            rest = [tail[-1]] + [q for q in pts if q[1] > tail[-1][1] + 0.01 or q[0] != tail[-1][0]]
            d.line([P(q) for q in rest], fill=colour, width=round(lw + grow), joint="curve")
            end = P(pts[-1])
            half = (lw + grow) / 2
            d.ellipse([end[0] - half, end[1] - half, end[0] + half, end[1] + half], fill=colour)  # a round tip
        if sweep > 0:
            c = colour[:3] + (round(colour[3] * ring_a),)
            R, wd = rr * k, lw + grow
            box = [P((cx, cy))[0] - R - wd / 2, P((cx, cy))[1] - R - wd / 2,
                   P((cx, cy))[0] + R + wd / 2, P((cx, cy))[1] + R + wd / 2]
            d.arc(box, -90, -90 + 360 * sweep, fill=c, width=round(wd))
            for n in range(ticks):  # the bezel: each tick shows once the hand has passed it
                ang = n / ticks
                if ang > sweep or keyline:
                    continue
                th = -math.pi / 2 + 2 * math.pi * ang
                p0 = P((cx + (rr + TICK_IN) * math.cos(th), cy + (rr + TICK_IN) * math.sin(th)))
                p1 = P((cx + (rr + TICK_OUT) * math.cos(th), cy + (rr + TICK_OUT) * math.sin(th)))
                d.line([p0, p1], fill=(*GOLD, round(TICK_ALPHA * ring_a)), width=TICK_W * k)
    small = big.resize((bx1 - bx0, by1 - by0), Image.LANCZOS)
    img.alpha_composite(small, (bx0, by0))
    return img


def pointer_frames(seconds: float, folder: Path, origin=None) -> tuple[Path, tuple[int, int, int, int]]:
    """One PNG per frame of the pointer's `seconds`, cropped to a fixed box around it (identical frames are
    hard links of one file). Returns the ffmpeg image-sequence pattern and the box (left, top, right, bottom)."""
    import os
    folder.mkdir(parents=True, exist_ok=True)
    x0, y0, x1, y1 = pointer_box(origin)
    box = (max(0, x0 - 20) // 2 * 2, max(0, y0 - 30) // 2 * 2, min(SW, x1 + 20), min(SH, y1 + 20))
    prev_key, prev_path = None, None
    for i in range(int(math.ceil(seconds * FPS)) + 1):
        img = pointer_layer(i / FPS, origin).crop(box)
        raw = img.tobytes()
        path = folder / f"{i:05d}.png"
        if raw == prev_key:
            os.link(prev_path, path)
        else:
            img.save(path)
            prev_key, prev_path = raw, path
    return folder / "%05d.png", box


def short_spans(src: Path, segments) -> list[tuple[float, float, str]]:
    """The narration cues inside the Short, on the Short's own clock: (start, end, text)."""
    out, offset = [], 0.0
    for s0, s1 in segments:
        for a, b, text in cues(src):
            if b > s0 and a < s1:
                out.append((offset + max(a, s0) - s0, offset + min(b, s1) - s0, text))
        offset += s1 - s0
    return out


def short_dashboard(spec: dict, src: Path, segments) -> "dashboard.Dash":
    """A queue item's `dashboard:` block, its word times looked up in the Short's subtitles."""
    spans = short_spans(src, segments) if src.exists() else []
    return dashboard.build(spec, lambda a: dashboard.word_time(spans, a) if isinstance(a, str) else a)


def dash_box(dash) -> tuple[int, int, int, int]:
    """The largest box the dashboard covers over the Short (left, top, right, bottom), in frame px."""
    w, h = dashboard.max_size(dash, DASH_SCALE)
    return DASH_X, DASH_Y, DASH_X + w, DASH_Y + h


def dashboard_frames(dash, dur: float, folder: Path) -> Path:
    """One PNG per frame of the Short with the dashboard panel on a fixed transparent canvas (identical
    frames are hard links of one file). Returns the ffmpeg image-sequence pattern."""
    import os
    folder.mkdir(parents=True, exist_ok=True)
    w, h = dashboard.max_size(dash, DASH_SCALE)
    canvas = (w + 40, h + 40)  # room for the counter's pop
    prev_key, prev_path = None, None
    for i in range(int(math.ceil(dur * FPS)) + 1):
        img = Image.new("RGBA", canvas, (0, 0, 0, 0))
        p = dashboard.panel(dash, i / FPS, DASH_SCALE)
        if p is not None:
            img.alpha_composite(p.crop((0, 0, min(p.width, canvas[0]), min(p.height, canvas[1]))))
        raw = img.tobytes()
        path = folder / f"{i:05d}.png"
        if raw == prev_key:
            os.link(prev_path, path)
        else:
            img.save(path)
            prev_key, prev_path = raw, path
    return folder / "%05d.png"


def voice_onset(samples: np.ndarray, sr: int, window: float = 0.02, drop_db: float = 12.0) -> float:
    """Seconds of lead-in before the voice in a clip's opening (mono float samples): the first
    20 ms window within `drop_db` of the loudest one, less one window so the first consonant
    survives. The music bed sits well below the voice, so it does not count as a start."""
    n = max(1, int(sr * window))
    frames = len(samples) // n
    if frames == 0:
        return 0.0
    rms = np.sqrt(np.mean(samples[: frames * n].reshape(frames, n) ** 2, axis=1))
    db = 20 * np.log10(rms + 1e-9)
    hit = int(np.argmax(db >= db.max() - drop_db))
    return round(min(MAX_LEAD, max(0, hit - 1) * window), 3)


def lead_in(src: Path, start: float, seconds: float = 1.5) -> float:
    """voice_onset() for the episode's audio at `start`; 0 when it cannot be read."""
    sr = 16000
    try:
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{start:.3f}", "-t", str(seconds),
                              "-i", str(src), "-vn", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                             capture_output=True, check=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        return 0.0
    return voice_onset(np.frombuffer(raw, np.int16).astype(np.float32) / 32768, sr)


def frame_luma(src: Path, at: float = 0.0) -> float | None:
    """Mean luma (0-255) of the frame of `src` at `at` seconds, or None."""
    try:
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{at:.3f}", "-i", str(src),
                              "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
                             capture_output=True, check=True).stdout
        return ImageStat.Stat(Image.open(io.BytesIO(raw)).convert("L")).mean[0]
    except Exception:
        return None


def lift_gamma(luma: float | None) -> float:
    """Gamma for a dark opening: 1.0 (no change) at or above DARK_LUMA, else the gamma that brings
    the mean up to about TARGET_LUMA, capped at 1.7 so it stays natural."""
    if luma is None or luma >= DARK_LUMA:
        return 1.0
    m = max(luma, 8) / 255
    return round(min(1.7, max(1.0, math.log(m) / math.log(TARGET_LUMA / 255))), 3)


def opening_filters(gamma: float) -> str:
    """ffmpeg filters for the picture's opening: the push-in, and the lift when gamma > 1."""
    z = f"if(lt(it,{ZOOM_SECONDS}),1+{ZOOM - 1:.3f}*(1-pow(1-it/{ZOOM_SECONDS},2)),{ZOOM})"  # ease-out
    out = (f"zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={SW}x{PIC_H}:fps={FPS}")
    if gamma > 1.0:
        # full lift to LIFT_SECONDS, then eased back to none over LIFT_EASE
        k = f"clip(1-(t-{LIFT_SECONDS})/{LIFT_EASE},0,1)"
        out += (f",eq=gamma='1+{gamma - 1:.3f}*{k}':contrast='1+0.06*{k}'"
                f":saturation='1+0.08*{k}':eval=frame")
    return out


def clean_segments(stem: str, segments, tmp: Path):
    """Render each segment from the episode's scene file without its on-screen text (labels, title cards,
    day badge), so the picture can be cropped to 9:16 without cutting words in half. Needs the episode's
    voice cache (present after any full render). Returns None when the scene file is missing."""
    yaml_path = ROOT / "episodes" / f"{stem}.yaml"
    if not yaml_path.exists():
        return None
    sys.path.insert(0, str(ROOT))
    from daystorescue.episode import load
    from daystorescue.render import render_range
    ep = load(yaml_path, ROOT / "cache" / "voice", ROOT / "models")
    return [render_range(ep, tmp / f"seg{i}.mp4", a, b) for i, (a, b) in enumerate(segments)]


def picture_module(name: str):
    """The module that draws a Short's own pictures (--pictures): daystorescue/heat_NAME.py."""
    import importlib
    if not name.isidentifier() or not (ROOT / "daystorescue" / f"heat_{name}.py").exists():
        sys.exit(f"--pictures {name}: no daystorescue/heat_{name}.py")
    return importlib.import_module(f"daystorescue.heat_{name}")


def segment_audio(stem: str, segments, tmp: Path) -> list[Path]:
    """Each segment's sound from the episode's own mix (narration, music, levels), without rendering its picture."""
    import soundfile as sf
    from daystorescue.episode import load
    from daystorescue.render import mix_audio
    from daystorescue.voice import SR
    mix = mix_audio(load(ROOT / "episodes" / f"{stem}.yaml", ROOT / "cache" / "voice", ROOT / "models"))
    out = []
    for i, (a, b) in enumerate(segments):
        out.append(tmp / f"seg{i}.wav")
        sf.write(out[-1], mix[int(a * SR):int(b * SR)], SR)
    return out


def main() -> None:
    global GOLD
    argv, opts = sys.argv[1:], {}
    for name in ("--dashboard", "--source", "--pictures", "--accent"):  # options that take a value
        if name in argv:
            i = argv.index(name)
            opts[name] = argv[i + 1]
            del argv[i:i + 2]
    args = [a for a in argv if a not in ("--end-note", "--end-pointer")]
    with_note = "--end-note" in argv
    with_pointer = "--end-pointer" in argv
    if with_note and with_pointer:
        sys.exit("--end-note and --end-pointer share the end slot: give one")
    source = (opts.get("--source") or "").strip() or None
    if opts.get("--accent", "gold") not in ACCENTS:
        sys.exit(f"--accent: one of {', '.join(ACCENTS)}")
    GOLD = ACCENTS[opts.get("--accent", "gold")]
    pictures = picture_module(opts["--pictures"]) if opts.get("--pictures") else None
    stem, segs, hook, out = args[:4]
    crop_x = float(args[4]) if len(args) > 4 else 0.5
    segments = [tuple(ts(x) for x in s.split("-")) for s in segs.split(",")]
    episode = ROOT / "out" / f"{stem}.mp4"
    lead = lead_in(episode, segments[0][0]) if episode.exists() else 0.0
    if lead and segments[0][1] - segments[0][0] > lead + 1:
        segments[0] = (segments[0][0] + lead, segments[0][1])  # the voice starts on frame 0
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        dur = sum(b - a for a, b in segments)
        note_from = max(0.0, dur - END_NOTE_SECONDS) if with_note else None
        pointer_from = max(0.0, dur - POINTER_SECONDS) if with_pointer else None
        source_from = max(0.0, dur - SOURCE_SECONDS) if source else None
        srt = ROOT / "out" / f"{stem}.srt"
        slot_from = pointer_from if with_pointer else note_from
        if source_from is None and not with_pointer:
            captions(srt, segments, tmp / "cap.ass", note_from)
        else:
            captions(srt, segments, tmp / "cap.ass", slot_from, source_from=source_from, note_on=with_note,
                     pointer=with_pointer)
        dash = short_dashboard(json.loads(opts["--dashboard"]), srt, segments) if opts.get("--dashboard") else None
        overlay(hook, tmp / "top.png")
        if with_note:
            end_note(tmp / "note.png")
        if source:
            source_line(source, tmp / "source.png", note_on=with_note, pointer=with_pointer)
        clips = segment_audio(stem, segments, tmp) if pictures else clean_segments(stem, segments, tmp)
        gamma = 1.0 if pictures else lift_gamma(frame_luma(clips[0]) if clips else frame_luma(episode, segments[0][0]))
        if clips:  # one input per clean segment, each already trimmed
            inputs = [x for c in clips for x in ("-i", str(c))]
            parts = [f"[{i}:a]afade=t=in:d={0.02 if i == 0 else 0.08},"
                     f"afade=t=out:st={max(0.0, b - a - 0.12)}:d=0.12[a{i}];"
                     for i, (a, b) in enumerate(segments)]
            labels = [f"[{i}:v][a{i}]" for i in range(len(segments))]
            ov = len(segments)
        else:  # fall back to cutting the finished episode
            inputs = ["-i", str(ROOT / "out" / f"{stem}.mp4")]
            parts, labels = [], []
            for i, (a, b) in enumerate(segments):
                parts.append(f"[0:v]trim=start={a}:end={b},setpts=PTS-STARTPTS[v{i}];"
                             f"[0:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,afade=t=in:d={0.02 if i == 0 else 0.08},"
                             f"afade=t=out:st={max(0.0, b - a - 0.12)}:d=0.12[a{i}];")
                labels.append(f"[v{i}][a{i}]")
            ov = 1
        pic_w = round(PIC_H * 16 / 9)
        x = round((pic_w - SW) * crop_x)
        vf = ("".join(parts) + "".join(labels) + f"concat=n={len(segments)}:v=1:a=1[cv][ca];"
              f"[cv]split[p][q];"
              f"[p]scale=-2:{SH},crop={SW}:{SH},boxblur=30:2,eq=brightness=-0.32:saturation=0.75[bg];"
              f"[q]scale={pic_w}:{PIC_H},crop={SW}:{PIC_H}:{x}:0,{opening_filters(gamma)}[fg];"
              f"[bg][fg]overlay=0:{PIC_Y}[v1];[v1][{ov}:v]overlay=0:0[v2];")
        if pictures:  # the sound of the segments under a picture track drawn for the whole vertical frame
            inputs += ["-i", str(pictures.render(tmp / "pictures.mp4", dur, lead))]
            ov += 1
            vf = ("".join(parts) + "".join(f"[a{i}]" for i in range(len(segments)))
                  + f"concat=n={len(segments)}:v=0:a=1[ca];"
                  f"[{ov - 1}:v]trim=end={dur:.3f},setpts=PTS-STARTPTS[v1];[v1][{ov}:v]overlay=0:0[v2];")
        extra_in, nxt = [], ov + 1 + (1 if with_note else 0)
        if dash is not None:  # the dashboard sits on the picture, under the captions
            pattern = dashboard_frames(dash, dur, tmp / "dash")
            extra_in += ["-framerate", str(FPS), "-i", str(pattern)]
            vf += f"[{nxt}:v]format=rgba[dash];[v2][dash]overlay={DASH_X}:{DASH_Y}:eof_action=pass[v2d];"
            nxt += 1
            v2 = "v2d"
        else:
            v2 = "v2"
        vf += f"[{v2}]subtitles={tmp / 'cap.ass'}:fontsdir={FONTS}[v3];"
        if source:  # the source line fades in over the last SOURCE_SECONDS
            extra_in += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", str(tmp / "source.png")]
            vf += (f"[{nxt}:v]format=rgba,fade=t=in:st={source_from:.3f}:d={SOURCE_FADE}:alpha=1[src];"
                   f"[v3][src]overlay=0:0:enable='gte(t,{source_from:.3f})'[v3s];")
            nxt += 1
            v3 = "v3s"
        else:
            v3 = "v3"
        if with_note:  # the badge fades in over the last END_NOTE_SECONDS
            vf += (f"[{ov + 1}:v]format=rgba,fade=t=in:st={note_from:.3f}:d={END_NOTE_FADE}:alpha=1[note];"
                   f"[{v3}][note]overlay=0:0:enable='gte(t,{note_from:.3f})'[v]")
            note_in = ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", str(tmp / "note.png")]
        elif with_pointer:  # the pointer's frames start at pointer_from, cropped to its box
            origin = dash_origin(dash, pointer_from) if dash is not None else None  # the DAY card's bar
            pattern, box = pointer_frames(dur - pointer_from, tmp / "pointer", origin)
            extra_in += ["-framerate", str(FPS), "-i", str(pattern)]
            vf += (f"[{nxt}:v]format=rgba,setpts=PTS+{pointer_from:.3f}/TB[ptr];"
                   f"[{v3}][ptr]overlay={box[0]}:{box[1]}:eof_action=pass[v]")
            nxt += 1
            note_in = []
        else:
            vf += f"[{v3}]null[v]"
            note_in = []
        cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-i", str(tmp / "top.png"), *note_in, *extra_in,
               "-filter_complex", vf, "-map", "[v]", "-map", "[ca]",
               "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)]
        subprocess.run(cmd, check=True)
    print(out, round(out.stat().st_size / 1e6, 1), "MB", round(dur, 1), "s",
          f"(lead trimmed {lead:.2f}s, opening gamma {gamma}, end note {'on' if with_note else 'off'}"
          + (", end pointer on" if with_pointer else "")
          + (f", pictures {opts['--pictures']}" if pictures else "")
          + (", dashboard on" if opts.get("--dashboard") else "") + (", source line on" if source else "") + ")")


if __name__ == "__main__":
    main()
