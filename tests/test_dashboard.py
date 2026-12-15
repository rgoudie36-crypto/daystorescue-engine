"""No-network tests for the survival dashboard (daystorescue/dashboard.py) on episodes and Shorts, and the
Shorts source line (scripts/shorts.py): data rules, counter formatting, placement, and off-by-default."""

import json
import re
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml
from PIL import Image

from daystorescue import cards, dashboard, render
from daystorescue.episode import load
from daystorescue.look import H, OUT_W, W

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import publish  # noqa: E402
import shorts  # noqa: E402

SPEC = {"counter": "DAY", "day1": "1972-10-13", "gauges": ["RATIONS", "SHELTER"],
        "keys": [{"at": 0, "day": 11, "levels": {"RATIONS": 0, "SHELTER": 0.6}, "fact": "a"},
                 {"at": 4, "day": 17, "fact": "b"},
                 {"at": 6, "levels": {"SHELTER": 0.2}, "fact": "c"}]}


def dash(spec=SPEC):
    return dashboard.build(spec, dashboard.seconds)


# -- data -------------------------------------------------------------------------------------------

def test_counter_formatting():
    assert dashboard.counter_text("day", 17) == "DAY 17"
    assert dashboard.format_counter("DAY", 17, "29 Oct 1972") == "DAY 17 · 29 OCT 1972"
    assert dashboard.format_counter("HOUR", 43) == "HOUR 43"
    assert dashboard.date_for("1972-10-13", 1) == "13 OCT 1972"
    assert dashboard.date_for("1972-10-13", 17) == "29 OCT 1972"
    assert dashboard.date_for("1972-10-13", 69) == "20 DEC 1972"
    assert dashboard.date_for("1942-11-24", 55) == "17 JAN 1943"  # episode 9's day 55


def test_keys_carry_forward_and_dates_are_worked_out():
    d = dash()
    st = dashboard.state_at(d, 5)
    assert (st.count, st.date, st.levels) == (17, "29 OCT 1972", {"RATIONS": 0.0, "SHELTER": 0.6})
    assert st.count_at == 4
    st = dashboard.state_at(d, 7)
    assert st.levels == {"RATIONS": 0.0, "SHELTER": 0.2} and st.level_at["SHELTER"] == 6
    assert st.prev_levels["SHELTER"] == 0.6


def test_gauge_values_are_clamped_and_quantised_to_five_pips():
    d = dash({"counter": "DAY", "gauges": ["WATER", "FOOD"],
              "keys": [{"at": 0, "day": 1, "levels": {"WATER": 1.7, "FOOD": -3}, "fact": "x"}]})
    st = dashboard.state_at(d, 0)
    assert st.levels == {"WATER": 1.0, "FOOD": 0.0}
    assert [dashboard.pips(v) for v in (0, 0.09, 0.1, 0.5, 0.61, 1, 9)] == [0, 0, 1, 3, 3, 5, 5]


def test_gauges_show_only_from_data():
    d = dash({"counter": "HOUR", "gauges": ["AIR", "LIGHT", "HEAT"],
              "keys": [{"at": 0, "hour": 1, "fact": "x"},
                       {"at": 2, "levels": {"AIR": 0.8}, "fact": "y"},
                       {"at": 3, "levels": {"AIR": None}, "fact": "z"}]})
    assert dashboard.state_at(d, 1).levels == {}  # no gauge has a value yet: none drawn, no default level
    assert dashboard.state_at(d, 2.5).levels == {"AIR": 0.8}
    assert dashboard.state_at(d, 3).levels == {}  # null hides it again
    assert not dashboard.state_at(dash(), -1).visible  # nothing before the first key


