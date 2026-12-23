"""Publish the queue in publish/queue.yaml to YouTube. See docs/publisher.md.

    python scripts/publish.py --dry-run      # print the plan; no API calls, no renders
    python scripts/publish.py                # needs YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN

Each run:
1. `update` items not done yet: retitle / re-describe already-public videos (videos.list + videos.update).
2. Uploads (`episode` and `short` items): the pending ones that are due within the look-ahead window
   and whose parent episode is already on YouTube, earliest publish time first. The run renders ONE
   episode (the stem of the first such item) and uploads every pending item cut from it: the
   episode itself (re-encoded at CRF 20) and its Shorts (cut with scripts/shorts.py). Other episodes
   wait for the next run. Future publish times go up private with publishAt; a past one goes public
   now (an episode) or takes the next free daily Short slot (a Short).
3. `playlist` items: create the playlist when missing and add the listed videos that exist.

A `short` or `episode` item may carry `replaces: <video id>`, the id state.json holds for it. The
old video is touched only if it is on this channel, private and scheduled more than an hour ahead;
anything else (a public video, another channel, a time too close) is logged as an error and the old
video is left alone. A Short is re-cut, the old one deleted and the new cut uploaded. An episode is
re-rendered and its new video uploaded FIRST; the old one is deleted after, so the slot is never empty
(a delete that cannot happen yet is retried on later runs). Either way the new video keeps the
title, time and playlist, gets its thumbnail, captions and playlist steps again, and the old id is
kept under `replaced` in state.json.

State lives in publish/state.json (queue id -> video id, status, steps). It is written after every
step, so a crash never uploads the same queue id twice; before each upload the channel's recent
uploads are also checked for an identical title (a crash between upload and state write).
Quota: the run stops before an item whose estimated cost would pass the run's budget.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import yt_api  # noqa: E402
from daystorescue import dashboard  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "publish" / "queue.yaml"
STATE = ROOT / "publish" / "state.json"
REF_SRT = ROOT / "publish" / "srt"
OUT = ROOT / "out"
KINDS = ("update", "episode", "short", "playlist")
SOURCE_MAX = 70  # a Short's source line (scripts/shorts.py SOURCE_MAX)
TITLE_MAX = 100
DESCRIPTION_MAX_BYTES = 5000
TAGS_MAX_CHARS = 500
SHORT_DESCRIPTION = ("From our full day-by-day episode on @DayCountFiles. Every fact is sourced; "
                     "the sources are in the full episode's description.")
DEFAULTS = {
    "budget_units": 5000,   # of the 10,000-unit daily pool; leaves room for manual work and analytics
    "max_uploads": 12,      # of the 100-a-day videos.insert bucket
    "lookahead_days": 21,   # upload items at most this far ahead of their publish time
    "slot_hour_utc": 17,    # the daily Short slot, used when a Short's own time has passed
    "schedule_margin_minutes": 30,  # a publish time closer than this is treated as past
    "shorts_end_note": False,  # a "FULL VIDEO" badge over a Short's last 3 s; an item's end_note wins
}
# Estimated cost of each item, in pool units, for the budget check before it starts.
ITEM_COST = {"update": 51, "episode": 1 + 50 + 400 + 52, "short": 1 + 52, "playlist": 2}
REPLACE_COST = 1 + 1 + 50  # channels.list, videos.list and videos.delete before the new upload
REPLACE_MARGIN = timedelta(hours=1)  # never replace a video that publishes sooner than this
REPLACEABLE = ("episode", "short")  # kinds that may name `replaces: <video id>`
NOT_FOUND = "it is not on YouTube or not visible to this account"
FAILED_STEP_RETRIES = 3


class QueueError(ValueError):
    pass


# -- the queue ---------------------------------------------------------------------------------


def parse_time(value: Any) -> datetime:
    if isinstance(value, datetime):
        t = value
    else:
        t = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise QueueError(f"publish_at {value!r} needs a time zone (use ...Z for UTC)")
    return t.astimezone(UTC)


def iso(t: datetime) -> str:
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def section(path: Path, name: str) -> str:
    """The text of the `## <name>` section of an upload-text file: what sits between its first
    pair of `---` lines when it has them, else the section's lines up to the next heading."""
    lines = path.read_text().splitlines()
    start = next((i for i, l in enumerate(lines) if l.startswith("## ") and l[3:].strip().lower().startswith(name.lower())), None)
    if start is None:
        raise QueueError(f"{path.name}: no '## {name}' section")
    body = []
    for line in lines[start + 1:]:
        if line.startswith("## "):
            break
        body.append(line)
    marks = [i for i, l in enumerate(body) if l.strip() == "---"]
    if len(marks) >= 2:
        body = body[marks[0] + 1: marks[1]]
    return "\n".join(body).strip()


def _text(value: Any, base: Path) -> str:
    if value is None:
        return ""
    if isinstance(value, dict):
        return section(base / value["path"], value.get("section", "Description"))
    return str(value).strip()


def _tags(value: Any, base: Path) -> list[str]:
    if value is None:
        return []
    if isinstance(value, dict):
        value = section(base / value["path"], value.get("section", "Tags"))
    if isinstance(value, str):
        value = value.replace("\n", ",").split(",")
    return [t.strip() for t in value if str(t).strip()]


@dataclass
class Item:
    id: str
    kind: str
    raw: dict

    def __getattr__(self, name: str) -> Any:  # item.title, item.publish_at, ...
        try:
            return self.raw[name]
        except KeyError:
            raise AttributeError(name) from None

    def get(self, name: str, default: Any = None) -> Any:
        return self.raw.get(name, default)

    @property
    def stem(self) -> str | None:
        y = self.raw.get("yaml")
        return Path(y).stem if y else None


@dataclass
class Queue:
    settings: dict
    items: list[Item]

    def by_id(self, qid: str) -> Item | None:
        return next((i for i in self.items if i.id == qid), None)

    def parent(self, item: Item) -> Item:
        return self.by_id(item.raw["parent"])  # validated to exist

    def stem_of(self, item: Item) -> str:
        return (self.parent(item) if item.kind == "short" else item).stem


