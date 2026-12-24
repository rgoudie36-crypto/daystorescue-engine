import importlib.util
import json
import sys
from pathlib import Path

import yaml

spec = importlib.util.spec_from_file_location("report", Path(__file__).parent.parent / "scripts" / "report.py")
rp = importlib.util.module_from_spec(spec)
sys.modules["report"] = rp  # dataclasses look the module up by name
spec.loader.exec_module(rp)

HEAD = ["video", "views", "averageViewPercentage", "averageViewDuration", "estimatedMinutesWatched", "subscribersGained"]


def _setup(tmp_path):
    queue = {"items": [
        {"id": "ep10", "kind": "episode", "title": "Ten"},
        {"id": "ep11", "kind": "episode", "title": "Eleven"},
        {"id": "ep12", "kind": "episode", "title": "Twelve"},
        {"id": "ep13", "kind": "episode", "title": "Thirteen"},
        {"id": "short-a", "kind": "short", "parent": "ep10", "title": "A", "publish_at": "2026-12-30T17:00:00Z",
         "end_pointer": True, "replaces": "OLDCUT"},
        {"id": "short-b", "kind": "short", "parent": "ep10", "title": "B", "publish_at": "2026-12-31T17:00:00Z"},
        {"id": "short-b-choice", "kind": "short", "parent": "ep10", "title": "C", "publish_at": "2027-01-05T17:00:00Z"},
        {"id": "playlist-x", "kind": "playlist", "title": "P"},
    ]}
    state = {"items": {"ep10": {"video_id": "V10"}, "ep11": {"video_id": "V11"}, "ep12": {"video_id": "V12"},
                       "ep13": {"video_id": "V13"}, "short-a": {"video_id": "VA"}, "short-b": {"video_id": "VB"},
                       "short-b-choice": {"video_id": "VC"}}}
    (tmp_path / "q.yaml").write_text(yaml.safe_dump(queue))
    (tmp_path / "s.json").write_text(json.dumps(state))
    return rp.catalogue(tmp_path / "q.yaml", tmp_path / "s.json")


def _rows(*rows):
    return [dict(zip(HEAD, r)) for r in rows]


def test_catalogue_maps_ids_replaced_cuts_and_skips_playlists(tmp_path):
    cat = _setup(tmp_path)
    assert cat["V10"].qid == "ep10" and not cat["V10"].short
    assert cat["VA"].short and cat["OLDCUT"].qid == "short-a" and cat["OLDCUT"].old_cut
    assert all(v.qid != "playlist-x" for v in cat.values())
    assert "OLDCUT" not in rp.episode_ids(cat) and "VA" not in rp.episode_ids(cat)


def test_load_table_unwraps_the_composio_envelope(tmp_path):
    table = {"columnHeaders": [{"name": n} for n in HEAD], "rows": [["V10", 5, 40.0, 100, 8, 1]]}
    p = tmp_path / "pull.json"
    p.write_text(json.dumps({"response": {"successful": True, "data": table}}))
    assert rp.load_table(p) == [{"video": "V10", "views": 5, "averageViewPercentage": 40.0,
                                 "averageViewDuration": 100, "estimatedMinutesWatched": 8, "subscribersGained": 1}]


def test_audit_flags_duplicates_loops_unknown_and_old_cuts(tmp_path):
    cat = _setup(tmp_path)
    notes = " ".join(rp.audit(_rows(["V10", 5, 40, 0, 0, 0], ["V10", 5, 40, 0, 0, 0], ["VB", 9, 1300, 0, 0, 0],
                                    ["ZZZ", 3, 50, 0, 0, 0], ["OLDCUT", 4, 50, 0, 0, 0]), cat))
    assert "duplicate row for V10" in notes and "1300" in notes and "ZZZ" in notes and "replaced cut" in notes