@pytest.mark.parametrize("bad, why", [
    ({"counter": "WEEK", "keys": [{"at": 0, "fact": "x"}]}, "counter"),
    ({"counter": "DAY", "keys": [{"at": 0, "day": 3}]}, "fact"),
    ({"counter": "DAY", "keys": [{"at": 0, "day": 3, "levels": {"FOOD": 1}, "fact": "x"}]}, "not in gauges"),
    ({"counter": "DAY", "gauges": ["A", "B", "C", "D"], "keys": [{"at": 0, "fact": "x"}]}, "at most 3"),
    ({"counter": "DAY", "gauges": ["Water"], "keys": [{"at": 0, "fact": "x"}]}, "capitals"),
    ({"counter": "DAY", "gauges": ["FOOD"], "keys": [{"at": 0, "fact": "x", "levels": {"FOOD": "half"}}]}, "number"),
    ({"counter": "DAY", "keys": [{"at": -1, "day": 2, "fact": "x"}]}, "at is"),
    ({"counter": "DAY", "keys": [{"at": 0, "hour": 2, "fact": "x"}]}, "unknown"),
    ({"counter": "DAY", "day1": "13 Oct", "keys": [{"at": 0, "day": 2, "fact": "x"}]}, "day1"),
    ({"counter": "DAY", "keys": []}, "keys"),
])
def test_check_refuses_bad_blocks(bad, why):
    problems = dashboard.check(bad)
    assert any(why in p for p in problems), problems
    with pytest.raises(ValueError):
        dashboard.build(bad, dashboard.seconds)


def test_word_times_follow_the_narration():
    spans = [(0.0, 4.0, "Sunday night, the twenty-ninth of October."), (5.0, 9.0, "Day seventeen. Most are asleep.")]
    assert dashboard.word_time(spans, "Day seventeen") == 5.0
    assert 0 < dashboard.word_time(spans, "twenty-ninth") < 4.0
    with pytest.raises(ValueError):
        dashboard.word_time(spans, "the helicopters")


# -- the panel --------------------------------------------------------------------------------------

def test_panel_ticks_once_when_the_counter_changes_then_holds_still():
    d = dash()
    still = np.asarray(dashboard.panel(d, 3.0, 1.0))
    assert np.array_equal(still, np.asarray(dashboard.panel(d, 1.0, 1.0)))  # no constant animation
    tick = dashboard.panel(d, 4 + dashboard.TICK / 2, 1.0)
    after = dashboard.panel(d, 4 + dashboard.TICK + 0.05, 1.0)
    assert not np.array_equal(np.asarray(tick), np.asarray(after))  # the pop
    assert np.array_equal(np.asarray(after), np.asarray(dashboard.panel(d, 5.5, 1.0)))
    gold = np.asarray(tick)[..., :3].astype(int)
    assert ((gold[..., 0] > 220) & (gold[..., 1] > 160) & (gold[..., 2] < 120)).sum() > 300  # the gold flash


def test_panel_fades_in_only_when_it_appears_after_frame_zero():
    late = dash({"counter": "DAY", "keys": [{"at": 2, "day": 11, "fact": "x"}]})
    assert dashboard.panel(late, 1.9, 1.0) is None
    a = np.asarray(dashboard.panel(late, 2.05, 1.0))[..., 3].max()
    b = np.asarray(dashboard.panel(late, 3.0, 1.0))[..., 3].max()
    assert a < b
    assert np.asarray(dashboard.panel(dash(), 0.0, 1.0))[..., 3].max() == 255  # on frame 0 at full strength


# -- 16:9 episodes ----------------------------------------------------------------------------------

def _episode(tmp_path, extra: dict) -> Path:
    data = {"title": "t", "voice": {"engine": "silent"}, "lead": 0.0, "gap": 0.0,
            "shots": [{"line": "On the eleventh day the radio gives them the news.", "location": "dark", "day": 11},
                      {"line": "Day seventeen. An avalanche pours into the plane.", "location": "dark", "day": 17}],
            **extra}
    p = tmp_path / "ep.yaml"
    p.write_text(yaml.safe_dump(data))
    return p