def load_queue(path: Path = QUEUE, base: Path = ROOT) -> Queue:
    data = yaml.safe_load(path.read_text()) or {}
    settings = {**DEFAULTS, **(data.get("settings") or {})}
    defaults = data.get("defaults") or {}
    items: list[Item] = []
    seen: set[str] = set()
    for n, raw in enumerate(data.get("items") or []):
        qid, kind = str(raw.get("id", "")), raw.get("kind")
        if not qid:
            raise QueueError(f"item {n}: no id")
        if qid in seen:
            raise QueueError(f"{qid}: duplicate id")
        if kind not in KINDS:
            raise QueueError(f"{qid}: kind must be one of {KINDS}, not {kind!r}")
        seen.add(qid)
        raw = {**(defaults if kind in ("episode", "short") else {}), **raw}
        items.append(Item(qid, kind, raw))
    q = Queue(settings, items)
    for item in items:
        _resolve(q, item, base)
    validate(q)
    return q


def _resolve(q: Queue, item: Item, base: Path) -> None:
    r = item.raw
    if item.kind in ("episode", "short", "update"):
        if "description" in r:
            r["description"] = _text(r["description"], base)
        if "tags" in r:
            r["tags"] = _tags(r["tags"], base)
    if "publish_at" in r:
        r["publish_at"] = parse_time(r["publish_at"])
    if item.kind == "short":
        r["segments"] = parse_segments(str(r["segments"]))


def short_description(q: Queue, item: Item, parent_video: str | None) -> str:
    parent = q.parent(item)
    text = item.get("description") or SHORT_DESCRIPTION
    text += f"\n\nFull episode: {parent.title}"
    if parent_video:
        text += f"\nhttps://youtu.be/{parent_video}"
    return text


def parse_segments(text: str) -> list[tuple[float, float]]:
    out = []
    for part in text.split(","):
        a, b = (float(x) for x in part.strip().split("-"))
        if b <= a:
            raise QueueError(f"segment {part!r} ends before it starts")
        out.append((a, b))
    return out


def validate(q: Queue) -> None:
    if not isinstance(q.settings.get("shorts_end_note"), bool):
        raise QueueError("settings: shorts_end_note is true or false")
    titles: dict[str, str] = {}
    for item in q.items:
        r, qid = item.raw, item.id
        need = {"update": ["video_id"], "episode": ["yaml", "title", "publish_at"],
                "short": ["parent", "segments", "hook", "title", "publish_at"],
                "playlist": ["title", "videos"]}[item.kind]
        for key in need:
            if key not in r:
                raise QueueError(f"{qid}: missing {key}")
        if item.kind == "short":
            parent = q.by_id(r["parent"])
            if parent is None or parent.kind not in ("episode", "update") or not parent.stem:
                raise QueueError(f"{qid}: parent {r['parent']!r} must be an episode or update item with a yaml")
            if parent.kind == "episode" and r["publish_at"] <= parent.raw["publish_at"]:
                raise QueueError(f"{qid}: publishes before its parent episode {parent.id} is public")
            if not 0 <= float(r.get("crop_x", 0.5)) <= 1:
                raise QueueError(f"{qid}: crop_x must be between 0 and 1")
        if "end_note" in r and (item.kind != "short" or not isinstance(r["end_note"], bool)):
            raise QueueError(f"{qid}: end_note is true or false, on a short item")
        if "end_pointer" in r:
            if item.kind != "short" or not isinstance(r["end_pointer"], bool):
                raise QueueError(f"{qid}: end_pointer is true or false, on a short item")
            if r["end_pointer"] and r.get("end_note") is True:
                raise QueueError(f"{qid}: end_pointer and end_note share the end slot: set one")
        if "dashboard" in r:
            if item.kind != "short":
                raise QueueError(f"{qid}: dashboard goes on a short item")
            # a Short of episode 9 or later takes only sourced or "est." gauge values, as its episode does
            problems = dashboard.check(r["dashboard"], strict=dashboard.strict_for(r.get("parent")))
            if problems:
                raise QueueError(f"{qid}: " + "; ".join(problems))
        if "source" in r and (item.kind != "short" or not isinstance(r["source"], str)
                              or not 0 < len(r["source"].strip()) <= SOURCE_MAX):
            raise QueueError(f"{qid}: source is a line of 1-{SOURCE_MAX} characters, on a short item")
        for key, ok in (("pictures", r"\w+"), ("accent", "gold|cream")):
            if key in r and (item.kind != "short" or not re.fullmatch(ok, str(r[key]))):
                raise QueueError(f"{qid}: {key} goes on a short item (see scripts/shorts.py --{key})")
        if "pictures" in r and not (ROOT / "daystorescue" / f"heat_{r['pictures']}.py").exists():
            raise QueueError(f"{qid}: no daystorescue/heat_{r['pictures']}.py")
        if "replaces" in r and (item.kind not in REPLACEABLE or not re.fullmatch(r"[\w-]{11}", str(r["replaces"]))):
            raise QueueError(f"{qid}: replaces takes the 11-character video id of an episode or Short already up")
        if item.kind == "playlist":
            if r.get("privacy", "public") not in ("public", "unlisted", "private"):
                raise QueueError(f"{qid}: privacy must be public, unlisted or private")
            for ref in r["videos"]:
                if q.by_id(str(ref)) is None and not re.fullmatch(r"[\w-]{11}", str(ref)):
                    raise QueueError(f"{qid}: {ref!r} is neither a queue id nor a video id")
        if "title" in r and item.kind != "playlist":
            t = str(r["title"])
            if not t or len(t) > TITLE_MAX or "<" in t or ">" in t:
                raise QueueError(f"{qid}: a title is 1-{TITLE_MAX} characters, no < or >")
            if item.kind in ("episode", "short"):
                if t in titles:  # the duplicate check after a crash matches on titles
                    raise QueueError(f"{qid}: same title as {titles[t]}")
                titles[t] = qid
        d = r.get("description")
        if d is not None and item.kind != "playlist":
            if len(d.encode()) > DESCRIPTION_MAX_BYTES or "<" in d or ">" in d:
                raise QueueError(f"{qid}: description over {DESCRIPTION_MAX_BYTES} bytes or has < >")
        if sum(len(t) + 1 for t in r.get("tags") or []) > TAGS_MAX_CHARS:
            raise QueueError(f"{qid}: tags over {TAGS_MAX_CHARS} characters")
        for key in ("thumbnail", "yaml"):
            if r.get(key) and not (ROOT / r[key]).exists():
                raise QueueError(f"{qid}: {r[key]} not found")