def test_view_weighted_average_ignores_looped_percentages():
    a = rp.Agg()
    for r in _rows(["x", 100, 50.0, 0, 10, 1], ["y", 300, 30.0, 0, 10, 0], ["z", 50, 900.0, 0, 1, 0]):
        a.add(r)
    assert a.views == 450 and a.avg_pct == 35.0 and abs(a.subs_per_1k - 1000 / 450) < 1e-9


def test_experiment_waits_for_the_minimum_sample(tmp_path):
    cat = _setup(tmp_path)
    aggs = rp.by_item(_rows(["V10", 100, 40, 0, 0, 5], ["V11", 100, 40, 0, 0, 1]), cat)
    row = next(r for r in rp.experiment_rows(aggs, cat) if r.startswith("| 16 "))
    assert "too little data" in row and "extend" in row


def test_exp16_passes_at_double_the_subscribe_rate_on_enough_views(tmp_path):
    cat = _setup(tmp_path)
    rows = _rows(["V10", 2000, 40, 0, 0, 8], ["V12", 1500, 40, 0, 0, 6],  # 4.0 per 1k
                 ["V11", 2000, 40, 0, 0, 3], ["V13", 1500, 40, 0, 0, 2])  # ~1.4 per 1k
    row = next(r for r in rp.experiment_rows(rp.by_item(rows, cat), cat) if r.startswith("| 16 "))
    assert "PASS" in row
    rows[0]["subscribersGained"] = 3  # A drops to ~2.6 per 1k: under 2x B (~1.4)
    row = next(r for r in rp.experiment_rows(rp.by_item(rows, cat), cat) if r.startswith("| 16 "))
    assert "FAIL" in row


def test_exp17_arms_come_from_the_queue_and_skip_choice_shorts(tmp_path):
    cat = _setup(tmp_path)
    assert rp._pointer(cat) == ["short-a"]
    assert rp._note_from_29_dec(cat) == ["short-b"]


def test_related_rate_bands():
    src = [{"insightTrafficSourceType": "RELATED_VIDEO", "views": 30}, {"insightTrafficSourceType": "YT_SEARCH", "views": 99}]
    assert "< 1%" in rp.related_rate(src, 10_000)
    assert ">= 2%" in rp.related_rate(src, 1_000)


def test_queries_filter_episodes_from_state(tmp_path):
    cat = _setup(tmp_path)
    qs = rp.queries("2026-12-29", "2027-01-05", cat)
    assert qs[3]["filters"] == "video==V10,V11,V12,V13"
    assert [q["filters"] for q in qs[4:]] == ["video==V10", "video==V11", "video==V12", "video==V13"]
    assert all(q["ids"] == "channel==MINE" for q in qs)


def test_report_renders_on_the_real_queue_without_rows():
    out = rp.report([], rp.catalogue())
    assert "## Experiments" in out and "| 16 |" in out


def test_opening_reads_the_share_left_at_each_early_mark(tmp_path):
    chapters = tmp_path / "c.txt"
    chapters.write_text("0:00 Cold open\n0:20 Backstory\n1:30 The storm\n1:01:00 Late\n")
    got = rp.chapter_starts(chapters.read_text())
    assert got == [(0, "Cold open"), (20, "Backstory"), (90, "The storm"), (3660, "Late")]
    pull = tmp_path / "r.json"
    pull.write_text(json.dumps({"columnHeaders": [{"name": "elapsedVideoTimeRatio"}, {"name": "audienceWatchRatio"}],
                                "rows": [[0.3, 0.4], [0.1, 0.8], [0.2, 0.6]]}))  # a 300 s video: 90, 30, 60 s
    out = rp.opening(rp.load_table(pull), 300, got)
    assert [line.split("|")[1:3] for line in out.splitlines()[2:]] == [
        [" 0:20 ", " 80% "], [" 1:00 ", " 60% "], [" 1:30 ", " 40% "], [" 61:00 ", " - "]]
    assert rp.main(["opening", "--retention", str(pull), "--length", "300", "--chapters", str(chapters)]) == 0


def test_opening_says_so_when_youtube_has_no_curve():
    assert "No retention data" in rp.opening([], 300, [(0, "Cold open")])
