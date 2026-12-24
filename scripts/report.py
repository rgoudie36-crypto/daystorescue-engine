"""Turn a YouTube Analytics pull into the weekly scorecard and the per-experiment table.

Three subcommands, no network and no keys:

  python scripts/report.py queries --start 2026-12-10 --end 2026-12-17
      Prints the YOUTUBE_QUERY_ANALYTICS argument sets (Composio) for one pull: by video, by
      traffic source, by day, and traffic sources into the long episodes (the filter is built
      from publish/state.json, so it never goes stale).

  python scripts/report.py table --videos by_video.json [--episode-sources ep_sources.json] [--days by_day.json]
      Reads the saved results (an Analytics result table, or Composio's response wrapped around
      one) and prints Markdown: a data audit, the per-video table, Shorts vs episodes, and one row
      per running experiment with its arms, its sample against the pre-registered minimum, and the
      pass line from docs/experiments.md.

  python scripts/report.py opening --retention ep07.json --length 554 --chapters out/ep07-oldham.chapters.txt
      Reads one episode's audience retention (the last queries `queries` prints, one per episode) and
      prints the share still watching at the end of the cold open, at 60 s and at each of the first
      chapters (experiment 22).

Pulls hold channel numbers: save them under out/ (git-ignored), never in docs. The verdicts are
mechanical reads of the pass lines; keep, drop or extend is still decided in the retro.
Read-only on publish/queue.yaml and publish/state.json.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import yaml

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "publish" / "queue.yaml"
STATE = ROOT / "publish" / "state.json"
VIDEO_METRICS = "views,averageViewPercentage,averageViewDuration,estimatedMinutesWatched,subscribersGained"


# -- the catalogue: video id -> queue item ----------------------------------------------------------


@dataclass
class Video:
    qid: str
    title: str
    short: bool
    raw: dict = field(default_factory=dict)
    old_cut: bool = False  # a replaced upload: its views count for the item, flagged in the audit


def catalogue(queue_path: Path = QUEUE, state_path: Path = STATE) -> dict[str, Video]:
    items = (yaml.safe_load(queue_path.read_text()) or {}).get("items") or []
    state = json.loads(state_path.read_text()).get("items", {}) if state_path.exists() else {}
    out: dict[str, Video] = {}
    for it in items:
        qid = str(it.get("id", ""))
        if it.get("kind") == "playlist" or not qid:
            continue
        v = Video(qid, str(it.get("title", qid)), it.get("kind") == "short" or qid.startswith("short-"), it)
        vid = (state.get(qid) or {}).get("video_id") or it.get("video_id")
        if vid:
            out[vid] = v
        if it.get("replaces"):
            out[str(it["replaces"])] = Video(v.qid, v.title, v.short, it, old_cut=True)
    return out


def episode_ids(cat: dict[str, Video]) -> list[str]:
    return [vid for vid, v in cat.items() if not v.short and not v.old_cut]


# -- reading a saved pull ---------------------------------------------------------------------------


def load_table(path: Path) -> list[dict]:
    """Rows as dicts from an Analytics result table, unwrapping Composio's envelope if present."""
    data = json.loads(path.read_text())
    for key in ("data", "response", "data"):
        if isinstance(data, dict) and "columnHeaders" not in data and key in data:
            data = data[key]
    if not isinstance(data, dict) or "columnHeaders" not in data:
        raise ValueError(f"{path}: not a YouTube Analytics result table")
    names = [h["name"] for h in data["columnHeaders"]]
    return [dict(zip(names, row)) for row in data.get("rows") or []]


# -- audit (docs/operating-model.md: audit the data before a decision rests on it) ------------------


def audit(rows: list[dict], cat: dict[str, Video]) -> list[str]:
    notes: list[str] = []
    seen: dict[str, int] = {}
    for r in rows:
        seen[r["video"]] = seen.get(r["video"], 0) + 1
    notes += [f"duplicate row for {vid} ({n}x): pull overlaps, fix before reading" for vid, n in seen.items() if n > 1]
    for r in rows:
        vid, v = r["video"], cat.get(r["video"])
        if r.get("averageViewPercentage", 0) > 100:
            notes.append(f"{vid} average view % is {r['averageViewPercentage']:.0f}: looped Short or "
                         "a tiny sample; excluded from averages")
        if v is None:
            notes.append(f"{vid} ({r['views']} views) is not in the queue or state: deleted or manual upload")
        elif v.old_cut:
            notes.append(f"{vid} is a replaced cut of {v.qid} ({r['views']} views); counted with {v.qid}")
    return notes