# -- state -------------------------------------------------------------------------------------


def load_state(path: Path = STATE) -> dict:
    if path.exists():
        return json.loads(path.read_text() or "{}")
    return {"items": {}}


def save_state(state: dict, path: Path = STATE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n")


def merge_states(ours: dict, theirs: dict) -> tuple[dict, list[str]]:
    """Fold this run's state (ours) into the state already on main (theirs).

    Two runs can overlap (a scheduled run that GitHub starts late next to a manual one), so the
    save step can meet a newer state.json on main. Items only one side knows are kept. For an item
    both know, ours wins field by field, steps are united with "done" winning, and if both sides
    uploaded the item under different video ids, main's id is kept (it is the one later runs and
    Shorts already point at) and the other id is returned as a warning: a duplicate to delete.
    """
    merged = {"items": {k: dict(v) for k, v in theirs.get("items", {}).items()}}
    warnings = []
    for qid, mine in ours.get("items", {}).items():
        base = merged["items"].get(qid)
        if base is None:
            merged["items"][qid] = dict(mine)
            continue
        # a replacement: the side that has already retired the other side's video id is newer
        if base.get("video_id") in _replaced_ids(mine):
            merged["items"][qid] = dict(mine)
            continue
        if mine.get("video_id") in _replaced_ids(base) or (
                not mine.get("video_id") and _replaced_ids(base) - _replaced_ids(mine)):
            continue
        entry = {**base, **mine}
        steps = dict(base.get("steps", {}))
        for step, val in mine.get("steps", {}).items():
            if steps.get(step) != "done":
                steps[step] = val
        if steps:
            entry["steps"] = steps
        old, new = base.get("video_id"), mine.get("video_id")
        if old and new and old != new:
            entry = {**mine, **base, "steps": steps} if steps else {**mine, **base}
            warnings.append(f"{qid} was uploaded twice: kept {old}, duplicate {new}")
        merged["items"][qid] = entry
    return merged, warnings


def _replaced_ids(entry: dict) -> set[str]:
    return {r.get("video_id") for r in entry.get("replaced", []) if r.get("video_id")}


def replacement_due(item: Item, state: dict, now: datetime | None = None) -> str | None:
    """The old video id this episode or Short should replace now, or None: the item names it in
    `replaces`, state.json still holds it, no earlier run refused it, and (given `now`) it publishes
    more than REPLACE_MARGIN from now. Past that, the old video stays and the item counts as done."""
    old = item.get("replaces")
    if item.kind not in REPLACEABLE or not old:
        return None
    entry = state["items"].get(item.id, {})
    if entry.get("video_id") != old or (entry.get("replace_skipped") or {}).get("replaces") == old:
        return None
    if now is not None:
        when = min(item.raw["publish_at"], parse_time(entry.get("publish_at") or item.raw["publish_at"]))
        if when <= now + REPLACE_MARGIN:
            return None
    return old


def pending_deletes(entry: dict) -> list[dict]:
    """Old videos of a replaced episode whose new video is up but which are not deleted yet."""
    return [r for r in entry.get("replaced", []) if r.get("delete_pending")]


def video_id(q: Queue, state: dict, ref: str) -> str | None:
    """The YouTube id behind a queue id (or a raw video id)."""
    item = q.by_id(ref)
    if item is None:
        return ref
    if item.kind == "update":
        return item.raw["video_id"]
    return state["items"].get(ref, {}).get("video_id")


def uploaded(state: dict, qid: str) -> bool:
    return bool(state["items"].get(qid, {}).get("video_id"))


def steps_left(item: Item, entry: dict) -> list[str]:
    """Follow-up steps an uploaded item still needs."""
    want = []
    if item.get("thumbnail"):
        want.append("thumbnail")
    if item.kind == "episode" and item.get("captions", True):
        want.append("captions")
    if item.get("playlist"):
        want.append("playlist")
    steps = entry.get("steps", {})
    return [s for s in want if steps.get(s) != "done"
            and not (isinstance(steps.get(s), dict) and steps[s].get("attempts", 0) >= FAILED_STEP_RETRIES)]


def is_done(item: Item, state: dict, now: datetime | None = None) -> bool:
    entry = state["items"].get(item.id, {})
    if replacement_due(item, state, now):
        return False
    if item.kind == "update":
        return entry.get("status") == "updated"
    if item.kind == "playlist":
        return entry.get("status") == "complete"
    return bool(entry.get("video_id")) and not steps_left(item, entry)


# -- scheduling --------------------------------------------------------------------------------


def parent_public_at(q: Queue, state: dict, item: Item) -> datetime | None:
    """When the Short's parent is (or will be) public; None while the parent is not on YouTube."""
    parent = q.parent(item)
    if parent.kind == "update":
        return datetime.min.replace(tzinfo=UTC)
    entry = state["items"].get(parent.id, {})
    if not entry.get("video_id"):
        return None
    return parse_time(entry.get("publish_at") or parent.raw["publish_at"])


def taken_short_days(q: Queue, state: dict, exclude: str) -> set:
    days = set()
    for it in q.items:
        if it.kind != "short" or it.id == exclude:
            continue
        entry = state["items"].get(it.id, {})
        t = entry.get("publish_at") if entry.get("video_id") else None
        days.add(parse_time(t or it.raw["publish_at"]).date())
    return days


def effective_time(q: Queue, state: dict, item: Item, now: datetime) -> tuple[datetime | None, str]:
    """(publishAt, note): publishAt None means public now."""
    s = q.settings
    margin = timedelta(minutes=s["schedule_margin_minutes"])
    want = item.raw["publish_at"]
    floor = now + margin
    if item.kind == "short":
        pub = parent_public_at(q, state, item)
        if pub is not None and pub >= want:  # the parent went up late: follow it
            floor = max(floor, pub + timedelta(minutes=1))
    if want >= floor:
        return want, "scheduled"
    if item.kind == "episode":
        return None, "late: public now"
    taken = taken_short_days(q, state, item.id)
    day = floor.date()
    while True:
        slot = datetime(day.year, day.month, day.day, s["slot_hour_utc"], tzinfo=UTC)
        if slot >= floor and day not in taken:
            return slot, f"late: moved to the next free Short slot {iso(slot)}"
        day += timedelta(days=1)


def pending_uploads(q: Queue, state: dict, now: datetime) -> list[Item]:
    horizon = now + timedelta(days=q.settings["lookahead_days"])
    items = [i for i in q.items if i.kind in ("episode", "short") and not is_done(i, state, now)
             and i.raw["publish_at"] <= horizon]
    order = {"episode": 0, "short": 1}
    return sorted(items, key=lambda i: (i.raw["publish_at"], order[i.kind], i.id))


def eligible(q: Queue, state: dict, item: Item) -> bool:
    return item.kind == "episode" or parent_public_at(q, state, item) is not None


def plan(q: Queue, state: dict, now: datetime) -> dict:
    """What this run would do, without calling anything: the updates, the follow-up steps of
    videos already up, the one episode to render and the items cut from it, what waits, and the
    playlists."""
    updates = [i for i in q.items if i.kind == "update" and not is_done(i, state)]
    pend = pending_uploads(q, state, now)
    replacing = {i.id: replacement_due(i, state, now) for i in pend if replacement_due(i, state, now)}
    followups = [i for i in pend if uploaded(state, i.id) and i.id not in replacing]
    stem, batch, waiting = None, [], []
    for item in (i for i in pend if not uploaded(state, i.id) or i.id in replacing):
        # a Short may follow its parent episode when both are cut from this run's render
        ok = eligible(q, state, item) or (item.kind == "short" and q.parent(item) in batch)
        if stem is None and ok:
            stem = q.stem_of(item)
        if ok and q.stem_of(item) == stem:
            batch.append(item)
        else:
            waiting.append(item)
    playlists = [i for i in q.items if i.kind == "playlist" and not is_done(i, state)]
    cleanups = [i for i in q.items if i not in batch and pending_deletes(state["items"].get(i.id, {}))]
    return {"updates": updates, "followups": followups, "stem": stem, "batch": batch,
            "waiting": waiting, "playlists": playlists, "replacing": replacing, "cleanups": cleanups}


def estimate(p: dict) -> tuple[int, int]:
    units = 2  # channels.list + playlistItems.list for the duplicate check
    units += sum(ITEM_COST[i.kind] for i in p["updates"] + p["batch"] + p["followups"] + p["playlists"])
    units += 1 if p["batch"] else 0  # playlists.list
    units += REPLACE_COST * sum(1 for i in p["batch"] if i.id in p.get("replacing", {}))
    units += REPLACE_COST * len(p.get("cleanups", []))
    inserts = sum(1 for i in p["batch"])
    return units, inserts


def print_plan(q: Queue, state: dict, p: dict, now: datetime) -> None:
    print(f"Publish plan at {iso(now)} (budget {q.settings['budget_units']} units, "
          f"{q.settings['max_uploads']} uploads)")
    print(f"\nUpdates ({len(p['updates'])}):")
    for i in p["updates"]:
        fields = [k for k in ("title", "description", "tags", "made_for_kids") if k in i.raw]
        print(f"  {i.id}: video {i.video_id} -> {', '.join(fields)}" + (f": {i.title!r}" if "title" in i.raw else ""))
    if p.get("cleanups"):
        print("\nOld videos to delete, their replacements already up: "
              + ", ".join(f"{i.id} ({', '.join(r['video_id'] for r in pending_deletes(state['items'][i.id]))})"
                          for i in p["cleanups"]))
    if p["followups"]:
        print(f"\nFollow-up steps for videos already up: "
              + ", ".join(f"{i.id} ({', '.join(steps_left(i, state['items'][i.id]))})" for i in p["followups"]))
    print(f"\nRender this run: {p['stem'] or 'nothing'}")
    print(f"Uploads this run ({len(p['batch'])}):")
    for i in p["batch"]:
        when, note = effective_time(q, state, i, now)
        what = f"private, publishAt {iso(when)}" if when else "public now"
        extra = f" [{note}]" if note != "scheduled" else ""
        if i.id in p["replacing"]:
            extra += f" [replaces {p['replacing'][i.id]}]"
        print(f"  {i.id} ({i.kind}): {i.title!r} -> {what}{extra}")
    print(f"Waiting for a later run ({len(p['waiting'])}):")
    for i in p["waiting"]:
        extra = f" [replaces {p['replacing'][i.id]}]" if i.id in p["replacing"] else ""
        print(f"  {iso(i.raw['publish_at'])}  {i.id} ({i.kind}, {q.stem_of(i)}): {i.title!r}{extra}")
    later = [i for i in q.items if i.kind in ("episode", "short") and not is_done(i, state, now)
             and i not in p["batch"] + p["waiting"] + p["followups"]]
    if later:
        print(f"Beyond the {q.settings['lookahead_days']}-day look-ahead ({len(later)}): "
              + ", ".join(i.id for i in later))
    print(f"\nPlaylists ({len(p['playlists'])}):")
    for i in p["playlists"]:
        print(f"  {i.title!r}: " + ", ".join(str(v) for v in i.videos))
    units, inserts = estimate(p)
    print(f"\nEstimated quota: {units} units of the 10,000-unit pool, {inserts} videos.insert "
          f"of the 100-a-day bucket")
    stale = [i.id for i in q.items if i.get("replaces") and not replacement_due(i, state, now)
             and state["items"].get(i.id, {}).get("video_id") == i.get("replaces")]
    if stale:
        print(f"Replacements not made (published within {REPLACE_MARGIN} or refused; the old video "
              f"stays): {', '.join(stale)}")
    done = [i.id for i in q.items if is_done(i, state, now)]
    print(f"Already done ({len(done)}): {', '.join(done) or 'none'}")


# -- rendering ---------------------------------------------------------------------------------


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True, cwd=ROOT)


