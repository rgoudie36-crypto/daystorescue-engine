"""No-network tests for the painted style: script parsing, frame planning, the YAML builder, painted-frame
rendering, and plate QA (bar trimming, fitting, near-duplicate hashing, contact sheets)."""

import importlib.util
from pathlib import Path

import numpy as np
import pytest
import yaml
from PIL import Image

from daystorescue.look import FPS
from daystorescue import scenery
from daystorescue.episode import load
from daystorescue.plates import contact_sheet, dhash, find_bars, fit, hamming, import_plate, near_duplicates, trim_bars
from daystorescue.render import cam_box, frame

ROOT = Path(__file__).resolve().parent.parent


def _script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


painted = _script("painted")
plate_qa = _script("plate_qa")

SCRIPT = """# Test episode

Intro text that is not narration.

## 0. Cold open (0:00–0:20)

> A man is standing in a canyon. [NBC][TIME]
>
> He will stand there for six days. [AP-R]

## 1. The plan — DAY 1 (0:20–1:00)

> Saturday, the twenty-sixth of April. [CNN]
>
> He leaves his truck at a trailhead, rides his bike about fifteen miles across the desert, and walks. [OUT]

## 2. The wait — DAYS 3–4 (1:00–2:00)

> Monday. Day three. [OUT]

## 3. Day five (2:00–3:00)

> Wednesday. [OUT]

## Sources

> not narration
"""


def _painting(seed: int, size=(1344, 768)) -> Image.Image:
    """A busy, non-uniform test picture (random blobs) so hashes and bar detection have something to see."""
    rng = np.random.default_rng(seed)
    a = rng.integers(40, 230, (12, 21, 3), dtype=np.uint8)
    return Image.fromarray(a).resize(size, Image.BICUBIC)


# -- script and planning -----------------------------------------------------------------------------

def test_parse_script_lines_chapters_and_days():
    lines, chapters = painted.parse_script(SCRIPT)
    assert lines[0] == "A man is standing in a canyon."
    assert lines[1] == "He will stand there for six days."
    assert chapters[5] == {"name": "Day five", "day": 5}
    assert len(lines) == 6  # the blank ">" lines and the Sources section are skipped
    assert chapters[0] == {"name": "Cold open", "day": None}
    assert chapters[2] == {"name": "The plan", "day": 1}
    assert chapters[4] == {"name": "The wait", "day": 3}
    assert painted.chapter_of(3, chapters)["name"] == "The plan"


@pytest.mark.parametrize("dur", [2.0, 3.0, 4.4, 6.0, 7.3, 9.6, 13.7, 22.0, 40.0])
def test_frames_for_keeps_each_frame_between_3_and_6_seconds(dur):
    n = painted.frames_for(dur)
    assert n >= 1
    if dur >= 3:
        assert 3.0 <= dur / n <= 6.0


def test_split_by_weight():
    assert painted.split(1.0, 2) == [0.0, 0.5]
    assert painted.split(1.0, 3, [2, 1, 1]) == [0.0, 0.5, 0.75]


def test_silent_timing_comes_from_the_loader():
    lines, _ = painted.parse_script(SCRIPT)
    durs = painted.shot_durations(lines, {"engine": "kokoro"}, 0.6, 0.6, voiced=False)
    assert len(durs) == len(lines) and all(d > 0 for d in durs)
    assert durs[3] > durs[2]  # the longer line gets the longer shot


# -- building ----------------------------------------------------------------------------------------

def _shotlist(**kw):
    frames = [
        {"line": 0, "plate": "t/a", "beat": "establishing", "setting": "desert", "prompt": "wide desert", "label": "UTAH"},
        {"line": 1, "plate": "t/b", "beat": "silhouette", "prompt": "a silhouette", "transition": "cut"},
        {"line": 1, "plate": "t/c", "beat": "title", "prompt": "night", "title": "127 HOURS", "transition": "time"},
        {"line": 2, "plate": "t/a", "beat": "environment", "prompt": "sunrise", "day_sub": "SATURDAY", "camera": "pan_left"},
        {"line": 3, "plate": "t/b", "beat": "hands", "prompt": "gear", "particles": ["snow", {"type": "motes", "n": 5}]},
    ]
    sl = {"script": "x.md", "lines": [0, 3], "title": "T", "chapters": {0: "The canyon"}, "frames": frames}
    sl.update(kw)
    return sl