# -- aggregation ------------------------------------------------------------------------------------


@dataclass
class Agg:
    views: int = 0
    minutes: int = 0
    subs: int = 0
    pct_weighted: float = 0.0  # sum of views * avg %, for a view-weighted average
    pct_views: int = 0

    def add(self, r: dict) -> None:
        views = int(r.get("views", 0))
        self.views += views
        self.minutes += int(r.get("estimatedMinutesWatched", 0))
        self.subs += int(r.get("subscribersGained", 0))
        pct = float(r.get("averageViewPercentage", 0))
        if 0 < pct <= 100:
            self.pct_weighted += views * pct
            self.pct_views += views

    @property
    def avg_pct(self) -> float | None:
        return self.pct_weighted / self.pct_views if self.pct_views else None

    @property
    def subs_per_1k(self) -> float | None:
        return 1000 * self.subs / self.views if self.views else None


def by_item(rows: list[dict], cat: dict[str, Video]) -> dict[str, Agg]:
    out: dict[str, Agg] = {}
    for r in rows:
        v = cat.get(r["video"])
        out.setdefault(v.qid if v else r["video"], Agg()).add(r)
    return out


def pool(aggs: dict[str, Agg], qids: list[str]) -> Agg:
    total = Agg()
    for q in qids:
        a = aggs.get(q)
        if a:
            total.views += a.views
            total.minutes += a.minutes
            total.subs += a.subs
            total.pct_weighted += a.pct_weighted
            total.pct_views += a.pct_views
    return total


# -- experiments: arms and pass lines, copied from docs/experiments.md ------------------------------


@dataclass
class Exp:
    num: str
    name: str
    arm_a: Callable[[dict[str, Video]], list[str]]
    arm_b: Callable[[dict[str, Video]], list[str]]
    metric: str  # "avg_pct" (difference in points) or "subs_per_1k" (ratio)
    min_views: int  # per arm, before the pass line is read
    pass_line: str
    passes: Callable[[Agg, Agg], bool]


def _ids(*qids: str) -> Callable[[dict[str, Video]], list[str]]:
    return lambda cat: list(qids)


def _pointer(cat: dict[str, Video]) -> list[str]:
    return sorted({v.qid for v in cat.values() if v.short and v.raw.get("end_pointer")})


def _note_from_29_dec(cat: dict[str, Video]) -> list[str]:
    """Exp 17's other arm: Shorts in the same window that keep the FULL VIDEO note."""
    return sorted({v.qid for v in cat.values() if v.short and not v.raw.get("end_pointer")
                   and str(v.raw.get("publish_at", "")) >= "2026-12-29" and not v.qid.endswith("-choice")})


def _ratio_ok(a: Agg, b: Agg, floor: float = 0.0) -> bool:
    sa, sb = a.subs_per_1k or 0.0, b.subs_per_1k or 0.0
    return sa >= floor and sa >= 2 * sb and sa > 0


EXPERIMENTS = [
    Exp("3-5", "Painted, Steven, 12-20 min (eps 6-8) vs eps 4-5", _ids("ep06", "ep07", "ep08"), _ids("ep04", "ep05"),
        "avg_pct", 300, "council call already made; read avg view % and watch hours per video",
        lambda a, b: (a.avg_pct or 0) >= (b.avg_pct or 0)),
    Exp("7", "Dashboard + decision point (eps 9-13) vs eps 6-8", _ids("ep09", "ep10", "ep11", "ep12", "ep13"),
        _ids("ep06", "ep07", "ep08"), "avg_pct", 300, "keep if avg view % >= +5 points",
        lambda a, b: (a.avg_pct or 0) - (b.avg_pct or 0) >= 5),
    Exp("16", "Earned subscribe ask (eps 10, 12) vs eps 11, 13", _ids("ep10", "ep12"), _ids("ep11", "ep13"),
        "subs_per_1k", 3000, "adopt if >= 2x subs per 1,000 views on >= 3,000 views per arm",
        lambda a, b: _ratio_ok(a, b)),
    Exp("17", "End pointer Shorts vs FULL VIDEO note Shorts", _pointer, _note_from_29_dec, "subs_per_1k", 5000,
        "adopt if >= 1.0 subs per 1,000 and >= 2x the note Shorts on >= 5,000 views per arm",
        lambda a, b: _ratio_ok(a, b, 1.0)),
]