def test_episode_without_dashboard_renders_exactly_as_before(tmp_path, monkeypatch):
    ep = load(_episode(tmp_path, {}), tmp_path, tmp_path, silent=True)
    assert ep.dashboard is None
    before = np.asarray(render.frame(ep, 1.0))

    def boom(*a, **k):
        raise AssertionError("dashboard drawn without a dashboard block")
    monkeypatch.setattr(dashboard, "draw_on", boom)
    monkeypatch.setattr(dashboard, "panel", boom)
    assert np.array_equal(before, np.asarray(render.frame(ep, 1.0)))  # the day badge path, untouched


def test_episode_dashboard_replaces_the_day_badge_and_keys_to_words(tmp_path):
    spec = {**SPEC, "keys": [SPEC["keys"][0], {"at": "Day seventeen", "day": 17, "fact": "b"},
                             {"at": "pours into the plane", "levels": {"SHELTER": 0.2}, "fact": "c"}]}
    ep = load(_episode(tmp_path, {"dashboard": spec}), tmp_path, tmp_path, silent=True)
    s2 = ep.shots[1]
    assert ep.dashboard.keys[1].t == pytest.approx(s2.line_start)
    assert s2.line_start < ep.dashboard.keys[2].t < s2.line_end
    plain = load(_episode(tmp_path, {}), tmp_path, tmp_path, silent=True)
    a, b = np.asarray(render.frame(ep, 1.0)), np.asarray(render.frame(plain, 1.0))
    assert not np.array_equal(a, b)
    # the old cream day badge is gone: its cream fill no longer shows inside the badge box
    k = OUT_W / W
    box = a[int(30 * k):int(100 * k), int(60 * k):int(160 * k)].reshape(-1, 3).astype(int)
    cream = (abs(box - (242, 234, 216)).sum(axis=1) < 40).mean()
    assert cream < 0.05


def _boxes_overlap(a, b) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _widest_says() -> str:
    """The widest caption check() lets through: wide letters up to SAYS_W px."""
    text = ""
    while len(text) < dashboard.SAYS_MAX and dashboard.says_width(text + "W") <= dashboard.SAYS_W:
        text += "W"
    return text


def _biggest():
    """The largest panel valid data can make: HOUR 133, a date, three gauges each an estimate with a caption."""
    v = {"level": 1, "est": True, "says": _widest_says()}
    return dash({"strict": True, "counter": "HOUR", "gauges": ["SHELTER", "RATIONS", "WATER"],
                 "keys": [{"at": 0, "hour": 133, "date": "29 SEP 1972",
                           "levels": {"SHELTER": v, "RATIONS": v, "WATER": v}, "fact": "x"}]})


def test_episode_dashboard_stays_clear_of_cards_labels_and_captions():
    big = _biggest()

    class Ep:
        dashboard = big
    box = render.dash_box(Ep)
    # a source card's paper (cards.py: CARD_W wide, centred), any height up to the whole frame
    card = (W / 2 - cards.CARD_W / 2, 0, W / 2 + cards.CARD_W / 2, H)
    assert not _boxes_overlap(box, card), box
    assert box[3] < 556 - 20  # fact labels sit at y 556 and 612 (docs/style-painted.md)
    assert box[3] < H - 78 - 20  # burned captions
    assert box[2] < W / 2 - 200  # map credit sits top right
    assert box[0] >= 20 and box[1] >= 20  # inside the title-safe edge


# -- 9:16 Shorts ------------------------------------------------------------------------------------

def _caption_top(bottom: int) -> int:
    return bottom - round(shorts.CAP_SIZE * 1.2) - shorts.CAP_OUTLINE