def test_build_makes_one_shot_per_line_with_frames():
    doc, _ = painted.build(_shotlist(), SCRIPT)
    shots = doc["shots"]
    assert len(shots) == 4
    assert [len(s["frames"]) for s in shots] == [1, 2, 1, 1]
    assert [f["from"] for f in shots[1]["frames"]] == [0.0, 0.5]
    for s in shots:  # painted frames never carry stick figures
        assert not {"actors", "crowds", "crowd"} & set(s)


def test_build_chapters_days_note_and_transitions():
    shots = painted.build(_shotlist(), SCRIPT)[0]["shots"]
    assert shots[0]["chapter"] == "The canyon" and shots[2]["chapter"] == "The plan"
    assert "day" not in shots[0] and shots[2]["day"] == 1 and shots[2]["day_sub"] == "SATURDAY"
    note = shots[0]["props"][0]
    assert note["type"] == "note" and note["text"] == "Dramatized illustrations" and note["end"] <= 8
    assert not any("props" in s for s in shots[1:])  # the note is on the first shot only
    b, c = shots[1]["frames"]
    assert b["fade"] == 0.0 and c["fade"] > 0.5  # cut on the hard beat, slow dissolve for the time jump
    t = next(p for p in c["props"] if p["type"] == "title")
    assert c["dim"] < 1 and t["text"] == "127 HOURS" and t["start"] >= c["fade"]  # titles wait for the dissolve
    assert shots[2]["frames"][0]["camera"] == {"move": "pan_left"}
    assert shots[1]["frames"][0]["camera"] == {"move": "tilt_up"}  # the beat's default move


def test_build_line_can_override_the_chapter_day():
    sl = _shotlist()
    sl["frames"][4]["day"] = 2
    shots = painted.build(sl, SCRIPT)[0]["shots"]
    assert shots[2]["day"] == 1 and shots[3]["day"] == 2


def test_build_particles_labels_and_settings():
    shots = painted.build(_shotlist(), SCRIPT)[0]["shots"]
    p0 = shots[0]["frames"][0]["props"]
    assert {p["type"] for p in p0} == {"haze", "motes", "label"}
    assert all(p["front"] for p in p0 if p["type"] != "label")
    lab = next(p for p in p0 if p["type"] == "label")
    assert lab["text"] == "UTAH" and lab["y"] > 500  # fact labels sit low, clear of the day badge
    p3 = shots[3]["frames"][0]["props"]
    assert [p["type"] for p in p3] == ["snowfall", "motes"]


def test_build_rejects_a_line_without_frames():
    sl = _shotlist(lines=[0, 4])
    with pytest.raises(ValueError, match="line 4"):
        painted.build(sl, SCRIPT)


def test_build_warns_about_frames_outside_3_to_6_seconds():
    _, warnings = painted.build(_shotlist(), SCRIPT, durations=[4.5, 4.0, 4.5, 14.0])
    assert any(w.startswith("line 1 ") for w in warnings)  # two frames in 4 s
    assert any(w.startswith("line 3 ") for w in warnings)  # one frame for 14 s
    assert not any(w.startswith("line 0 ") for w in warnings)


def test_prompts_carry_the_style_suffix_and_policy():
    fr = {"prompt": "a climber on a ridge", "beat": "behind"}
    p = painted.full_prompt(fr)
    assert p.startswith("a climber on a ridge.") and "face not visible" in p
    assert "Cinematic digital painting" in p and "no text" in p
    bad = _shotlist()
    bad["frames"][0]["prompt"] = "portrait of the man"
    bad["frames"][1]["actors"] = [{}]
    problems = painted.check_policy(bad)
    assert any("frame 1" in p for p in problems) and any("frame 2" in p for p in problems)
    assert painted.check_policy(_shotlist()) == []


