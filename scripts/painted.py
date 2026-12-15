"""Painted-style episodes: script + shot list -> episode YAML for the engine (docs/style-painted.md).

    python scripts/painted.py plan    episodes/ep06-ralston-script.md [--lines 0-6] [--voiced]
    python scripts/painted.py prompts episodes/ep06-shots.yaml          # full prompts, one JSON per line
    python scripts/painted.py build   episodes/ep06-shots.yaml [--out episodes/ep06-ralston.yaml] [--voiced]

The script is markdown: narration lines start with "> " under "## N. Chapter — DAY n" headings (the cold
open has no day). Citation tags like [CNN] or [AP-R] are stripped.

The shot list is YAML: episode settings plus one entry per painted frame:

    script: episodes/ep06-ralston-script.md
    lines: [0, 6]                 # optional inclusive range of narration lines to build
    title: ...                    # and voice, music, lead, gap: copied into the episode
    chapters: {0: "Six days"}     # optional chapter-name overrides, by first line index
    dashboard: {...}              # optional survival dashboard, copied into the episode as is (docs/style-painted.md)
    endplate: {...}               # optional NEXT CLOCK end plate, copied as is (daystorescue/endplate.py)
    pauses:                       # optional silent shots after a line (the decision point's options on screen)
    - {after: 48, hold: 7, frames: [{plate: ep09/056_path, title: "A OR B?", label: "...", label2: "..."}]}
    frames:
    - line: 0                     # narration line index (0-based, in script order)
      plate: ep06/01_aerial       # plates/<plate>.jpg
      beat: establishing          # establishing | environment | hands | behind | silhouette | map | title
      prompt: "..."               # the scene; the shared style suffix is appended by `prompts`
      camera: pan_right           # optional: a move name (daystorescue.render.CAMERA_MOVES) or a dict
      particles: [dust]           # optional: names from PARTICLES or prop dicts; default from `setting`
      setting: canyon             # optional: picks default particles (SETTINGS)
      label: "BLUE JOHN CANYON"   # optional fact label (bottom left); `label2` stacks a second one above
      title: "127 HOURS"          # optional title card (the frame is dimmed behind it)
      day_sub: "SATURDAY 26 APRIL 2003"   # optional line under the day badge for this line's shot
      day: 4                      # optional: this line's day badge, when a chapter spans several days
      transition: dissolve        # dissolve (default) | cut (hard beats) | time (a time jump: slow fade)
      weight: 1                   # share of the line's time (default equal)
    - line: 7                     # a source card: real source as typography (daystorescue/cards.py)
      plate: ep08/002_surface_far # optional: darkened (dim 0.4) and softened (blur 3) behind it; else a dark desk
      card: {source: Reuters, date: 2 Jun 2013, title: "...", quote: "...", kind: News report}
    - line: 8                     # a real map from Natural Earth (daystorescue/maps.py); no plate, no prompt
      map: {center: [4.6, 6.2], zoom_km: 800, pins: [{at: [4.4, 5.6], label: JASCON-4}], route: [...], distance: km}

Every line becomes one shot; its frames are shown in turn at fractions of the shot, so they follow the
real voice timing at render. Frame lengths are checked against the 3-6 s rule with the loader's timing
(silent word-count timing by default; --voiced uses the voice cache, synthesising missing lines).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Channel narrator from episode 6 on (docs/voice.md). Kokoro stays the engine default for old episodes.
NARRATOR = {"engine": "elevenlabs", "voice_id": "VMCgCMbBs53ElBxVD4VB", "model": "eleven_multilingual_v2",
            "stability": 0.5, "similarity": 0.75, "style": 0.0, "speed": 1.0}

STYLE_SUFFIX = ("Cinematic digital painting, graphic-novel documentary style, painterly brushwork, dramatic lighting, "
                "naturalistic colour like a realistic matte painting, muted earthy palette, "
                "not cartoon, no purple tints, "
                "full-bleed widescreen frame, no text, no letters, no logos, no borders, no watermark.")
BEAT_SUFFIX = {  # policy reminders added to the prompt by beat type
    "behind": "Seen from behind, face not visible.",
    "silhouette": "Pure dark silhouette, no facial features.",
    "hands": "Only hands in frame, no face, correct number of fingers.",
    "establishing": "Wide shot; any people are tiny and far away.",
    "environment": "No people.",
    "map": "Top-down painted terrain like an old relief map, no labels, no text.",
}
BEATS = {  # default camera move and transition per beat type
    "establishing": {"camera": "slow_push"},
    "environment": {"camera": "push_in"},
    "hands": {"camera": "slow_push"},
    "behind": {"camera": "push_in"},
    "silhouette": {"camera": "tilt_up"},
    "map": {"camera": "hold"},
    "title": {"camera": "hold"},
}
PARTICLES = {
    "dust": {"type": "motes", "n": 40, "alpha": 120},
    "motes": {"type": "motes", "n": 60, "alpha": 150, "size": 1.2},
    "haze": {"type": "haze", "alpha": 30},
    "snow": {"type": "snowfall", "n": 90, "wind": 20, "alpha": 170},
    "blizzard": {"type": "snowfall", "n": 320, "wind": 260, "alpha": 220, "size": 1.3},
    "rain": {"type": "rain", "n": 160, "slant": 0.2, "alpha": 100},
    "flicker": {"type": "flicker", "strength": 0.1},
    "firelight": {"type": "flicker", "strength": 0.18, "speed": 1.6},
}
SETTINGS = {"canyon": ["dust"], "desert": ["haze", "dust"], "night": [], "snow": ["snow"], "storm": ["rain", "flicker"],
            "fire": ["firelight"], "interior": [], "map": []}
TRANSITIONS = {"dissolve": 0.5, "cut": 0.0, "time": 1.2}
GOLD = [246, 190, 46]
NOTE = {"type": "note", "text": "Dramatized illustrations", "start": 0.4, "end": 6.5}
FRAME_MIN, FRAME_MAX, FRAME_TARGET = 3.0, 6.0, 4.5


# -- script ----------------------------------------------------------------------------------------

CITE = re.compile(r"\s*\[[A-Za-z0-9][A-Za-z0-9 .\-]*\]")
HEADING = re.compile(r"^##\s+(\d+)\.\s+(.*)$")
DAY = re.compile(r"\bDAYS?\s+(\d+)")
DAY_WORD = re.compile(r"\bday\s+(one|two|three|four|five|six|seven|eight|nine|ten)\b", re.I)
WORDS = {w: i for i, w in enumerate("one two three four five six seven eight nine ten".split(), 1)}


def parse_script(text: str) -> tuple[list[str], dict[int, dict]]:
    """(narration lines, {first line index: {"name", "day"}}) from script markdown, up to "## Sources"."""
    text = text.split("\n## Sources")[0]
    lines: list[str] = []
    chapters: dict[int, dict] = {}
    for raw in text.splitlines():
        m = HEADING.match(raw.strip())
        if m:
            head = re.sub(r"\s*\([^)]*\)\s*$", "", m.group(2)).strip()  # drop the "(0:40–2:30)" timing
            dm, dw = DAY.search(head), DAY_WORD.search(head)
            day = int(dm.group(1)) if dm else (WORDS[dw.group(1).lower()] if dw else None)  # "## 7. Day five"
            name = re.split(r"\s+[—–-]\s+DAYS?\b", head)[0].strip()
            chapters[len(lines)] = {"name": name, "day": day}
        elif raw.startswith("> "):
            line = CITE.sub("", raw[2:]).strip()
            if line:
                lines.append(line)
    return lines, chapters


def chapter_of(i: int, chapters: dict[int, dict]) -> dict | None:
    cur = None
    for start in sorted(chapters):
        if i >= start:
            cur = chapters[start]
    return cur


# -- timing ----------------------------------------------------------------------------------------

def frames_for(duration: float, lo: float = FRAME_MIN, hi: float = FRAME_MAX, target: float = FRAME_TARGET) -> int:
    """How many frames a shot of `duration` seconds needs so each shows for lo..hi seconds (near target)."""
    n = max(1, round(duration / target))
    while duration / n > hi:
        n += 1
    while n > 1 and duration / n < lo:
        n -= 1
    return n


def split(duration: float, n: int, weights: list[float] | None = None) -> list[float]:
    """Frame start fractions (0..1) for n frames sharing a shot by weight."""
    w = weights or [1.0] * n
    tot = sum(w)
    out, acc = [], 0.0
    for x in w:
        out.append(round(acc / tot, 4))
        acc += x
    return out


def shot_durations(lines: list[str], voice: dict, lead: float, gap: float, voiced: bool = False) -> list[float]:
    """Each line's shot length (picture start to next picture start) from the engine's own loader."""
    from daystorescue.episode import load

    doc = {"voice": voice, "lead": lead, "gap": gap, "shots": [{"line": ln} for ln in lines]}
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "timing.yaml"
        p.write_text(yaml.safe_dump(doc, allow_unicode=True))
        ep = load(p, ROOT / "cache" / "voice", ROOT / "models", silent=not voiced)
    return [s.end - s.start for s in ep.shots]


# -- building --------------------------------------------------------------------------------------

def full_prompt(fr: dict) -> str:
    parts = [fr["prompt"].strip().rstrip(".") + "."]
    if fr.get("beat") in BEAT_SUFFIX:
        parts.append(BEAT_SUFFIX[fr["beat"]])
    parts.append(STYLE_SUFFIX)
    return " ".join(parts)


def particles_for(fr: dict) -> list[dict]:
    names = fr.get("particles")
    if names is None:
        names = SETTINGS.get(fr.get("setting", ""), [])
    out = []
    for p in names:
        d = dict(PARTICLES[p]) if isinstance(p, str) else dict(p)
        d["front"] = True
        out.append(d)
    return out


def camera_for(fr: dict) -> dict:
    default = "slow_push" if fr.get("map") or fr.get("card") else BEATS.get(fr.get("beat", ""), {}).get("camera", "slow_push")
    cam = fr.get("camera", default)
    return {"move": cam} if isinstance(cam, str) else dict(cam)


def _label(text, y):
    return {"type": "label", "text": text, "x": 70, "y": y, "size": 30, "fade": 0.6, "start": 0.3}


def frame_spec(fr: dict, start: float) -> dict:
    spec = {"from": start, "camera": camera_for(fr)}
    if fr.get("plate"):
        spec["plate"] = fr["plate"]
    if fr.get("map"):
        spec["map"] = dict(fr["map"])
    if fr.get("card"):
        spec["card"] = dict(fr["card"])
        if fr.get("plate"):  # the plate steps back behind the evidence
            spec["dim"], spec["blur"] = fr.get("dim", 0.4), fr.get("blur", 3)
    tr = fr.get("transition", "dissolve")
    spec["fade"] = TRANSITIONS[tr] if isinstance(tr, str) else float(tr)
    props = particles_for(fr)
    t0 = spec["fade"]  # text waits for the dissolve, so it never sits over the outgoing picture
    if fr.get("label"):
        props.append(_label(fr["label"], 612) | {"start": max(0.3, t0)} | ({"color": list(GOLD)} if fr.get("label_gold", True) else {}))
    if fr.get("label2"):
        props.append(_label(fr["label2"], 556) | {"start": max(0.9, t0 + 0.6)})
    if fr.get("title"):
        spec["dim"] = fr.get("dim", 0.45)
        props.append({"type": "title", "text": fr["title"], "y": fr.get("title_y", 270), "size": fr.get("title_size", 96),
                      "fade": 0.6, "start": t0 + 0.2})
        if fr.get("subtitle"):
            props.append({"type": "title", "text": fr["subtitle"], "y": fr.get("title_y", 270) + 130, "size": 36,
                          "color": list(GOLD), "fade": 0.8, "start": t0 + 0.8})
    elif fr.get("dim") is not None and not fr.get("card"):
        spec["dim"] = fr["dim"]
    if props:
        spec["props"] = props
    return spec


def build(shotlist: dict, script_text: str, durations: list[float] | None = None) -> tuple[dict, list[str]]:
    """(episode document, warnings). `durations` are shot lengths per built line, for the 3-6 s check."""
    lines, chapters = parse_script(script_text)
    lo, hi = shotlist.get("lines", [0, len(lines) - 1])
    hi = min(hi, len(lines) - 1)
    by_line: dict[int, list[dict]] = {}
    for fr in shotlist["frames"]:
        by_line.setdefault(int(fr["line"]), []).append(fr)
    names = {int(k): v for k, v in (shotlist.get("chapters") or {}).items()}
    pauses: dict[int, list[dict]] = {}
    for pz in shotlist.get("pauses") or []:
        if not lo <= int(pz["after"]) <= hi or not pz.get("frames") or float(pz.get("hold", 0)) <= 0:
            raise ValueError(f"pause after line {pz.get('after')}: needs a line in range, hold > 0 and frames")
        pauses.setdefault(int(pz["after"]), []).append(pz)
    warnings: list[str] = []
    shots = []
    for k, i in enumerate(range(lo, hi + 1)):
        frs = by_line.get(i)
        if not frs:
            raise ValueError(f"line {i} has no frames in the shot list: {lines[i][:60]!r}")
        starts = split(1.0, len(frs), [float(f.get("weight", 1.0)) for f in frs])
        shot: dict = {"line": lines[i]}
        if i in chapters:
            shot["chapter"] = names.get(i, chapters[i]["name"])
        ch = chapter_of(i, chapters)
        days = [int(f["day"]) for f in frs if f.get("day")]  # a line can override its chapter's day
        if days or (ch and ch.get("day")):
            shot["day"] = days[0] if days else ch["day"]
            subs = [f["day_sub"] for f in frs if f.get("day_sub")]
            if subs:
                shot["day_sub"] = subs[0]
        shot["frames"] = [frame_spec(f, s) for f, s in zip(frs, starts)]
        if k == 0:
            shot["props"] = [dict(NOTE)]
        if durations:
            d = durations[k]
            ends = starts[1:] + [1.0]
            for n, (s0, s1) in enumerate(zip(starts, ends)):
                fd = (s1 - s0) * d
                if not FRAME_MIN - 0.5 <= fd <= FRAME_MAX + 0.5:
                    warnings.append(f"line {i} frame {n + 1}: {fd:.1f} s (aim for {FRAME_MIN:.0f}-{FRAME_MAX:.0f} s; "
                                    f"{frames_for(d)} frames fit this line)")
        shots.append(shot)
        for pz in pauses.get(i, []):  # a silent hold after the line: no narration, frames shown in turn
            pfrs = pz["frames"]
            pstarts = split(1.0, len(pfrs), [float(f.get("weight", 1.0)) for f in pfrs])
            shots.append({"hold": float(pz["hold"]), "frames": [frame_spec(f, s) for f, s in zip(pfrs, pstarts)]})
    doc = {"title": shotlist.get("title", "Untitled"), "style": "painted",
           "voice": shotlist.get("voice", NARRATOR),
           "music": shotlist.get("music", {"generate": "ambient", "gain": 0.1}),
           "lead": shotlist.get("lead", 0.6), "gap": shotlist.get("gap", 0.6), "shots": shots}
    if shotlist.get("end_card"):
        doc["shots"].append(shotlist["end_card"])
    if shotlist.get("dashboard") is not None:
        doc["dashboard"] = shotlist["dashboard"]
    if shotlist.get("endplate") is not None:  # the NEXT CLOCK end plate (daystorescue/endplate.py)
        doc["endplate"] = shotlist["endplate"]
    return doc, warnings


def check_policy(shotlist: dict) -> list[str]:
    """Shot-list checks a script can make: no actors or crowds, no faces asked for, prompts within limits."""
    problems = []
    from daystorescue import cards

    pause_frames = [f for pz in shotlist.get("pauses") or [] for f in pz.get("frames") or []]
    for n, fr in enumerate(shotlist["frames"] + pause_frames, 1):
        if not (fr.get("plate") or fr.get("map") or fr.get("card")):
            problems.append(f"frame {n}: needs a plate, a map or a card")
        if fr.get("card"):
            problems += [f"frame {n}: {c}" for c in cards.check(**fr["card"])]
        if fr.get("map") and not fr["map"].get("center"):
            problems.append(f"frame {n}: map needs a center [lat, lon]")
        if not fr.get("prompt"):
            continue
        p = fr.get("prompt", "").lower()
        for bad in ("portrait", "close-up of his face", "close-up of her face", "facial expression", "looking at the camera"):
            if bad in p:
                problems.append(f"frame {n}: prompt asks for a face ({bad!r})")
        if "actors" in fr or "crowds" in fr or "crowd" in fr:
            problems.append(f"frame {n}: painted frames carry no stick-figure actors or crowds")
        if fr.get("beat") and fr["beat"] not in BEATS:
            problems.append(f"frame {n}: unknown beat {fr['beat']!r}")
        if len(full_prompt(fr)) > 1000:
            problems.append(f"frame {n}: prompt over 1000 characters")
    return problems


def _range(s: str | None, n: int) -> tuple[int, int]:
    if not s:
        return 0, n - 1
    a, _, b = s.partition("-")
    return int(a), int(b or a)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="painted-style episode builder")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan", help="frames needed per line")
    p.add_argument("script", type=Path)
    p.add_argument("--lines")
    p.add_argument("--voiced", action="store_true")
    q = sub.add_parser("prompts", help="print full prompts for a shot list")
    q.add_argument("shotlist", type=Path)
    b = sub.add_parser("build", help="write the episode YAML")
    b.add_argument("shotlist", type=Path)
    b.add_argument("--out", type=Path)
    b.add_argument("--voiced", action="store_true")
    a = ap.parse_args(argv)

    if a.cmd == "plan":
        lines, chapters = parse_script(a.script.read_text())
        lo, hi = _range(a.lines, len(lines))
        sel = lines[lo:hi + 1]
        durs = shot_durations(sel, NARRATOR, 0.6, 0.6, a.voiced)
        total, nframes = 0.0, 0
        for i, (ln, d) in enumerate(zip(sel, durs), lo):
            n = frames_for(d)
            ch = chapters.get(i)
            if ch:
                print(f"\n## {ch['name']}" + (f" (DAY {ch['day']})" if ch["day"] else ""))
            print(f"{i:4d}  {total:6.1f}s  {d:5.1f}s  {n} frame{'s' if n > 1 else ' '}  {ln[:70]}")
            total += d
            nframes += n
        print(f"\n{len(sel)} lines, {total:.0f} s, {nframes} frames ({nframes / max(total, 1) * 60:.1f} per minute, "
              f"~${nframes * 0.04:.2f} at $0.04 per image)")
        return 0

    sl = yaml.safe_load(a.shotlist.read_text())
    if a.cmd == "prompts":
        for fr in sl["frames"]:
            if not fr.get("prompt"):  # maps and cards are drawn, not generated
                continue
            print(json.dumps({"plate": fr["plate"], "prompt": full_prompt(fr)}, ensure_ascii=False))
        return 0

    problems = check_policy(sl)
    for pr in problems:
        print("POLICY:", pr)
    if any(f.get("map") for f in sl["frames"]):
        from daystorescue import maps
        if not maps.have_data():
            print("MAPS: no Natural Earth data in cache/maps; run `make maps` before rendering")
    script_text = (ROOT / sl["script"]).read_text()
    lines, _ = parse_script(script_text)
    lo, hi = sl.get("lines", [0, len(lines) - 1])
    doc, _ = build(sl, script_text)
    durs = shot_durations([s["line"] for s in doc["shots"] if s.get("line")], doc["voice"], doc["lead"], doc["gap"], a.voiced)
    if doc.get("endplate", {}).get("line"):  # voice the end plate's line too, so the cache (and the voice pack) has it
        shot_durations([doc["endplate"]["line"]], doc["voice"], doc["lead"], doc["gap"], a.voiced)
    doc, warnings = build(sl, script_text, durs)
    for w in warnings:
        print("TIMING:", w)
    if sl.get("dashboard") is not None:
        from daystorescue import dashboard
        for pr in dashboard.check(sl["dashboard"], dashboard.strict_for((a.out or a.shotlist).stem)):
            print("DASHBOARD:", pr)
            problems.append(pr)
    if sl.get("endplate") is not None:
        from daystorescue import endplate
        for pr in endplate.check(sl["endplate"]):
            print("ENDPLATE:", pr)
            problems.append(pr)
    every = sl["frames"] + [f for pz in sl.get("pauses") or [] for f in pz["frames"]]
    if isinstance(sl.get("endplate"), dict) and sl["endplate"].get("plate"):
        every = every + [{"plate": sl["endplate"]["plate"]}]
    missing = sorted({f["plate"] for f in every if f.get("plate") and not (ROOT / "plates" / f"{f['plate']}.jpg").exists()})
    for m in missing:
        print("MISSING PLATE:", m)
    out = a.out or ROOT / "episodes" / f"{a.shotlist.stem.replace('-shots', '')}.yaml"
    head = (f"# Generated by scripts/painted.py from {a.shotlist.name} (lines {lo}-{hi}); edit the shot list, not this file.\n"
            f"# Painted style: docs/style-painted.md.\n")
    out.write_text(head + yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=200))
    n = sum(len(s.get("frames", [])) for s in doc["shots"])
    print(f"{len(doc['shots'])} shots, {n} frames, {sum(durs):.1f} s ({'voiced' if a.voiced else 'silent'} timing) -> {out}")
    return 1 if problems or missing else 0


if __name__ == "__main__":
    sys.exit(main())
