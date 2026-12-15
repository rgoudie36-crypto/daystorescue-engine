"""The NEXT CLOCK end plate (docs/style-painted.md, "End plate"; docs/intel/subscribers.md section 4A).

An optional `endplate:` block at the top level of an episode adds one last shot after the story:

    endplate:
      plate: ep10/202_endplate_sea     # painted frame, dimmed to `dim` (0.4) with a slow push-in
      hold: 20                         # seconds from the plate's first frame to the end of the video
      header: "NEXT CLOCK · 28 DEC"    # gold, top of the card
      title: The Stolpas               # the next story; only a story that is already scheduled
      when: "29 DEC 1992 · NORTHWEST NEVADA"   # DAY 1 date and place, from that episode's sources
      teaser: A snow cave, a five-month-old, and a long walk out
      line: "The next clock starts in ... If you want to be there for day one, subscribe."   # narrated once
      ask: true                        # experiment 16 arm: true when the line asks for the subscribe

What it draws (layout px on the 1280x720 frame):
- The clock stops: the survival dashboard's last counter ("DAY 49" and its date) comes back top left, turns from
  white to gold and gains a "CLOCK STOPPED" line. No gauges. (Override with `counter:` and `date:`.)
- The NEXT CLOCK card on the right, in CARD_BOX, in the dashboard's panel style.
- A thin gold leader line from the stopped counter down to SUBSCRIBE_BOX, where the owner places YouTube's
  end-screen Subscribe element, with a faint ring round it. VIDEO_BOX, under the card, is left clear for the
  end-screen video element. Nothing is drawn in either box (apart from the ring on the circle's edge) or in the
  bottom 10% of the frame, where the player controls sit.
The narrated line starts `pause` seconds (1.2) after the plate appears, so it never runs over the story's last line.
"""

from __future__ import annotations

import math

from PIL import Image, ImageDraw

from . import dashboard
from .dashboard import BACK, CREAM, GOLD, WHITE, _font
from .look import H, W, ease

DIM, PAUSE, HOLD = 0.4, 1.2, 20.0
HOLD_MIN, HOLD_MAX = 5.0, 25.0      # YouTube end screens run 5-20 s; the plate must hold at least as long as ours
PANEL_SCALE = 0.94                  # render.DASH_SCALE
COUNTER_XY = (28, 24)               # same corner as the dashboard (render.DASH_XY)
CARD_BOX = (668, 36, 1212, 300)     # the NEXT CLOCK card
VIDEO_BOX = (668, 322, 1212, 628)   # 16:9 slot for the end-screen video element, under the card
SUBSCRIBE_BOX = (90, 330, 250, 490)  # the end-screen Subscribe element (a circle) under the stopped counter
SAFE_BOTTOM = H * 0.9               # player controls: nothing drawn below this
REQUIRED = ("plate", "header", "title", "teaser", "line")
TEASER_MAX = 60
# timeline (seconds into the end plate)
T_GOLD, T_CARD, T_LEADER = 0.2, 1.0, 1.8
TURN, CARD_FADE, LEADER_DRAW = 0.8, 0.7, 0.8


def check(spec) -> list[str]:
    """Problems with an `endplate:` block (empty list when fine)."""
    if not isinstance(spec, dict):
        return ["endplate must be a mapping"]
    out = [f"endplate needs `{k}`" for k in REQUIRED if not str(spec.get(k) or "").strip()]
    hold = float(spec.get("hold", HOLD))
    if not HOLD_MIN <= hold <= HOLD_MAX:
        out.append(f"endplate hold {hold:g} s: keep it {HOLD_MIN:g}-{HOLD_MAX:g} s (end screens run 5-20 s)")
    if len(str(spec.get("teaser") or "")) > TEASER_MAX:
        out.append(f"endplate teaser over {TEASER_MAX} characters")
    says = "subscribe" in str(spec.get("line") or "").lower()
    if "ask" in spec and bool(spec["ask"]) != says:
        out.append("endplate `ask: true` needs the word subscribe in its line, and `ask: false` must leave it out")
    return out


def stopped_counter(spec: dict, dash) -> tuple[str | None, str | None]:
    """('DAY 49', '6 MAR 1960'): the counter the clock stopped on, from the dashboard unless given."""
    text, when = spec.get("counter"), spec.get("date")
    if text is None and dash is not None:
        last = [k for k in dash.keys if k.count is not None]
        if last:
            text = dashboard.counter_text(dash.counter, last[-1].count)
            when = when or next((k.date for k in reversed(dash.keys) if k.date), None)
    return text, when


# -- drawing ----------------------------------------------------------------------------------------