def test_ep06_shot_list_builds_and_follows_policy():
    sl = yaml.safe_load((ROOT / "episodes" / "ep06-shots.yaml").read_text())
    assert painted.check_policy(sl) == []
    for fr in sl["frames"]:
        assert (ROOT / "plates" / f"{fr['plate']}.jpg").exists()


# -- rendering painted frames ----------------------------------------------------------------------

@pytest.fixture
def plates(tmp_path, monkeypatch):
    d = tmp_path / "plates"
    for i, n in enumerate(("a", "b", "c")):
        import_plate_path = d / "t" / f"{n}.jpg"
        import_plate_path.parent.mkdir(parents=True, exist_ok=True)
        fit(_painting(i)).save(import_plate_path)
    monkeypatch.setattr(scenery, "PLATES", d)
    scenery.plate_image.cache_clear()
    yield d
    scenery.plate_image.cache_clear()


def test_painted_episode_renders_every_frame_and_dissolve(plates, tmp_path):
    doc, _ = painted.build(_shotlist(), SCRIPT)
    p = tmp_path / "ep.yaml"
    p.write_text(yaml.safe_dump(doc))
    ep = load(p, tmp_path / "cache", tmp_path / "models", silent=True)
    s1 = ep.shots[1]
    a = np.asarray(frame(ep, s1.start - 0.05), dtype=np.float32)  # shot 0's frame, just before the cut
    b = np.asarray(frame(ep, s1.start + 0.05), dtype=np.float32)  # shot 1's first frame (transition: cut)
    assert np.abs(a - b).mean() > 10  # a cut changes the picture at once
    mid = (s1.start + s1.end) / 2  # then a slow dissolve (a time jump) into the title frame
    x = np.asarray(frame(ep, mid + 0.3), dtype=np.float32)
    y = np.asarray(frame(ep, mid + 0.9), dtype=np.float32)
    z = np.asarray(frame(ep, mid + 1.5), dtype=np.float32)
    assert x.shape == (1080, 1920, 3) and np.abs(x - y).mean() > 1 and np.abs(y - z).mean() > 1
    s0 = ep.shots[0]
    for s in ep.shots:
        for t in np.linspace(s.start, s.end - 0.01, 4):
            frame(ep, float(t))
    assert s0.spec["props"][0]["type"] == "note"


def test_a_clip_never_opens_on_a_dissolve(plates, tmp_path):
    from daystorescue.render import clean_entry, entry_dissolves
    doc, _ = painted.build(_shotlist(), SCRIPT)
    p = tmp_path / "ep.yaml"
    p.write_text(yaml.safe_dump(doc))
    ep = load(p, tmp_path / "cache", tmp_path / "models", silent=True)
    s1 = ep.shots[1]
    t = (s1.start + s1.end) / 2 + 0.3  # part-way through the slow dissolve into the title frame
    late = (s1.start + s1.end) / 2 + 1.5  # after it
    assert entry_dissolves(ep, t) and not entry_dissolves(ep, late)
    fades = [fr.get("fade") for s in ep.shots for fr in s.spec["frames"]]
    mixed = np.asarray(frame(ep, t), dtype=np.float32)
    with clean_entry(ep, t):
        clean = np.asarray(frame(ep, t), dtype=np.float32)
        settled = np.asarray(frame(ep, late), dtype=np.float32)
    assert np.abs(clean - settled).mean() < np.abs(mixed - settled).mean()  # the new picture only
    assert [fr.get("fade") for s in ep.shots for fr in s.spec["frames"]] == fades  # the episode keeps its dissolve