def test_short_dashboard_sits_under_the_gold_line_clear_of_captions_note_and_ui():
    big = _biggest()
    x0, y0, x1, y1 = shorts.dash_box(big)
    pop = round(dashboard.Metrics(shorts.DASH_SCALE).count_size * 0.3)
    assert y0 >= shorts.PIC_Y + 16 and x0 >= 30  # inside the picture, under the gold line
    assert x1 + pop < shorts.SW - 30
    lowest_caption = min(shorts.caption_bottom(0, 1, 0.0, 0.0, note_on=True), shorts.CAP_BOTTOM)
    assert y1 + pop < _caption_top(lowest_caption) - 40
    nw, nh = shorts.note_size()
    assert y1 + pop < shorts.NOTE_BOTTOM - nh
    assert y1 + pop < shorts.SH - shorts.UI_BOTTOM


@pytest.mark.parametrize("note_on", [False, True])
def test_source_line_clear_of_captions_note_and_player_ui(tmp_path, note_on):
    box = shorts.source_line("Sources: Viven (survivors' site); Irish Examiner, 2024", tmp_path / "s.png", note_on)
    assert box[3] <= shorts.SH - shorts.UI_BOTTOM  # above the player's title and channel name
    assert box[2] <= shorts.SW - shorts.SRC_X and box[1] > shorts.PIC_Y + 400  # bottom of the picture, inside it
    cap = shorts.caption_bottom(10, 12, 9.0 if note_on else None, 9.0, note_on=note_on)
    assert cap <= box[1] - shorts.SRC_GAP  # captions shown with it are raised above it
    if note_on:
        nw, nh = shorts.note_size()
        assert box[3] <= shorts.NOTE_BOTTOM - nh - 10  # and it sits above the end note
    img = Image.open(tmp_path / "s.png")
    assert img.getpixel((shorts.SW // 2, 900))[3] == 0  # nothing else on the layer


def test_long_sources_shrink_to_fit():
    f = shorts.source_font("Sources: " + "a very long list of sources " * 3)
    assert f.size < shorts.SRC_SIZE


def test_captions_without_a_source_are_unchanged(tmp_path):
    srt = tmp_path / "x.srt"
    srt.write_text("1\n00:00:01,000 --> 00:00:03,000\nOne two three four five\n\n"
                   "2\n00:00:03,000 --> 00:00:06,000\nSix seven eight\n")
    shorts.captions(srt, [(1.0, 6.0)], tmp_path / "a.ass")
    shorts.captions(srt, [(1.0, 6.0)], tmp_path / "b.ass", source_from=None)
    assert (tmp_path / "a.ass").read_text() == (tmp_path / "b.ass").read_text()
    assert f",{shorts.SH - shorts.CAP_BOTTOM},," in (tmp_path / "a.ass").read_text()
    shorts.captions(srt, [(1.0, 6.0)], tmp_path / "c.ass", source_from=3.0)
    margins = re.findall(r"Cap,,0,0,(\d+),,", (tmp_path / "c.ass").read_text())
    assert int(margins[0]) == shorts.SH - shorts.CAP_BOTTOM and int(margins[-1]) > shorts.SH - shorts.CAP_BOTTOM


# The ffmpeg command scripts/shorts.py built before the dashboard existed (captured from that code): a Short
# with no dashboard and no source must be cut by exactly the same command.
GOLDEN = [
    "ffmpeg", "-y", "-loglevel", "error", "-i", "<ROOT>/out/x.mp4", "-i", "<TMP>/top.png", "-filter_complex",
    "[0:v]trim=start=1.0:end=6.0,setpts=PTS-STARTPTS[v0];[0:a]atrim=start=1.0:end=6.0,asetpts=PTS-STARTPTS,"
    "afade=t=in:d=0.02,afade=t=out:st=4.88:d=0.12[a0];[v0][a0]concat=n=1:v=1:a=1[cv][ca];[cv]split[p][q];"
    "[p]scale=-2:1920,crop=1080:1920,boxblur=30:2,eq=brightness=-0.32:saturation=0.75[bg];"
    "[q]scale=2044:1150,crop=1080:1150:386:0,zoompan=z='if(lt(it,1.5),1+0.080*(1-pow(1-it/1.5,2)),1.08)'"
    ":x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1150:fps=24[fg];[bg][fg]overlay=0:600[v1];"
    "[v1][1:v]overlay=0:0[v2];[v2]subtitles=<TMP>/cap.ass:fontsdir=<FONTS>[v3];[v3]null[v]",
    "-map", "[v]", "-map", "[ca]", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "<ROOT>/o.mp4"]


def _cut(tmp_path, monkeypatch, *extra):
    (tmp_path / "out").mkdir(exist_ok=True)
    (tmp_path / "out" / "x.srt").write_text("1\n00:00:01,000 --> 00:00:03,000\nOne two three four five\n\n"
                                            "2\n00:00:03,000 --> 00:00:06,000\nSix seven eight\n")
    monkeypatch.setattr(shorts, "ROOT", tmp_path)
    got = {}

    def fake_run(cmd, check=True, **k):
        got["cmd"] = cmd
        tmp = re.search(r"(\S+)/top\.png", " ".join(cmd)).group(1)
        got["frames"] = sorted(Path(tmp, "dash").glob("*.png")) if Path(tmp, "dash").exists() else []
        got["first"] = Image.open(got["frames"][0]).copy() if got["frames"] else None
        Path(cmd[-1]).write_bytes(b"x")
    monkeypatch.setattr(shorts.subprocess, "run", fake_run)
    monkeypatch.setattr(sys, "argv", ["shorts.py", "x", "1-6", "A HOOK HERE", str(tmp_path / "o.mp4"), "0.4", *extra])
    shorts.main()
    tmp = re.search(r"(\S+)/top\.png", " ".join(got["cmd"])).group(1)
    norm = [c.replace(tmp, "<TMP>").replace(str(tmp_path), "<ROOT>").replace(str(shorts.FONTS), "<FONTS>")
            for c in got["cmd"]]
    return norm, got


def test_short_without_dashboard_or_source_is_cut_exactly_as_before(tmp_path, monkeypatch):
    cmd, _ = _cut(tmp_path, monkeypatch)
    assert cmd == GOLDEN


def test_short_with_dashboard_and_source_adds_both_layers(tmp_path, monkeypatch):
    spec = {"counter": "DAY", "day1": "1972-10-13", "gauges": ["SHELTER"],
            "keys": [{"at": 0, "day": 17, "levels": {"SHELTER": 0.6}, "fact": "x"},
                     {"at": "Six seven", "levels": {"SHELTER": 0.2}, "fact": "y"}]}
    cmd, got = _cut(tmp_path, monkeypatch, "--dashboard", json.dumps(spec), "--source", "Source: AP, 9 Apr 1943")
    graph = cmd[cmd.index("-filter_complex") + 1]
    assert f"[dash];[v2][dash]overlay={shorts.DASH_X}:{shorts.DASH_Y}" in graph
    assert "[v2d]subtitles=" in graph and "[v3][src]overlay" in graph and graph.endswith("[v3s]null[v]")
    assert "<TMP>/source.png" in cmd
    assert len(got["frames"]) >= 5 * shorts.FPS  # one panel frame per video frame
    assert got["first"].getchannel("A").getextrema()[1] == 255  # the panel is there on frame 0


# -- the queue --------------------------------------------------------------------------------------

def test_queue_dashboards_and_sources_are_valid_and_resolve_against_the_reference_subtitles():
    q = publish.load_queue()
    with_dash = [i for i in q.items if i.kind == "short" and i.get("dashboard")]
    assert {i.id for i in with_dash} >= {"short-ep05-crash", "short-ep05-radio", "short-ep05-avalanche",
                                         "short-ep05-river"}
    for item in with_dash:
        srt = ROOT / "publish" / "srt" / f"{q.stem_of(item)}.srt"
        d = shorts.short_dashboard(item.raw["dashboard"], srt, item.raw["segments"])
        dur = sum(b - a for a, b in item.raw["segments"])
        assert all(0 <= k.t < dur for k in d.keys), item.id
        assert 0 < len(item.get("source", "")) <= shorts.SOURCE_MAX
        opts = publish.short_options(item)
        assert opts[0] == "--dashboard" and json.loads(opts[1])["keys"] and opts[2] == "--source"


def test_short_options_are_empty_without_the_fields():
    q = publish.load_queue()
    plain = next(i for i in q.items if i.kind == "short" and not i.get("dashboard") and not i.get("source"))
    assert publish.short_options(plain) == []


def test_queue_refuses_a_bad_dashboard_or_source(tmp_path):
    base = yaml.safe_load((ROOT / "publish" / "queue.yaml").read_text())
    item = next(i for i in base["items"] if i["id"] == "short-ep05-river")
    for patch, why in (({"dashboard": {"counter": "DAY", "keys": [{"at": 0, "day": 69}]}}, "fact"),
                       ({"source": "x" * 90}, "source")):
        bad = {**base, "items": [dict(i, **patch) if i is item else i for i in base["items"]]}
        p = tmp_path / "q.yaml"
        p.write_text(yaml.safe_dump(bad))
        with pytest.raises(publish.QueueError, match=why):
            publish.load_queue(p)


def test_no_andes_short_mentions_what_they_ate():
    q = publish.load_queue()
    for item in q.items:
        if item.id.startswith("short-ep05"):
            text = json.dumps({k: item.raw.get(k) for k in ("dashboard", "source", "hook", "title")}, default=str).lower()
            assert not re.search(r"cannibal|flesh|bod(y|ies)|the dead|\b(eat|ate|eating|eaten)\b", text), item.id


def test_demo_dashboard_episode_loads(tmp_path):
    ep = load(ROOT / "episodes" / "demo-dashboard.yaml", tmp_path, tmp_path, silent=True)
    assert [k.count for k in ep.dashboard.keys] == [11, 17, None]
    assert ep.dashboard.keys[1].date == "29 OCT 1972"


def test_a_rough_day_says_about_on_the_date_line():
    d = dash({"counter": "DAY", "day1": "1942-11-24",
              "keys": [{"at": 0, "day": 100, "about": True, "fact": "x"}, {"at": 2, "day": 133, "fact": "y"}]})
    assert dashboard.date_line(dashboard.state_at(d, 0)) == "ABOUT 3 MAR 1943"
    assert dashboard.date_line(dashboard.state_at(d, 2)) == "5 APR 1943"
    assert dashboard.check({"counter": "DAY", "keys": [{"at": 0, "about": True, "fact": "x"}]})


def test_parked_poon_lim_plan_dates_match_its_fact_check():
    text = (ROOT / "episodes" / "parked-poon-lim-script.md").read_text()
    plan = text[text.index("## Dashboard plan"):text.index("## Fact check")]
    for n, when in re.findall(r"DAY (\d+)(?: ·| \(about\) ·) (\d+ [A-Z]{3} \d{4})", plan):
        assert dashboard.date_for("1942-11-24", int(n)) == when, (n, when)
    assert len(re.findall(r"DAY \d+", plan)) >= 8



def _reddish(img):
    return sum(1 for r, g, b, a in img.getdata() if a > 60 and r > 150 and r > g + 60 and r > b + 60)


def test_empty_gauge_draws_red():
    """An empty gauge must read as 'ran out', not 'no data': its pips go red, a full one has none."""
    from daystorescue import dashboard as db
    spec = lambda lvl: {"counter": "DAY", "gauges": ["WATER"],
                        "keys": [{"at": 0, "day": 3, "levels": {"WATER": lvl}, "fact": "test"}]}
    empty = db.panel(db.build(spec(0), float), 5.0, 1.0)
    full = db.panel(db.build(spec(1), float), 5.0, 1.0)
    assert _reddish(empty) > 50
    assert _reddish(full) == 0


# -- sourced or estimated gauge values (docs/decisions.md, 15 Dec) -----------------------------------

def _one(value, strict=None, gauges=("WATER",)):
    spec = {"counter": "DAY", "gauges": list(gauges), "keys": [{"at": 0, "day": 3, "levels": {"WATER": value},
                                                                 "fact": "x"}]}
    if strict is not None:
        spec["strict"] = strict
    return spec


@pytest.mark.parametrize("value, why", [
    (0.2, "bare number"),
    (1, "bare number"),
    ({"level": 0.2}, "needs says"),
    ({"level": 0.2, "est": False}, "needs says"),
    ({"says": "half a cup left"}, "needs level"),
    ({"level": "low", "says": "half a cup left"}, "needs level"),
    ({"level": 0.2, "est": "yes"}, "est is true or false"),
    ({"level": 0.2, "says": "  "}, "says is"),
    ({"level": 0.2, "says": "x" * 41}, "too long"),
    ({"level": 0.2, "says": "W" * 30}, "too long"),  # under 40 characters but too wide to fit
    ({"level": 0.2, "est": True, "pct": 20}, "unknown"),
    (True, "level of WATER"),
])
def test_strict_mode_refuses_unsourced_values(value, why):
    problems = dashboard.check(_one(value, strict=True))
    assert any(why in p for p in problems), problems
    assert any(why in p for p in dashboard.check(_one(value), strict=True))  # the same, imposed by the caller
    with pytest.raises(ValueError):
        dashboard.build(_one(value, strict=True), dashboard.seconds)


@pytest.mark.parametrize("value", [{"level": 0.2, "says": "half a cup left"}, {"level": 0.2, "est": True},
                                   {"level": 0.2, "est": True, "says": "a few mouthfuls"}, None])
def test_strict_mode_takes_sourced_estimated_or_null(value):
    assert dashboard.check(_one(value, strict=True)) == []


def test_bare_numbers_still_load_outside_strict_mode():
    assert dashboard.check(_one(0.2)) == [] and dashboard.check(_one(0.2, strict=False)) == []
    assert "strict" in " ".join(dashboard.check(_one(0.2, strict="yes")))
    # a mapping value still has to say where it comes from, strict or not
    assert any("needs says" in p for p in dashboard.check(_one({"level": 0.2})))


def test_strict_from_episode_nine():
    assert [dashboard.strict_for(n) for n in ("ep09-poon-lim", "ep09", "ep10-x", "ep123")] == [True] * 4
    assert [dashboard.strict_for(n) for n in ("ep08-okene", "ep05", "demo-dashboard", "short-ep09-x", None)] \
        == [False] * 5


def test_every_episode_dashboard_in_the_repo_passes_its_check():
    """Old YAML (the demo, episodes 1-8, the Andes Shorts) keeps loading; ep09 on is held to strict mode."""
    for p in sorted((ROOT / "episodes").glob("*.yaml")):
        block = (yaml.safe_load(p.read_text()) or {}).get("dashboard")
        if isinstance(block, dict) and "keys" in block:
            assert dashboard.check(block, strict=dashboard.strict_for(p.stem)) == [], p.name


def test_an_episode_from_ep09_on_refuses_bare_numbers(tmp_path):
    spec = {"counter": "DAY", "gauges": ["SHELTER"],
            "keys": [{"at": 0, "day": 11, "levels": {"SHELTER": 0.6}, "fact": "a"}]}
    good = {**spec, "keys": [{**spec["keys"][0], "levels": {"SHELTER": {"level": 0.6, "est": True}}}]}
    old = _episode(tmp_path, {"dashboard": spec}).rename(tmp_path / "ep08-old.yaml")
    assert load(old, tmp_path, tmp_path, silent=True).dashboard is not None
    new = _episode(tmp_path, {"dashboard": spec}).rename(tmp_path / "ep09-new.yaml")
    with pytest.raises(ValueError, match="bare number"):
        load(new, tmp_path, tmp_path, silent=True)
    new.write_text(yaml.safe_dump({**yaml.safe_load(new.read_text()), "dashboard": good}))
    assert load(new, tmp_path, tmp_path, silent=True).dashboard.keys[0].est == {"SHELTER": True}


def test_values_carry_est_and_captions_forward():
    d = dash({"counter": "DAY", "gauges": ["WATER", "FOOD"],
              "keys": [{"at": 0, "day": 3, "fact": "a",
                        "levels": {"WATER": {"level": 0.2, "says": "half a cup left"}, "FOOD": {"level": 0.6, "est": True}}},
                       {"at": 5, "levels": {"FOOD": {"level": 0.4, "says": "two biscuits"}}, "fact": "b"},
                       {"at": 9, "levels": {"WATER": None}, "fact": "c"}]})
    st = dashboard.state_at(d, 1)
    assert st.levels == {"WATER": 0.2, "FOOD": 0.6} and st.est == {"FOOD": True}
    assert st.says == {"WATER": ("half a cup left", 0)}
    assert dashboard.state_at(d, dashboard.SAYS_FOR + 0.01).says == {}  # the caption shows for SAYS_FOR only
    st = dashboard.state_at(d, 6)
    assert st.est == {} and st.says == {"FOOD": ("two biscuits", 5)}  # a sourced value ends the "est." tag
    assert dashboard.state_at(d, 9).levels == {"FOOD": 0.4}


def _est_panel(est: bool, t=5.0):
    v = {"level": 0.6, "est": True} if est else {"level": 0.6, "says": "x"}
    return dashboard.panel(dash({"counter": "DAY", "gauges": ["WATER"],
                                 "keys": [{"at": 0, "day": 3, "levels": {"WATER": v}, "fact": "x"}]}), t, 1.0)


def test_est_tag_draws_beside_an_estimated_gauge():
    sourced, est = _est_panel(False), _est_panel(True)
    m = dashboard.Metrics(1.0)
    tag_w = dashboard._text_w(dashboard.EST, dashboard._font(m.est_size, 600))
    assert est.width - sourced.width == round(m.est_gap + tag_w)  # the panel makes room for the tag
    # once its caption is gone, a sourced value draws exactly as the old bare number did
    plain = dashboard.panel(dash({"counter": "DAY", "gauges": ["WATER"],
                                  "keys": [{"at": 0, "day": 3, "levels": {"WATER": 0.6}, "fact": "x"}]}), 5.0, 1.0)
    assert np.array_equal(np.asarray(sourced), np.asarray(plain))
    # the tag itself: light text in the room it made, right of the last pip on the gauge's row
    a = np.asarray(est).astype(int)
    rows = slice(sourced.height - m.pad - 3 * m.row, sourced.height)
    room = a[rows, sourced.width - m.pad:est.width - m.pad + 2]
    light = (room[..., 3] > 150) & (room[..., :3].min(axis=-1) > 200)
    assert light.sum() > 40, light.sum()


def test_says_caption_shows_under_its_gauge_then_goes():
    d = dash({"counter": "DAY", "gauges": ["WATER"],
              "keys": [{"at": 1, "day": 3, "levels": {"WATER": {"level": 0.2, "says": "half a cup left"}},
                        "fact": "x"}]})
    on, off = dashboard.panel(d, 2.0, 1.0), dashboard.panel(d, 1 + dashboard.SAYS_FOR + 0.05, 1.0)
    m = dashboard.Metrics(1.0)
    assert on.height - off.height == m.says_row
    a = np.asarray(on)[off.height - m.pad:, ..., :].astype(int)  # the strip the caption adds
    gold = (a[..., 3] > 150) & (a[..., 0] > 220) & (a[..., 1] > 160) & (a[..., 2] < 120)
    assert gold.sum() > 100
    h1 = dashboard.panel(d, 1 + dashboard.SAYS_FADE / 2, 1.0).height  # eases open, no snap
    assert off.height < h1 < on.height