def _counter(d: ImageDraw.ImageDraw, k: float, lt: float, text: str, when: str | None) -> float:
    """The stopped counter, top left. Returns its bottom edge in layout px."""
    s = dashboard.Metrics(PANEL_SCALE * k * W / 1920)  # the dashboard's size on this canvas (0.94 at 1920 px)
    u = ease((lt - T_GOLD) / TURN)
    col = tuple(round(w + (g - w) * u) for w, g in zip(WHITE, GOLD))
    fc, fd, fs = _font(s.count_size, 900), _font(s.date_size, 700), _font(round(s.label_size * 0.9), 800)
    stop = "CLOCK STOPPED"
    tw = max(d.textlength(text, font=fc), d.textlength(when or "", font=fd), d.textlength(stop, font=fs))
    x0, y0 = COUNTER_XY[0] * k, COUNTER_XY[1] * k
    h = s.pad + s.count_size * 0.78 + (s.date_size * 1.25 if when else 0) + s.label_size * 1.3 + s.pad * 0.8
    w = s.bar + s.pad * 2 + tw
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], s.radius, fill=(*BACK, 178))
    d.rounded_rectangle([x0, y0, x0 + s.bar + s.radius, y0 + h], s.radius, fill=(*GOLD, 255))
    d.rectangle([x0 + s.bar, y0, x0 + s.bar + s.radius, y0 + h], fill=(*BACK, 178))
    x, y = x0 + s.bar + s.pad, y0 + s.pad
    d.text((x, y - fc.getbbox(text)[1]), text, font=fc, fill=(*col, 255), stroke_width=s.stroke, stroke_fill=(0, 0, 0, 255))
    y += s.count_size * 0.78
    if when:
        y += s.date_size * 0.3
        d.text((x, y - fd.getbbox(when)[1]), when, font=fd, fill=(*GOLD, 255))
        y += s.date_size * 0.95
    a = ease((lt - T_GOLD - TURN * 0.6) / 0.5)
    if a > 0:
        y += s.label_size * 0.35
        d.text((x, y - fs.getbbox(stop)[1]), stop, font=fs, fill=(*CREAM, round(230 * a)))
    return (y0 + h) / k


def _wrap(d, text: str, f, width: float) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if cur and d.textlength(trial, font=f) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + ([cur] if cur else [])


def card_layout(spec: dict, k: float = 1.0):
    """[(text, font, colour, y)] for the card's lines at canvas scale k, and the card's bottom in layout px."""
    probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    x0, y0, x1, _ = CARD_BOX
    pad = 26
    width = (x1 - x0 - 2 * pad - 10) * k
    rows = [(str(spec["header"]).upper(), _font(round(24 * k), 800), GOLD, 1.5),
            (str(spec["title"]), _font(round(52 * k), 900), WHITE, 1.15)]
    if spec.get("when"):
        rows.append((str(spec["when"]).upper(), _font(round(22 * k), 700), GOLD, 1.5))
    f_t = _font(round(26 * k), 500)
    rows += [(ln, f_t, CREAM, 1.3) for ln in _wrap(probe, str(spec["teaser"]), f_t, width)]
    out, y = [], y0 + pad
    for text, f, col, lh in rows:
        out.append((text, f, col, y))
        y += f.size / k * lh
    return out, y + pad * 0.6


def overlay(size: tuple[int, int], spec: dict, lt: float, counter: tuple[str | None, str | None]) -> Image.Image:
    """Everything the end plate draws over its painted frame, as a transparent RGBA layer of `size`."""
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    k = size[0] / W
    text, when = counter
    bottom = _counter(d, k, lt, text, when) if text else COUNTER_XY[1] + 40
    # the card
    a = ease((lt - T_CARD) / CARD_FADE)
    if a > 0:
        layer = Image.new("RGBA", size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        rows, yb = card_layout(spec, k)
        rise = 14 * (1 - a)
        x0, y0, x1, _ = CARD_BOX
        box = [x0 * k, (y0 + rise) * k, x1 * k, (min(yb, CARD_BOX[3]) + rise) * k]
        ld.rounded_rectangle(box, 14 * k, fill=(*BACK, 190))
        ld.rounded_rectangle([box[0], box[1], box[0] + 7 * k + 14 * k, box[3]], 14 * k, fill=(*GOLD, 255))
        ld.rectangle([round(box[0] + 7 * k), box[1], round(box[0] + 21 * k) + 2, box[3]], fill=(*BACK, 190))  # +2: no seam
        for t, f, col, y in rows:
            ld.text(((x0 + 36) * k, (y + rise) * k - f.getbbox(t)[1]), t, font=f, fill=(*col, 255))
        if a < 1:
            layer.putalpha(layer.getchannel("A").point(lambda v: round(v * a)))
        img.alpha_composite(layer)
    # the leader line, drawn in from the counter to the Subscribe circle
    u = ease((lt - T_LEADER) / LEADER_DRAW)
    if u > 0:
        (sx, sy), (ex, ey) = leader(bottom)
        px, py = sx + (ex - sx) * u, sy + (ey - sy) * u
        lw = max(2, round(3 * k))
        d.ellipse([(sx - 5) * k, (sy - 5) * k, (sx + 5) * k, (sy + 5) * k], fill=(*GOLD, 255))
        d.line([(sx * k, sy * k), (px * k, py * k)], fill=(*GOLD, 255), width=lw)
        if u >= 1:
            cx, cy, r = circle()
            ring = ease((lt - T_LEADER - LEADER_DRAW) / 0.4)
            d.ellipse([(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k], outline=(*GOLD, round(200 * ring)), width=lw)
    return img


def circle() -> tuple[float, float, float]:
    x0, y0, x1, y1 = SUBSCRIBE_BOX
    return (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2


def leader(counter_bottom: float) -> tuple[tuple[float, float], tuple[float, float]]:
    """Start (under the counter) and end (on the Subscribe circle's edge) of the leader line, layout px."""
    cx, cy, r = circle()
    sx, sy = COUNTER_XY[0] + 40, counter_bottom + 14
    ang = math.atan2(cy - sy, cx - sx)
    return (sx, sy), (cx - r * math.cos(ang), cy - r * math.sin(ang))