def render(stem: str, yaml_path: str) -> None:
    mp4, srt = OUT / f"{stem}.mp4", OUT / f"{stem}.srt"
    if mp4.exists() and srt.exists() and mp4.stat().st_mtime > (ROOT / yaml_path).stat().st_mtime:
        print(f"Reusing {mp4.relative_to(ROOT)}")
        return
    run([sys.executable, "-m", "daystorescue", "render", yaml_path])


def encode_episode(stem: str, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(OUT / f"{stem}.mp4"),
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(dst)])


def read_cues(path: Path) -> list[tuple[float, float, str]]:
    def ts(s: str) -> float:
        h, m, rest = s.strip().replace(",", ".").split(":")
        return int(h) * 3600 + int(m) * 60 + float(rest)
    out = []
    for block in path.read_text().strip().split("\n\n"):
        lines = block.strip().split("\n")
        if len(lines) >= 3 and "-->" in lines[1]:
            a, b = lines[1].split("-->")
            out.append((ts(a), ts(b), " ".join(lines[2:]).strip()))
    return out


def remap(segments: list[tuple[float, float]], ref: list, new: list) -> list[tuple[float, float]]:
    """Move segment times picked on the reference render onto a fresh render whose timing may
    differ slightly: each time keeps its offset from the cue it falls in (or follows), matched by
    position and text. Raises QueueError when the cues around a time do not match."""
    if ref == new:
        return segments

    def move(t: float) -> float:
        k = max((i for i, c in enumerate(ref) if c[0] <= t + 1e-6), default=None)
        if k is None:
            return t
        if k >= len(new) or new[k][2] != ref[k][2]:
            raise QueueError(f"the fresh render's subtitles differ from the reference near {t:.2f}s")
        return round(new[k][0] + (t - ref[k][0]), 3)

    return [(move(a), move(b)) for a, b in segments]