def test_render_range_opens_on_the_clean_picture(plates, tmp_path):
    import subprocess
    from daystorescue.render import clean_entry, render_range
    doc, _ = painted.build(_shotlist(), SCRIPT)
    p = tmp_path / "ep.yaml"
    p.write_text(yaml.safe_dump(doc))
    ep = load(p, tmp_path / "cache", tmp_path / "models", silent=True)
    s1 = ep.shots[1]
    t = int(((s1.start + s1.end) / 2 + 0.3) * FPS) / FPS + 1e-4
    out = render_range(ep, tmp_path / "clip.mp4", t, t + 0.2)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(out), "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    got = np.frombuffer(raw, np.uint8).reshape(1080, 1920, 3).astype(np.float32)
    mixed = np.asarray(frame(ep, t), dtype=np.float32)
    with clean_entry(ep, t):
        clean = np.asarray(frame(ep, t), dtype=np.float32)
    assert np.abs(got - clean).mean() < np.abs(got - mixed).mean() / 2


def test_camera_moves_push_and_drift():
    w0 = cam_box({"move": "push_in"}, 0.0, 5.0, 0.0)[2]
    w1 = cam_box({"move": "push_in"}, 5.0, 5.0, 0.0)[2]
    assert w1 < w0  # pushing in shows less of the plate
    p0 = cam_box({"move": "pull_out"}, 0.0, 5.0, 0.0)[2]
    p1 = cam_box({"move": "pull_out"}, 5.0, 5.0, 0.0)[2]
    assert p1 > p0 and p1 == pytest.approx(1280)
    l0 = cam_box({"move": "pan_left"}, 0.0, 5.0, 0.0)
    l1 = cam_box({"move": "pan_left"}, 5.0, 5.0, 0.0)
    assert l1[0] < l0[0] and l0[0] + l0[2] <= 1280 and l1[0] >= 0
    d = cam_box({"push": 0.08, "drift": [0, 40]}, 5.0, 5.0, 0.0)
    assert d[1] + d[3] <= 720 + 1e-6
    assert cam_box({}, 0.0, 5.0, 0.0) == (0.0, 0.0, 1280.0, 720.0)  # the old default still starts wide


def test_new_props_draw():
    img = Image.new("RGBA", (1280, 720), (90, 60, 40, 255))
    from daystorescue.look import draw
    d = draw(img)
    for lt in (0.0, 0.7, 3.0, 9.0):
        scenery.note(img, d, lt)
        scenery.flicker(img, d, lt)
        scenery.motes(img, d, lt)
        scenery.haze(img, d, lt)
        scenery.label(img, d, lt, text="X", start=1.0, end=4.0, fade=0.5)
        scenery.title(img, d, lt, text="X", start=1.0, end=4.0)
    assert scenery._fade_in_out(0.5, 0.6, start=1.0) == 0.0
    assert scenery._fade_in_out(5.0, 0.6, start=1.0, end=4.0) == 0.0
    assert scenery._fade_in_out(2.0, 0.6, start=1.0, end=4.0) == 1.0


# -- plate QA ---------------------------------------------------------------------------------------

def _letterboxed(seed=1, top=40, bottom=56, right=0, color=(0, 0, 0)):
    im = _painting(seed).copy()
    w, h = im.size
    blank = Image.new("RGB", (w, 1), color)
    for y in list(range(top)) + list(range(h - bottom, h)):
        im.paste(blank, (0, y))
    if right:
        im.paste(Image.new("RGB", (right, h), color), (w - right, 0))
    return im


def test_find_and_trim_letterbox_bars():
    im = _letterboxed(top=40, bottom=56, right=30)
    l, t, r, b = find_bars(im)
    assert l == 0 and t == 40 and b == 56 and r == 30
    out = trim_bars(im)
    assert find_bars(out) == (0, 0, 0, 0)
    assert find_bars(_painting(2)) == (0, 0, 0, 0)
    assert find_bars(_letterboxed(top=30, bottom=30, color=(255, 255, 255)))[1] == 30  # white bars too


def test_fit_and_import(tmp_path):
    assert fit(_painting(3, (1344, 768))).size == (1280, 720)
    assert fit(_painting(3, (1024, 1024))).size == (1280, 720)
    src = tmp_path / "x.png"
    _letterboxed().save(src)
    r = import_plate(src, tmp_path / "plates" / "ep" / "x.jpg")
    out = Image.open(r["dest"])
    assert out.size == (1280, 720) and out.format == "JPEG" and r["bars"][1] == 40
    assert find_bars(out) == (0, 0, 0, 0)