def fmt(x: float | None, nd: int = 1) -> str:
    return "n/a" if x is None else f"{x:.{nd}f}"


def experiment_rows(aggs: dict[str, Agg], cat: dict[str, Video]) -> list[str]:
    lines = ["| Exp | Arms | A: views / avg % / subs per 1k | B: views / avg % / subs per 1k | Read |",
             "|---|---|---|---|---|"]
    for e in EXPERIMENTS:
        qa, qb = e.arm_a(cat), e.arm_b(cat)
        a, b = pool(aggs, qa), pool(aggs, qb)
        if min(a.views, b.views) < e.min_views:
            read = f"too little data: {a.views} / {b.views} of {e.min_views:,} views per arm; extend"
        else:
            read = ("PASS: " if e.passes(a, b) else "FAIL: ") + e.pass_line
        lines.append(f"| {e.num} | {e.name} (A {len(qa)}, B {len(qb)} videos) | {a.views:,} / {fmt(a.avg_pct)} / "
                     f"{fmt(a.subs_per_1k, 2)} | {b.views:,} / {fmt(b.avg_pct)} / {fmt(b.subs_per_1k, 2)} | {read} |")
    return lines


def related_rate(source_rows: list[dict], short_views: int) -> str:
    """Exp 6: views reaching episodes from a Short's Related video link, per Short view."""
    clicks = sum(int(r["views"]) for r in source_rows
                 if r["insightTrafficSourceType"] in ("RELATED_VIDEO", "SHORTS_CONTENT_LINKS"))
    if not short_views:
        return "Exp 6: no Short views in the pull"
    rate = 100 * clicks / short_views
    band = "< 1%: Shorts stay a reach tool" if rate < 1 else (">= 2%: add a second daily Short" if rate >= 2
                                                             else "between 1% and 2%: no rule fires")
    return f"Exp 6: {clicks} episode views from related/Shorts links / {short_views:,} Short views = {rate:.2f}% ({band})"


# -- the report -------------------------------------------------------------------------------------


def report(rows: list[dict], cat: dict[str, Video], episode_sources: list[dict] | None = None,
           days: list[dict] | None = None) -> str:
    aggs = by_item(rows, cat)
    shorts = pool(aggs, [q for q in aggs if (cat_v := _by_qid(cat, q)) and cat_v.short])
    eps = pool(aggs, [q for q in aggs if (cat_v := _by_qid(cat, q)) and not cat_v.short])
    out = ["## Data audit", ""]
    if days:
        live = [d["day"] for d in days if int(d.get("views", 0)) > 0]
        out.append(f"- Data runs through {max(live) if live else 'no day with views'} "
                   f"(the API lags about 3 days; a later end date adds nothing).")
    out += [f"- {n}" for n in audit(rows, cat)] or ["- clean: no duplicates, loops or unknown videos"]
    out += ["", "## Shorts vs episodes", "",
            "| | Views | Watch hours | Avg view % | Subs | Subs per 1k |", "|---|---|---|---|---|---|"]
    for name, a in (("Shorts", shorts), ("Episodes", eps)):
        out.append(f"| {name} | {a.views:,} | {a.minutes / 60:.1f} | {fmt(a.avg_pct)} | {a.subs} | {fmt(a.subs_per_1k, 2)} |")
    total = shorts.views + eps.views
    if total:
        out.append(f"\nEpisodes are {100 * eps.views / total:.1f}% of views and "
                   f"{100 * eps.minutes / max(1, eps.minutes + shorts.minutes):.0f}% of watch time.")
    out += ["", "## By video", "", "| Item | Kind | Title | Views | Avg % | Minutes | Subs |", "|---|---|---|---|---|---|---|"]
    for q, a in sorted(aggs.items(), key=lambda kv: -kv[1].views):
        v = _by_qid(cat, q)
        out.append(f"| {q} | {'Short' if v and v.short else 'episode' if v else '?'} | {v.title if v else '?'} | "
                   f"{a.views:,} | {fmt(a.avg_pct)} | {a.minutes} | {a.subs} |")
    out += ["", "## Experiments", ""] + experiment_rows(aggs, cat)
    if episode_sources is not None:
        out += ["", related_rate(episode_sources, shorts.views)]
    return "\n".join(out) + "\n"