def wants_end_note(q: Queue, item: Item) -> bool:
    """Whether the Short gets the "FULL VIDEO" end note: its own end_note, else the queue's
    shorts_end_note setting (off by default until Related video links can be set). Never with
    `end_pointer: true`, which takes the same slot."""
    if wants_end_pointer(item):
        return False
    return bool(item.get("end_note", q.settings.get("shorts_end_note", False)))


def wants_end_pointer(item: Item) -> bool:
    """Whether the Short ends on the subscribe pointer instead of the end note (experiment 17)."""
    return item.get("end_pointer") is True


def cut_short(q: Queue, item: Item, dst: Path) -> None:
    stem = q.stem_of(item)
    segs = item.raw["segments"]
    ref = REF_SRT / f"{stem}.srt"
    if ref.exists():
        segs = remap(segs, read_cues(ref), read_cues(OUT / f"{stem}.srt"))
    text = ",".join(f"{a:.3f}-{b:.3f}" for a, b in segs)
    dst.parent.mkdir(parents=True, exist_ok=True)
    run([sys.executable, "scripts/shorts.py", stem, text, item.hook, str(dst), str(item.get("crop_x", 0.5)),
         *(["--end-note"] if wants_end_note(q, item) else []),
         *(["--end-pointer"] if wants_end_pointer(item) else []), *short_options(item)])


def short_options(item: Item) -> list[str]:
    """shorts.py options for a Short's optional survival dashboard, source line, own pictures and accent colour
    (none when absent)."""
    out = []
    if item.get("dashboard"):
        out += ["--dashboard", json.dumps(item.raw["dashboard"], default=str)]
    if item.get("source"):
        out += ["--source", str(item.raw["source"]).strip()]
    for key in ("pictures", "accent"):
        if item.get(key):
            out += [f"--{key}", str(item.raw[key])]
    return out


# -- the run -----------------------------------------------------------------------------------


def metadata(q: Queue, state: dict, item: Item, when: datetime | None) -> dict:
    if item.kind == "short":
        description = short_description(q, item, video_id(q, state, item.raw["parent"]))
        tags = item.get("tags") or q.parent(item).get("tags") or []
    else:
        description, tags = item.get("description", ""), item.get("tags") or []
    status: dict[str, Any] = {
        "privacyStatus": "private" if when else "public",
        "selfDeclaredMadeForKids": bool(item.get("made_for_kids", False)),
        "containsSyntheticMedia": bool(item.get("contains_synthetic_media", False)),
    }
    if when:
        status["publishAt"] = iso(when)
    return {"snippet": {"title": item.title, "description": description, "tags": tags,
                        "categoryId": str(item.get("category", 27)),
                        "defaultLanguage": item.get("default_language", "en"),
                        "defaultAudioLanguage": item.get("default_language", "en")},
            "status": status}