def test_perceptual_hash_finds_near_duplicates(tmp_path):
    a = _painting(5)
    a.save(tmp_path / "a.png")
    a.resize((640, 360)).point(lambda v: min(255, int(v * 1.08))).save(tmp_path / "a_regraded.png")
    _painting(6).save(tmp_path / "b.png")
    assert hamming(dhash(a), dhash(_painting(6))) > 10
    pairs = near_duplicates(sorted(tmp_path.glob("*.png")))
    assert [(Path(x).name, Path(y).name) for x, y, _ in pairs] == [("a.png", "a_regraded.png")]


def test_contact_sheet(tmp_path):
    items = []
    for i in range(5):
        p = tmp_path / f"{i}.jpg"
        fit(_painting(i)).save(p)
        items.append((p, f"frame {i}"))
    out = contact_sheet(items, tmp_path / "sheet.jpg", cols=3, title="Chapter")
    im = Image.open(out)
    assert im.width > 3 * 480 and im.height > 2 * 270


def test_plate_qa_cli_imports_flags_and_writes_sheets(tmp_path, capsys):
    src = tmp_path / "src"
    src.mkdir()
    _painting(1).save(src / "one.png")
    _painting(1).point(lambda v: min(255, int(v * 1.1))).save(src / "one_again.png")  # regraded: a near-duplicate
    _letterboxed(seed=9).save(src / "two.png")
    rc = plate_qa.main([str(src), "--episode", "epx", "--plates-root", str(tmp_path / "plates"),
                        "--sheets", str(tmp_path / "qa")])
    out = capsys.readouterr().out
    assert rc == 1 and "FLAG one" in out and "trimmed" in out
    assert sorted(p.name for p in (tmp_path / "plates" / "epx").glob("*.jpg")) == ["one.jpg", "one_again.jpg", "two.jpg"]
    assert list((tmp_path / "qa").glob("*.jpg"))
    (tmp_path / "plates" / "epx" / "one_again.jpg").unlink()
    assert plate_qa.main(["--episode", "epx", "--plates-root", str(tmp_path / "plates"), "--sheets", str(tmp_path / "qa")]) == 0


def test_build_inserts_a_silent_pause_after_its_line():
    pause = {"after": 1, "hold": 7, "frames": [{"plate": "t/b", "beat": "title", "title": "A OR B?", "label": "B: HIDE",
                                                "label2": "A: ASK"}]}
    doc, warnings = painted.build(_shotlist(pauses=[pause]), SCRIPT, durations=[4.5, 9.0, 4.5, 4.5])
    shots = doc["shots"]
    assert len(shots) == 5 and "line" not in shots[2] and shots[2]["hold"] == 7.0
    assert "line" in shots[3] and shots[3].get("chapter") == "The plan"  # lines keep their order
    texts = {p["text"] for p in shots[2]["frames"][0]["props"]}
    assert texts == {"A OR B?", "B: HIDE", "A: ASK"}
    assert not warnings  # the timing check still lines up with the narrated shots


def test_build_rejects_a_pause_outside_the_lines():
    with pytest.raises(ValueError, match="pause after line 9"):
        painted.build(_shotlist(pauses=[{"after": 9, "hold": 7, "frames": [{"plate": "t/a"}]}]), SCRIPT)


def test_build_copies_the_dashboard_block():
    dash = {"strict": True, "counter": "DAY", "gauges": ["FOOD"],
            "keys": [{"at": 0, "day": 1, "levels": {"FOOD": {"level": 0, "says": "none"}}, "fact": "x [1]"}]}
    assert painted.build(_shotlist(dashboard=dash), SCRIPT)[0]["dashboard"] == dash
    assert "dashboard" not in painted.build(_shotlist(), SCRIPT)[0]
