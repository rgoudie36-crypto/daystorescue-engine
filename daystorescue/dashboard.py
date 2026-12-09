"""The survival dashboard: the channel's signature HUD. A running counter ("DAY 17", "HOUR 43") with the
date under it, and up to three resource gauges (WATER, FOOD, AIR, LIGHT, HEAT ...) as five pips each.

The same panel is drawn on 16:9 episodes (top left, where the day badge sat) and on 9:16 Shorts (top left
of the picture, just under the gold line). It is off unless a `dashboard:` block is given:

    dashboard:
      counter: DAY              # DAY or HOUR
      day1: 1972-10-13          # optional: the date of DAY 1, so each key's date is worked out, not typed
      gauges: [RATIONS, SHELTER]   # the order they are shown in; at most three, labels of eight letters or fewer
      keys:
      - at: 0                   # seconds (into the episode, or into the Short) ...
        day: 17                 # the counter value (`hour:` with counter HOUR)
        levels: {RATIONS: 0, SHELTER: 0.6}
        fact: Day 17 is 29 Oct [1]; the food on board ran out within about a week [10][3]
      - at: "pours into the plane"   # ... or words of the narration: the moment the voice reaches them
        levels: {SHELTER: 0.15}
        fact: An avalanche pours into the plane [1]

Rules the data has to keep (check() enforces them): every key carries a `fact`, the sourced reason for the
value it sets; gauges are qualitative levels 0-1 shown as five pips (rounded, so no figure looks more precise
than the record), clamped to 0-1, and a gauge shows only once a key gives it a level (`null` hides it again);
a key may set `date:` by hand, `about: true` for a day the record gives only roughly (the date line then reads
"ABOUT 3 MAR 1943"), or `hide: true` to take the panel off (the cold open, the aftermath).
Each key keeps everything earlier keys set. Nothing moves between keys: when the counter changes it pops
once (a brief scale and a gold flash), and a gauge that changes slides its pips and flashes its label.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable

from PIL import Image, ImageDraw, ImageFont

FONT = Path(__file__).parent / "fonts" / "InterTight-Variable.ttf"
UNITS = ("DAY", "HOUR")
MAX_GAUGES, LABEL_MAX, PIPS = 3, 8, 5
TICK = 0.5          # seconds of the counter's pop and a gauge's slide
FADE = 0.3          # seconds to fade the panel in when it appears after frame 0
GOLD = (250, 196, 46)
WHITE = (255, 255, 255)
CREAM = (242, 234, 216)
LOW = (214, 64, 52)     # pips at one in five or below turn red
BACK = (14, 11, 10)
MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()


# -- data ------------------------------------------------------------------------------------------

@dataclass
class Key:
    t: float
    count: int | None = None
    date: str | None = None
    levels: dict = field(default_factory=dict)  # name -> level (None hides the gauge)
    hide: bool = False
    about: bool = False


@dataclass
class Dash:
    counter: str
    gauges: list[str]
    keys: list[Key]


@dataclass
class State:
    visible: bool = False
    count: int | None = None
    date: str | None = None
    about: bool = False
    levels: dict = field(default_factory=dict)  # only gauges a key has set, in the `gauges:` order
    shown_at: float = float("-inf")             # when the panel last appeared
    count_at: float = float("-inf")             # when the counter last changed
    level_at: dict = field(default_factory=dict)  # name -> when it last changed
    prev_levels: dict = field(default_factory=dict)  # name -> level before that change


def clamp(v: Any) -> float:
    return min(1.0, max(0.0, float(v)))


def pips(level: float) -> int:
    """How many of the five pips a level fills: rounded, so 0.5 never reads as a measured half."""
    return int(math.floor(clamp(level) * PIPS + 0.5))


def date_for(day1: Any, n: int) -> str:
    """The date of DAY n when DAY 1 is `day1` (a date or YYYY-MM-DD), as '29 OCT 1972'."""
    d = day1 if isinstance(day1, date) else date.fromisoformat(str(day1))
    d = d + timedelta(days=int(n) - 1)
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def counter_text(unit: str, n: int) -> str:
    return f"{unit.upper()} {int(n)}"


def format_counter(unit: str, n: int, when: str | None = None) -> str:
    """The counter as one line of text: 'DAY 17 · 29 OCT 1972' (the panel sets the date on a second line)."""
    return counter_text(unit, n) + (f" · {when.upper()}" if when else "")


def check(spec: Any) -> list[str]:
    """Problems with a `dashboard:` block (empty when fine). Times given as words are checked when resolved."""
    if not isinstance(spec, dict):
        return ["dashboard is a mapping with counter, gauges and keys"]
    out = []
    unit = str(spec.get("counter", "DAY")).upper()
    if unit not in UNITS:
        out.append(f"dashboard counter is one of {UNITS}, not {spec.get('counter')!r}")
    gauges = spec.get("gauges") or []
    if not isinstance(gauges, list) or len(gauges) > MAX_GAUGES:
        out.append(f"dashboard gauges is a list of at most {MAX_GAUGES} names")
        gauges = []
    for g in gauges:
        if not isinstance(g, str) or not g.strip() or len(g) > LABEL_MAX or g != g.upper():
            out.append(f"gauge name {g!r}: capitals, 1-{LABEL_MAX} characters")
    if len(set(gauges)) != len(gauges):
        out.append("dashboard gauges repeat a name")
    if "day1" in spec:
        try:
            date_for(spec["day1"], 1)
        except (TypeError, ValueError):
            out.append(f"dashboard day1 is a date (YYYY-MM-DD), not {spec['day1']!r}")
        if unit != "DAY":
            out.append("dashboard day1 only works with counter DAY")
    keys = spec.get("keys")
    if not isinstance(keys, list) or not keys:
        return out + ["dashboard needs keys: a list of moments"]
    cname = unit.lower()
    for i, k in enumerate(keys):
        where = f"dashboard key {i + 1}"
        if not isinstance(k, dict):
            out.append(f"{where} is a mapping")
            continue
        at = k.get("at")
        if isinstance(at, bool) or not isinstance(at, (int, float, str)) or (isinstance(at, (int, float)) and at < 0) \
                or (isinstance(at, str) and not at.strip()):
            out.append(f"{where}: at is seconds (0 or more) or words of the narration")
        if not str(k.get("fact") or "").strip():
            out.append(f"{where}: needs a fact (the sourced reason for what it sets)")
        known = {"at", "fact", "date", "levels", "hide", "about", cname}
        extra = set(k) - known
        if extra:
            out.append(f"{where}: unknown {sorted(extra)} (counter {unit} takes {cname}:)")
        if "about" in k and (not isinstance(k["about"], bool) or cname not in k):
            out.append(f"{where}: about is true or false, on a key that sets the {cname}")
        if cname in k and (isinstance(k[cname], bool) or not isinstance(k[cname], int) or k[cname] < 0):
            out.append(f"{where}: {cname} is a whole number, 0 or more")
        levels = k.get("levels") or {}
        if not isinstance(levels, dict):
            out.append(f"{where}: levels maps gauge names to 0-1")
            continue
        for name, v in levels.items():
            if name not in gauges:
                out.append(f"{where}: gauge {name!r} is not in gauges {gauges}")
            if v is not None and (isinstance(v, bool) or not isinstance(v, (int, float))):
                out.append(f"{where}: level of {name} is a number 0-1 (or null to hide it)")
    return out


def build(spec: dict, resolve: Callable[[Any], float]) -> Dash:
    """A checked `dashboard:` block with every `at` turned into seconds by `resolve` (numbers pass through;
    words are looked up in the narration by the caller). Raises ValueError on any problem."""
    problems = check(spec)
    if problems:
        raise ValueError("; ".join(problems))
    unit = str(spec.get("counter", "DAY")).upper()
    cname = unit.lower()
    keys = []
    for k in spec["keys"]:
        n = k.get(cname)
        when = k.get("date")
        if when is None and n is not None and spec.get("day1") is not None:
            when = date_for(spec["day1"], n)
        keys.append(Key(float(resolve(k["at"])), n, str(when).upper() if when else None,
                        dict(k.get("levels") or {}), bool(k.get("hide", False)), bool(k.get("about", False))))
    keys.sort(key=lambda k: k.t)  # stable: keys at the same moment apply in the order written
    return Dash(unit, list(spec.get("gauges") or []), keys)


def seconds(at: Any) -> float:
    """resolve() for a block whose times are all numbers."""
    if isinstance(at, str):
        raise ValueError(f"dashboard time {at!r}: words need the narration to look them up")
    return float(at)


def state_at(dash: Dash, t: float) -> State:
    """Everything the keys up to `t` have set, and when each part last changed."""
    s = State()
    for k in dash.keys:
        if k.t > t + 1e-9:
            break
        if k.hide:
            s.visible = False
            continue
        if not s.visible:
            s.visible, s.shown_at = True, k.t
        if k.count is not None:
            if k.count != s.count and s.count is not None:
                s.count_at = k.t
            s.count, s.about = k.count, k.about
        if k.date is not None:
            s.date = k.date
        for name, v in k.levels.items():
            new = None if v is None else clamp(v)
            old = s.levels.get(name)
            if new is None:
                s.levels.pop(name, None)
                continue
            if old is not None and pips(old) != pips(new):
                s.level_at[name], s.prev_levels[name] = k.t, old
            s.levels[name] = new
    s.levels = {g: s.levels[g] for g in dash.gauges if g in s.levels}
    if s.count is None and not s.levels:
        s.visible = False
    return s


# -- drawing ---------------------------------------------------------------------------------------

@lru_cache(maxsize=64)
def _font(size: int, weight: int) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONT), max(1, int(round(size))))
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def _ease(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


class Metrics:
    """Sizes of the panel at a scale (1.0 = the 9:16 Short, in 1080-wide frame pixels)."""

    def __init__(self, scale: float):
        s = self.s = scale
        self.pad, self.bar, self.radius = round(20 * s), max(2, round(7 * s)), round(14 * s)
        self.count_size, self.date_size, self.label_size = round(66 * s), round(27 * s), round(25 * s)
        self.row, self.pip_w, self.pip_h, self.pip_gap = round(38 * s), round(25 * s), round(15 * s), round(6 * s)
        self.stroke = max(1, round(2 * s))


def _text_w(text: str, f) -> float:
    return ImageDraw.Draw(Image.new("L", (1, 1))).textlength(text, font=f)


def date_line(st: State) -> str | None:
    """The line under the counter: the date, with ABOUT for a rough day."""
    if st.about:
        return f"ABOUT {st.date}" if st.date else "ABOUT"
    return st.date


def size(dash: Dash, st: State, scale: float) -> tuple[int, int]:
    """(width, height) of the panel for this state, in pixels."""
    m = Metrics(scale)
    widths, h = [], m.pad
    if st.count is not None:
        widths.append(_text_w(counter_text(dash.counter, st.count), _font(m.count_size, 900)))
        h += round(m.count_size * 0.78)
    if date_line(st):
        widths.append(_text_w(date_line(st), _font(m.date_size, 700)))
        h += round(m.date_size * 1.25)
    if st.levels:
        lab = _font(m.label_size, 800)
        label_w = max(_text_w(g, lab) for g in dash.gauges)
        widths.append(label_w + round(12 * m.s) + PIPS * m.pip_w + (PIPS - 1) * m.pip_gap)
        h += round(14 * m.s) + m.row * len(st.levels)
    h += round(m.pad * 0.8)
    return round(m.bar + m.pad + max(widths or [0]) + m.pad), h


def max_size(dash: Dash, scale: float) -> tuple[int, int]:
    """The largest the panel gets over the whole timeline (placement is tested against this)."""
    w = h = 0
    for k in dash.keys:
        st = state_at(dash, k.t)
        if st.visible:
            a, b = size(dash, st, scale)
            w, h = max(w, a), max(h, b)
    return w, h


def panel(dash: Dash, t: float, scale: float) -> Image.Image | None:
    """The panel at time t as an RGBA image (None when nothing shows). Its top-left corner is the anchor."""
    st = state_at(dash, t)
    if not st.visible:
        return None
    m = Metrics(scale)
    w, h = size(dash, st, scale)
    margin = round(m.count_size * 0.3)  # room for the counter's pop to grow past the panel edge
    img = Image.new("RGBA", (w + margin, h + margin), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w - 1, h - 1], m.radius, fill=(*BACK, 178))
    d.rounded_rectangle([0, 0, m.bar + m.radius, h - 1], m.radius, fill=(*GOLD, 255))
    d.rectangle([m.bar, 0, m.bar + m.radius, h - 1], fill=(*BACK, 178))
    x, y = m.bar + m.pad, m.pad
    if st.count is not None:
        text = counter_text(dash.counter, st.count)
        u = (t - st.count_at) / TICK
        f = _font(m.count_size, 900)
        top = f.getbbox(text)[1]
        if 0 <= u < 1:  # the tick: a brief pop and a gold flash that settles back to white
            k = 1 + 0.16 * math.sin(math.pi * u)
            col = tuple(round(g + (c - g) * _ease(u)) for g, c in zip(GOLD, WHITE))
            fb = _font(m.count_size * k, 900)
            tb = fb.getbbox(text)
            cy = y + round(m.count_size * 0.39)  # scale about the text's middle-left
            d.text((x, cy - (tb[1] + tb[3]) / 2), text, font=fb, fill=(*col, 255),
                   stroke_width=m.stroke, stroke_fill=(0, 0, 0, 255))
        else:
            d.text((x, y - top), text, font=f, fill=(*WHITE, 255), stroke_width=m.stroke, stroke_fill=(0, 0, 0, 255))
        y += round(m.count_size * 0.78)
    if date_line(st):
        y += round(m.date_size * 0.3)
        f = _font(m.date_size, 700)
        d.text((x, y - f.getbbox(date_line(st))[1]), date_line(st), font=f, fill=(*GOLD, 255))
        y += round(m.date_size * 0.95)
    if st.levels:
        y += round(14 * m.s)
        lab = _font(m.label_size, 800)
        px0 = x + max(_text_w(g, lab) for g in dash.gauges) + round(12 * m.s)
        for name, level in st.levels.items():
            u = (t - st.level_at.get(name, float("-inf"))) / TICK
            moving = 0 <= u < 1
            before = pips(st.prev_levels.get(name, level)) if moving else pips(level)
            after = pips(level)
            col = tuple(round(g + (c - g) * _ease(u)) for g, c in zip(GOLD, WHITE)) if moving else WHITE
            d.text((x, y + (m.pip_h - m.label_size) / 2 - lab.getbbox(name)[1] + m.label_size * 0.12), name,
                   font=lab, fill=(*col, 235))
            for i in range(PIPS):
                fill_new = 1.0 if i < after else 0.0
                fill_old = 1.0 if i < before else 0.0
                a = fill_old + (fill_new - fill_old) * _ease(u) if moving else fill_new
                bx = px0 + i * (m.pip_w + m.pip_gap)
                box = [bx, y, bx + m.pip_w, y + m.pip_h]
                # an empty gauge reads as "ran out", not "no data": its empty pips go red
                e = (_ease(u) if moving else 1.0) if after == 0 else 0.0
                bg = tuple(round(w + (r - w) * e) for w, r in zip((255, 255, 255), LOW))
                d.rounded_rectangle(box, m.pip_h // 3, fill=(*bg, round(38 + 52 * e)),
                                    outline=(*bg, round(110 + 145 * e)), width=max(1, round(1.5 * m.s)))
                if a > 0.01:
                    pc = LOW if after <= 1 else CREAM
                    d.rounded_rectangle(box, m.pip_h // 3, fill=(*pc, round(255 * a)))
            y += m.row
    alpha = 1.0
    if st.shown_at > 0 and t - st.shown_at < FADE:  # appearing after frame 0 fades in; at frame 0 it is just there
        alpha = _ease((t - st.shown_at) / FADE)
    if alpha < 1:
        img.putalpha(img.getchannel("A").point(lambda v: round(v * alpha)))
    return img


def draw_on(img: Image.Image, dash: Dash, t: float, xy: tuple[int, int], scale: float) -> None:
    """Composite the panel onto `img` (RGBA) with its top-left corner at `xy` (pixels)."""
    p = panel(dash, t, scale)
    if p is not None:
        img.alpha_composite(p, (int(xy[0]), int(xy[1])))


# -- resolving words of the narration to times ----------------------------------------------------

def word_time(spans: list[tuple[float, float, str]], words: str) -> float:
    """When the narration reaches `words`: the first span (start, end, text) whose text contains them
    (case and punctuation ignored), timed by the characters before them, as the captions are."""
    def norm(s: str) -> str:
        return " ".join("".join(c.lower() if c.isalnum() else " " for c in s).split())
    want = norm(words)
    for a, b, text in spans:
        n = norm(text)
        i = n.find(want)
        if want and i >= 0:
            return a + (b - a) * (i / max(1, len(n)))
    raise ValueError(f"dashboard time {words!r}: not found in the narration")