class Publisher:
    def __init__(self, q: Queue, state: dict, yt: yt_api.YouTube, now: datetime,
                 state_path: Path = STATE, media: Any = None, clock: Any = None) -> None:
        self.q, self.state, self.yt, self.now = q, state, yt, now
        self.clock = clock or (lambda: self.now)  # the time now; a render can take an hour
        self._channel: str | None = None
        self.state_path = state_path
        self.media = media or Media(q)
        self._recent: dict[str, str] | None = None
        self._playlists: dict[str, str] | None = None
        self._members: dict[str, list[str]] = {}
        self.warnings: list[str] = []

    def entry(self, qid: str) -> dict:
        return self.state["items"].setdefault(qid, {})

    def save(self) -> None:
        save_state(self.state, self.state_path)

    def warn(self, text: str) -> None:
        self.warnings.append(text)
        print(f"::warning::{text}", flush=True)

    def afford(self, item: Item) -> bool:
        replacing = bool(replacement_due(item, self.state, self.now))
        new = item.kind in ("episode", "short") and (not uploaded(self.state, item.id) or replacing)
        ok = self.yt.budget.can(ITEM_COST[item.kind] + (REPLACE_COST if replacing else 0), 1 if new else 0)
        if not ok:
            print(f"::notice::Quota budget reached before {item.id}; the next run continues.")
        return ok

    # updates

    def do_update(self, item: Item) -> None:
        v = self.yt.video(item.video_id)
        snippet = {k: v["snippet"][k] for k in ("title", "description", "tags", "categoryId",
                                                 "defaultLanguage", "defaultAudioLanguage")
                   if k in v["snippet"]}
        for key in ("title", "description", "tags"):
            if key in item.raw:
                snippet[key] = item.raw[key]
        if "category" in item.raw:
            snippet["categoryId"] = str(item.raw["category"])
        snippet.setdefault("categoryId", "27")
        status = {k: v["status"][k] for k in ("privacyStatus", "embeddable", "license",
                                               "publicStatsViewable", "publishAt",
                                               "selfDeclaredMadeForKids", "containsSyntheticMedia")
                  if k in v["status"]}
        if "made_for_kids" in item.raw:
            status["selfDeclaredMadeForKids"] = bool(item.raw["made_for_kids"])
        if "contains_synthetic_media" in item.raw:
            status["containsSyntheticMedia"] = bool(item.raw["contains_synthetic_media"])
        self.yt.update_video({"id": item.video_id, "snippet": snippet, "status": status})
        self.entry(item.id).update({"status": "updated", "video_id": item.video_id, "at": iso(self.now)})
        self.save()
        print(f"Updated {item.video_id}: {snippet['title']!r}")

    # uploads

    def recent_titles(self) -> dict[str, list[str]]:
        if self._recent is None:
            self._recent = {}
            for r in self.yt.recent_uploads():
                self._recent.setdefault(r["title"], []).append(r["video_id"])
        return self._recent

    # replacing a scheduled Short

    def channel_id(self) -> str:
        if self._channel is None:
            self._channel = self.yt.my_channel()["id"]
        return self._channel

    def refuse(self, item: Item, old: str, reason: str) -> bool:
        print(f"::error::{item.id}: not replacing {old}: {reason}. The old video is left as it is.", flush=True)
        self.entry(item.id)["replace_skipped"] = {"replaces": old, "reason": reason[:200], "at": iso(self.clock())}
        self.save()
        return False

    def vet(self, old: str, scheduled: bool = True) -> tuple[str | None, str | None]:
        """(why the old video must not be deleted, or None; its publishAt). It must be on this channel
        and private, and (with `scheduled`) have a publishAt more than REPLACE_MARGIN away. Raises
        YouTubeError when it cannot be read just now (try again next run)."""
        try:
            v = self.yt.video(old)
        except yt_api.QuotaExceeded:
            raise
        except yt_api.YouTubeError as err:
            if err.status == 404:
                return NOT_FOUND, None
            raise
        snippet, status = v.get("snippet", {}), v.get("status", {})
        publish_at = status.get("publishAt")
        if snippet.get("channelId") != self.channel_id():
            return "it is not on this channel", publish_at
        if status.get("privacyStatus") != "private":
            return f"it is {status.get('privacyStatus')!r}, not private", publish_at
        if scheduled and not publish_at:
            return "it has no scheduled publish time", publish_at
        if scheduled and parse_time(publish_at) <= self.clock() + REPLACE_MARGIN:
            return f"it publishes at {publish_at}, within {REPLACE_MARGIN}", publish_at
        return None, publish_at

    def vetted(self, item: Item, old: str) -> str | None | bool:
        """vet() for a replacement about to start: its publishAt when the old video may go, False
        (after recording the refusal, or when it cannot be read now) when it may not."""
        try:
            reason, publish_at = self.vet(old)
        except yt_api.QuotaExceeded:
            raise
        except yt_api.YouTubeError as err:
            print(f"::error::{item.id}: could not read {old} ({err}); trying again next run", flush=True)
            return False
        if reason:
            return self.refuse(item, old, reason)
        return publish_at

    def retire(self, item: Item, old: str) -> bool:
        """Delete the old video of a Short being replaced, only if it is ours, private and scheduled
        more than REPLACE_MARGIN ahead. Records it under `replaced` before anything else happens."""
        publish_at = self.vetted(item, old)
        if publish_at is False:
            return False
        self.yt.delete_video(old)
        e = self.entry(item.id)
        e.setdefault("replaced", []).append({"video_id": old, "publish_at": e.get("publish_at") or publish_at,
                                             "deleted_at": iso(self.clock())})
        for key in ("video_id", "steps", "warning"):
            e.pop(key, None)
        e["status"] = "replacing"
        self.save()
        print(f"Deleted {old} (private, scheduled {publish_at}) to replace {item.id}", flush=True)
        return True

    def replace_episode(self, item: Item, old: str) -> bool:
        """Swap a scheduled episode for a new render. The new video goes up first and the old one is
        deleted after it (finish_replacements), so the slot is never empty. True once the new video
        is recorded in state.json."""
        if not replacement_due(item, self.state, self.clock()):
            self.warn(f"{item.id}: publishes within {REPLACE_MARGIN} now; kept {old}, not replaced")
            return False
        e = self.entry(item.id)
        when, note = effective_time(self.q, self.state, item, self.now)
        gone = _replaced_ids(e) | {old}
        # a crash between the upload and the state write: the new video is on the channel already
        existing = next((v for v in self.recent_titles().get(item.title, []) if v not in gone), None)
        got = None
        if existing:
            if self.vetted(item, old) is False:
                return False
            new, status = existing, "adopted"
            self.warn(f"{item.id}: a second video titled {item.title!r} is already on the channel "
                      f"({existing}); recorded it as the replacement of {old}")
        else:
            path = self.media.file_for(item)  # the long encode comes before anything on YouTube changes
            try:
                if self.vetted(item, old) is False:  # checked after the encode, against the clock
                    return False
                meta = metadata(self.q, self.state, item, when)
                print(f"Uploading {item.id} ({path.stat().st_size / 1e6:.0f} MB) to replace {old}: "
                      f"{item.title!r}, {meta['status']['privacyStatus']} {meta['status'].get('publishAt', '')} "
                      f"{note}", flush=True)
                video = self.yt.upload(path, meta)
            finally:
                self.media.done(item)
            new, status, got = video["id"], "uploaded", (video.get("status", {}), meta)
        e.setdefault("replaced", []).append({"video_id": old, "publish_at": e.get("publish_at") or iso(when or self.now),
                                             "replaced_by": new, "delete_pending": True})
        e.update({"video_id": new, "status": status, "at": iso(self.now), "publish_at": iso(when or self.now),
                  "steps": {}})
        e.pop("warning", None)
        if got and (got[0].get("privacyStatus") != got[1]["status"]["privacyStatus"]
                    or (when and not got[0].get("publishAt"))):
            e["warning"] = "locked_private"
            self.warn(f"{item.id}: YouTube kept {new} private (an unaudited API project's "
                      "uploads stay private; see docs/publisher.md)")
        self.save()
        if self._recent is not None and new not in self._recent.get(item.title, []):
            self._recent.setdefault(item.title, []).insert(0, new)
        print(f"Uploaded {item.id}: https://youtu.be/{new} (replaces {old})", flush=True)
        linked = [i.id for i in self.q.items if i.kind == "short" and i.raw.get("parent") == item.id
                  and uploaded(self.state, i.id)]
        if linked:
            self.warn(f"{item.id}: Shorts already up link to the old episode {old} in their description: "
                      f"{', '.join(linked)}; update them (see docs/publisher.md)")
        self.finish_replacements(item)
        return True

    def finish_replacements(self, item: Item) -> None:
        """Delete the old videos of a replaced episode whose new video is already up: only one on this
        channel that is still private. One that cannot be read now is tried again on the next run; a
        public one or another channel's is never deleted (logged as an error, both stay up)."""
        e = self.entry(item.id)
        if pending_deletes(e) and e.get("warning") == "locked_private":
            # the new upload has no publish time, so the old one is the only video that will go public
            print(f"::error::{item.id}: the new video {e.get('video_id')} is not scheduled; keeping the old one. "
                  "Delete one of the two in YouTube Studio: if both are scheduled, both go public.", flush=True)
            return
        for r in pending_deletes(e):
            old = r["video_id"]
            try:
                reason, _ = self.vet(old, scheduled=False)
            except yt_api.QuotaExceeded:
                raise
            except yt_api.YouTubeError as err:
                print(f"::error::{item.id}: could not read the old video {old} ({err}); "
                      "trying the delete again next run", flush=True)
                continue
            r.pop("delete_pending")
            if reason == NOT_FOUND:
                r["deleted_at"] = iso(self.clock())
                r["note"] = "already gone"
            elif reason:
                r["delete_skipped"] = reason[:200]
                print(f"::error::{item.id}: not deleting the old video {old}: {reason}. Both videos are on the "
                      f"channel; delete one in YouTube Studio.", flush=True)
            else:
                self.yt.delete_video(old)
                r["deleted_at"] = iso(self.clock())
                for have in self._members.values():  # deleting a video takes it out of every playlist
                    if old in have:
                        have.remove(old)
                print(f"Deleted {old}, replaced by {e.get('video_id')} ({item.id})", flush=True)
            self.save()

    def do_upload(self, item: Item) -> None:
        e = self.entry(item.id)
        path = None
        old = replacement_due(item, self.state, self.now)
        if old and item.kind == "episode":
            if self.replace_episode(item, old):
                self.follow_up(item)
            return
        if old:
            if not replacement_due(item, self.state, self.clock()):
                self.warn(f"{item.id}: publishes within {REPLACE_MARGIN} now; kept {old}, not replaced")
                return
            path = self.media.file_for(item)  # cut the new Short before touching the old one
            if not self.retire(item, old):
                self.media.done(item)
                return
        if not e.get("video_id"):
            when, note = effective_time(self.q, self.state, item, self.now)
            meta = metadata(self.q, self.state, item, when)
            gone = _replaced_ids(e)
            existing = next((v for v in self.recent_titles().get(item.title, []) if v not in gone), None)
            if existing:
                e.update({"video_id": existing, "status": "adopted", "at": iso(self.now),
                          "publish_at": iso(when or self.now)})
                self.save()
                self.warn(f"{item.id}: a video titled {item.title!r} is already on the channel "
                          f"({existing}); recorded it instead of uploading again")
            else:
                path = path or self.media.file_for(item)
                print(f"Uploading {item.id} ({path.stat().st_size / 1e6:.0f} MB): {item.title!r}, "
                      f"{meta['status']['privacyStatus']} {meta['status'].get('publishAt', '')} {note}", flush=True)
                video = self.yt.upload(path, meta)
                vid = video["id"]
                e.update({"video_id": vid, "status": "uploaded", "at": iso(self.now),
                          "publish_at": iso(when or self.now), "steps": {}})
                got = video.get("status", {})
                if got.get("privacyStatus") != meta["status"]["privacyStatus"] or (when and not got.get("publishAt")):
                    e["warning"] = "locked_private"
                    self.warn(f"{item.id}: YouTube kept {vid} private (an unaudited API project's "
                              "uploads stay private; see docs/publisher.md)")
                self.save()
                if self._recent is not None:
                    self._recent.setdefault(item.title, []).insert(0, vid)
                print(f"Uploaded {item.id}: https://youtu.be/{vid}")
                self.media.done(item)
        self.follow_up(item)

    def follow_up(self, item: Item) -> None:
        e = self.entry(item.id)
        steps = e.setdefault("steps", {})
        for step in steps_left(item, e):
            try:
                if step == "thumbnail":
                    self.yt.set_thumbnail(e["video_id"], ROOT / item.thumbnail)
                elif step == "captions":
                    srt = OUT / f"{self.q.stem_of(item)}.srt"
                    if not srt.exists():
                        srt = REF_SRT / f"{self.q.stem_of(item)}.srt"
                    if not srt.exists():
                        raise yt_api.YouTubeError("no .srt for this episode")
                    self.yt.insert_captions(e["video_id"], srt)
                elif step == "playlist":
                    self.add_to_playlist(item.playlist, e["video_id"],
                                         self.playlist_position(item.playlist, e["video_id"]) if e.get("replaced") else None)
                steps[step] = "done"
            except yt_api.QuotaExceeded:
                raise
            except yt_api.YouTubeError as err:
                prev = steps.get(step) if isinstance(steps.get(step), dict) else {}
                steps[step] = {"error": str(err)[:200], "attempts": prev.get("attempts", 0) + 1}
                self.warn(f"{item.id}: {step} failed ({err}); the video is up, carrying on")
            self.save()

    # playlists

    def playlist_id(self, title: str, create: bool = True) -> str | None:
        if self._playlists is None:
            self._playlists = {p["snippet"]["title"]: p["id"] for p in self.yt.playlists()}
        if title not in self._playlists and create:
            spec = next((i for i in self.q.items if i.kind == "playlist" and i.title == title), None)
            p = self.yt.create_playlist(title, (spec.get("description", "") if spec else ""),
                                        (spec.get("privacy", "public") if spec else "public"))
            self._playlists[title] = p["id"]
            self._members[p["id"]] = []
            print(f"Created playlist {title!r}: {p['id']}")
        return self._playlists.get(title)

    def members(self, pid: str) -> list[str]:
        if pid not in self._members:
            self._members[pid] = self.yt.playlist_video_ids(pid)
        return self._members[pid]

    def add_to_playlist(self, title: str, vid: str, position: int | None = None) -> None:
        pid = self.playlist_id(title)
        have = self.members(pid)
        if vid in have:
            return
        self.yt.add_to_playlist(pid, vid, position if position is not None and position < len(have) else None)
        if position is not None and position < len(have):
            have.insert(position, vid)
        else:
            have.append(vid)

    def playlist_position(self, title: str, vid: str) -> int | None:
        """Where a replacement goes in its playlist: the old one's place in the queue's order."""
        spec = next((i for i in self.q.items if i.kind == "playlist" and i.title == title), None)
        if spec is None:
            return None
        want = [v for v in (video_id(self.q, self.state, str(r)) for r in spec.videos) if v]
        return want.index(vid) if vid in want else None

    def do_playlist(self, item: Item) -> None:
        pid = self.playlist_id(item.title)
        missing = 0
        for ref in item.videos:
            vid = video_id(self.q, self.state, str(ref))
            if not vid:
                missing += 1
                continue
            want = [v for v in (video_id(self.q, self.state, str(r)) for r in item.videos) if v]
            self.add_to_playlist(item.title, vid, want.index(vid))
        self.entry(item.id).update({"playlist_id": pid, "status": "partial" if missing else "complete",
                                    "at": iso(self.now)})
        self.save()

    # the whole run

    def run(self) -> int:
        p = plan(self.q, self.state, self.now)
        try:
            for item in p["updates"]:
                if not self.afford(item):
                    return 0
                self.do_update(item)
            for item in p["followups"]:
                if not self.afford(item):
                    return 0
                self.follow_up(item)
            for item in p["cleanups"]:
                if not self.yt.budget.can(REPLACE_COST, 0):
                    print(f"::notice::Quota budget reached before {item.id}; the next run continues.")
                    return 0
                self.finish_replacements(item)
            if p["batch"]:
                self.media.prepare(p["stem"])
                for item in p["batch"]:
                    if item.kind == "short" and not eligible(self.q, self.state, item):
                        print(f"Holding {item.id}: its parent is not on YouTube yet")
                        continue
                    if not self.afford(item):
                        return 0
                    try:
                        self.do_upload(item)
                    except (subprocess.CalledProcessError, QueueError) as err:
                        self.warn(f"{item.id}: could not make the video ({err}); skipped this run")
            for item in plan(self.q, self.state, self.now)["playlists"]:
                if not self.afford(item):
                    return 0
                self.do_playlist(item)
        except yt_api.QuotaExceeded as err:
            print(f"::notice::YouTube quota used up ({err}); the next run continues.")
            return 0
        print(f"Quota spent this run: {self.yt.budget.spent} units, {self.yt.budget.uploaded} uploads")
        return 0