def _by_qid(cat: dict[str, Video], qid: str) -> Video | None:
    return next((v for v in cat.values() if v.qid == qid and not v.old_cut), None) or \
        next((v for v in cat.values() if v.qid == qid), None)


def queries(start: str, end: str, cat: dict[str, Video]) -> list[dict]:
    base = {"ids": "channel==MINE", "startDate": start, "endDate": end}
    return [
        {**base, "dimensions": "video", "metrics": VIDEO_METRICS, "sort": "-views", "maxResults": 200},
        {**base, "dimensions": "insightTrafficSourceType", "metrics": "views,estimatedMinutesWatched", "sort": "-views"},
        {**base, "dimensions": "day", "metrics": "views,estimatedMinutesWatched,subscribersGained,subscribersLost",
         "sort": "day"},
        {**base, "dimensions": "insightTrafficSourceType", "metrics": "views,estimatedMinutesWatched",
         "filters": "video==" + ",".join(episode_ids(cat)), "sort": "-views"},
    ] + [
        {**base, "dimensions": "elapsedVideoTimeRatio", "metrics": "audienceWatchRatio", "filters": f"video=={v}"}
        for v in episode_ids(cat)
    ]


def chapter_starts(text: str) -> list[tuple[int, str]]:
    """The `m:ss name` (or `h:mm:ss name`) lines of a chapters file, in seconds."""
    out = []
    for line in filter(str.strip, text.splitlines()):
        clock, _, name = line.strip().partition(" ")
        sec = 0
        for part in clock.split(":"):
            sec = sec * 60 + int(part)
        out.append((sec, name))
    return out


def opening(rows: list[dict], length: float, chapters: list[tuple[int, str]], first: int = 4) -> str:
    """Share still watching at 60 s and at the start of the first chapters. YouTube gives one reading per
    1% of the video, so each time takes the first reading at or after it."""
    curve = sorted((float(r["elapsedVideoTimeRatio"]) * length, float(r["audienceWatchRatio"])) for r in rows)
    if not curve:
        return "No retention data: YouTube shows none for videos with very few views.\n"
    marks = sorted([(s, f"starts: {n}") for s, n in chapters[1:first]] + [(60, "one minute")])
    out = ["| At | Still watching | What happens |", "|---|---|---|"]
    for sec, what in marks:
        got = next((w for s, w in curve if s >= sec), None)
        out.append(f"| {sec // 60}:{sec % 60:02d} | {'-' if got is None else f'{got:.0%}'} | {what} |")
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("queries")
    q.add_argument("--start", required=True)
    q.add_argument("--end", required=True)
    t = sub.add_parser("table")
    t.add_argument("--videos", type=Path, required=True)
    t.add_argument("--episode-sources", type=Path)
    t.add_argument("--days", type=Path)
    o = sub.add_parser("opening")
    o.add_argument("--retention", type=Path, required=True)
    o.add_argument("--length", type=float, required=True, help="seconds")
    o.add_argument("--chapters", type=Path, required=True)
    for p in (q, t):
        p.add_argument("--queue", type=Path, default=QUEUE)
        p.add_argument("--state", type=Path, default=STATE)
    args = ap.parse_args(argv)
    if args.cmd == "opening":
        sys.stdout.write(opening(load_table(args.retention), args.length, chapter_starts(args.chapters.read_text())))
        return 0
    cat = catalogue(args.queue, args.state)
    if args.cmd == "queries":
        print(json.dumps([{"tool_slug": "YOUTUBE_QUERY_ANALYTICS", "arguments": a}
                          for a in queries(args.start, args.end, cat)], indent=2))
        return 0
    sources = load_table(args.episode_sources) if args.episode_sources else None
    days = load_table(args.days) if args.days else None
    sys.stdout.write(report(load_table(args.videos), cat, sources, days))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