class Media:
    """Makes the files to upload. Renders at most one episode per run."""

    def __init__(self, q: Queue) -> None:
        self.q = q
        self.rendered: str | None = None

    def prepare(self, stem: str) -> None:
        item = next(i for i in self.q.items if i.stem == stem)
        render(stem, item.yaml)
        self.rendered = stem

    def file_for(self, item: Item) -> Path:
        stem = self.q.stem_of(item)
        if stem != self.rendered:
            raise QueueError(f"{stem} is not this run's render")
        dst = OUT / "publish" / f"{item.id}.mp4"
        if item.kind == "episode":
            encode_episode(stem, dst)
        else:
            cut_short(self.q, item, dst)
        return dst

    def done(self, item: Item) -> None:
        (OUT / "publish" / f"{item.id}.mp4").unlink(missing_ok=True)


def check_login(q, send=None) -> int:
    """Read-only: confirm the secrets log in and reach the channel that owns the queued videos."""
    creds = [os.environ.get(k, "").strip() for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")]
    if not all(creds):
        print("::notice::login check skipped: secrets not set")
        return 0
    kw = {"send": send} if send else {}
    try:
        token = yt_api.access_token(*creds, **kw)
        yt = yt_api.YouTube(token, yt_api.Budget(units=50, inserts=0), **kw)
        ch = yt.my_channel()
        print(f"Login OK: channel {ch['title']!r} ({ch['id']})")
        known = [i for i in q.items if getattr(i, "video", None)]
        for item in known[:1]:
            v = yt.video(item.video)
            print(f"Owns {item.id}: {v['snippet']['title']!r} ({v['status']['privacyStatus']})")
    except yt_api.YouTubeError as err:
        print(f"::error::login check failed: {err}")
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dry-run", action="store_true", help="print the plan; no API calls, no renders")
    ap.add_argument("--check", action="store_true",
                    help="with --dry-run: log in and report which channel the token reaches (read-only)")
    ap.add_argument("--queue", type=Path, default=QUEUE)
    ap.add_argument("--state", type=Path, default=STATE)
    ap.add_argument("--now", help="pretend it is this UTC time (ISO), for planning")
    ap.add_argument("--merge-state", nargs=2, type=Path, metavar=("OURS", "THEIRS"),
                    help="merge this run's state file into main's and write the result to --state")
    a = ap.parse_args(argv)
    if a.merge_state:
        merged, warnings = merge_states(load_state(a.merge_state[0]), load_state(a.merge_state[1]))
        save_state(merged, a.state)
        for w in warnings:
            print(f"::warning::{w}")
        return 0
    now = parse_time(a.now) if a.now else datetime.now(UTC).replace(microsecond=0)
    q = load_queue(a.queue)
    state = load_state(a.state)
    if a.dry_run:
        print_plan(q, state, plan(q, state, now), now)
        return check_login(q) if a.check else 0
    creds = [os.environ.get(k, "").strip() for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")]
    if not all(creds):
        print("::notice::YT_CLIENT_ID, YT_CLIENT_SECRET and YT_REFRESH_TOKEN are not all set; "
              "nothing published. See docs/publisher.md.")
        return 0
    if not shutil.which("ffmpeg"):
        print("ffmpeg is needed", file=sys.stderr)
        return 1
    try:
        token = yt_api.access_token(*creds)
    except yt_api.YouTubeError as err:
        print(f"::error::{err}. Make a new refresh token (docs/publisher.md).")
        return 1
    budget = yt_api.Budget(units=int(q.settings["budget_units"]), inserts=int(q.settings["max_uploads"]))
    print_plan(q, state, plan(q, state, now), now)
    yt = yt_api.YouTube(token, budget, refresh=lambda: yt_api.access_token(*creds))
    clock = (lambda: datetime.now(UTC).replace(microsecond=0)) if not a.now else None
    return Publisher(q, state, yt, now, a.state, clock=clock).run()


if __name__ == "__main__":
    sys.exit(main())
