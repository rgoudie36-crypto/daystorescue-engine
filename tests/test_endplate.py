"""No-network tests for the NEXT CLOCK end plate (daystorescue/endplate.py): the block's rules, the fixed end-screen
layout (card, video slot, Subscribe circle, player controls), the stopped counter, and how an episode carries it."""

import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
import pytest
import yaml

from daystorescue import dashboard, endplate, render
from daystorescue.episode import load
from daystorescue.look import H, OUT_H, OUT_W, W

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

BLOCK = {"plate": "ep09/001_fjord_wide", "hold": 20, "ask": True, "header": "NEXT CLOCK · 28 DEC",
         "title": "The Stolpas", "when": "29 DEC 1992 · NORTHWEST NEVADA",
         "teaser": "A snow cave, a five-month-old, and a long walk out",
         "line": "The next clock starts in the Nevada snow. If you want to be there for day one, subscribe."}
DASH = {"strict": True, "counter": "DAY", "day1": "1960-01-18", "gauges": ["FOOD"],
        "keys": [{"at": 0, "day": 48, "levels": {"FOOD": {"level": 0, "says": "x"}}, "fact": "a"},
                 {"at": 1.0, "day": 49, "fact": "b"}, {"at": 2.0, "hide": True, "fact": "c"}]}


def _script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _overlap(a, b) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


# -- the block --------------------------------------------------------------------------------------

def test_a_full_block_passes():
    assert endplate.check(BLOCK) == []


@pytest.mark.parametrize("change, why", [
    ({"title": ""}, "title"), ({"line": None}, "line"), ({"plate": ""}, "plate"),
    ({"hold": 3}, "hold"), ({"hold": 40}, "hold"),
    ({"teaser": "x" * 61}, "teaser"),
    ({"ask": False}, "subscribe"),                                          # an ask-free arm must not ask
    ({"line": "The next clock starts in the Nevada snow."}, "subscribe"),  # the ask arm must
])
def test_bad_blocks_are_refused(change, why):
    problems = endplate.check({**BLOCK, **change})
    assert problems and any(why in p for p in problems), problems


def test_episode_ten_block_is_valid_and_in_the_ask_arm():
    sl = yaml.safe_load((ROOT / "episodes" / "ep10-t36-shots.yaml").read_text())
    assert endplate.check(sl["endplate"]) == []
    assert sl["endplate"]["ask"] is True and "subscribe" in sl["endplate"]["line"].lower()  # experiment 16


# -- the fixed end-screen layout --------------------------------------------------------------------

def test_card_video_slot_and_subscribe_circle_never_overlap_and_clear_the_controls():
    boxes = [endplate.CARD_BOX, endplate.VIDEO_BOX, endplate.SUBSCRIBE_BOX]
    for i, a in enumerate(boxes):
        assert 0 <= a[0] < a[2] <= W and 0 <= a[1] < a[3] <= endplate.SAFE_BOTTOM, a
        for b in boxes[i + 1:]:
            assert not _overlap(a, b), (a, b)
    vx0, vy0, vx1, vy1 = endplate.VIDEO_BOX
    assert (vx1 - vx0) / (vy1 - vy0) == pytest.approx(16 / 9, rel=0.01)  # a video element's shape
    sx0, sy0, sx1, sy1 = endplate.SUBSCRIBE_BOX
    assert sx1 - sx0 == sy1 - sy0  # a circle


def test_card_text_fits_inside_its_box():
    rows, bottom = endplate.card_layout(BLOCK)
    assert bottom <= endplate.CARD_BOX[3]
    x0, _, x1, _ = endplate.CARD_BOX
    from PIL import Image, ImageDraw
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    for text, f, _, _ in rows:
        assert x0 + 36 + d.textlength(text, font=f) <= x1 - 10, text


def _layer(lt, counter=("DAY 49", "6 MAR 1960")):
    return np.asarray(endplate.overlay((OUT_W, OUT_H), BLOCK, lt, counter))


def test_nothing_is_drawn_in_the_element_slots_or_over_the_player_controls():
    a = _layer(BLOCK["hold"] - 1.0)[..., 3]
    k = OUT_W / W
    vx0, vy0, vx1, vy1 = (round(v * k) for v in endplate.VIDEO_BOX)
    assert a[vy0:vy1, vx0:vx1].max() == 0
    assert a[round(endplate.SAFE_BOTTOM * k):, :].max() == 0
    cx, cy, r = endplate.circle()
    yy, xx = np.mgrid[0:OUT_H, 0:OUT_W]
    inside = np.hypot(xx / k - cx, yy / k - cy) < r - 4  # the ring sits on the edge; the circle itself stays clear
    assert a[inside].max() == 0
    ring = np.abs(np.hypot(xx / k - cx, yy / k - cy) - r) < 1.5
    assert a[ring].mean() > 100  # ... and the ring is there to aim at


def test_the_leader_line_runs_from_under_the_counter_to_the_circle_edge():
    (sx, sy), (ex, ey) = endplate.leader(120)
    cx, cy, r = endplate.circle()
    assert sy > 120
    assert math.hypot(ex - cx, ey - cy) == pytest.approx(r, abs=0.5)
    assert ey < cy  # it meets the circle from above
    before = _layer(endplate.T_LEADER - 0.05)[..., 3].astype(bool).sum()
    after = _layer(endplate.T_LEADER + endplate.LEADER_DRAW + 0.5)[..., 3].astype(bool).sum()
    assert after > before  # the line (and ring) draw in after the card


def _gold_share(img):
    k = OUT_W / W
    box = img[int(30 * k):int(90 * k), int(50 * k):int(200 * k), :3].reshape(-1, 3).astype(int)
    alpha = img[int(30 * k):int(90 * k), int(50 * k):int(200 * k), 3].reshape(-1)
    text = (box.sum(axis=1) > 450) & (alpha > 200)  # bright counter text
    gold = text & (box[:, 2] < 120)
    return gold.sum() / max(1, text.sum())


def test_the_counter_stops_and_turns_from_white_to_gold():
    assert _gold_share(_layer(0.0)) < 0.2
    assert _gold_share(_layer(endplate.T_GOLD + endplate.TURN + 0.2)) > 0.8


def test_the_stopped_counter_comes_from_the_dashboard():
    d = dashboard.build(DASH, dashboard.seconds)
    assert endplate.stopped_counter({}, d) == ("DAY 49", "6 MAR 1960")
    assert endplate.stopped_counter({"counter": "HOUR 133", "date": "X"}, d) == ("HOUR 133", "X")
    assert endplate.stopped_counter({}, None) == (None, None)


# -- in an episode ----------------------------------------------------------------------------------

def _episode(tmp_path, extra) -> Path:
    data = {"title": "t", "voice": {"engine": "silent"}, "lead": 0.0, "gap": 0.5,
            "shots": [{"line": "Day forty-nine. They have one boot left.", "frames": [{"from": 0, "plate": "ep09/001_fjord_wide"}]},
                      {"line": "That was day forty-nine.", "frames": [{"from": 0, "plate": "ep09/002_cutter_anchor"}]}],
            "dashboard": DASH, **extra}
    p = tmp_path / "ep10-test.yaml"
    p.write_text(yaml.safe_dump(data, allow_unicode=True))
    return p


def test_without_a_block_the_episode_is_unchanged(tmp_path):
    ep = load(_episode(tmp_path, {}), tmp_path, tmp_path, silent=True)
    assert len(ep.shots) == 2 and not any(s.spec.get("endplate") for s in ep.shots)


def test_the_end_plate_follows_the_story_and_holds_for_its_length(tmp_path):
    ep = load(_episode(tmp_path, {"endplate": BLOCK}), tmp_path, tmp_path, silent=True)
    story, plate = ep.shots[1], ep.shots[2]
    assert plate.spec["endplate"]["title"] == "The Stolpas"
    assert plate.start >= story.line_end  # never over the story's last line
    assert plate.line_start - plate.start == pytest.approx(1.2 + 0.25, abs=0.01)  # a beat of silence first
    assert ep.duration == pytest.approx(plate.start + 20, abs=0.01)
    assert ep.duration - plate.line_end > 5  # room left for the end-screen elements after the voice
    assert plate.end == pytest.approx(ep.duration)


def test_the_line_is_in_the_captions_and_the_frame_draws(tmp_path):
    p = _episode(tmp_path, {"endplate": BLOCK})
    ep = load(p, tmp_path, tmp_path, silent=True)
    srt = render.write_srt(ep, tmp_path / "x.srt").read_text().lower()
    assert "subscribe" in srt
    img = np.asarray(render.frame(ep, ep.duration - 1.0))
    plain = np.asarray(render.frame(load(_episode(tmp_path, {}), tmp_path, tmp_path, silent=True), 3.0))
    assert img.shape == plain.shape
    k = OUT_W / W
    vx0, vy0, vx1, vy1 = (round(v * k) for v in endplate.VIDEO_BOX)
    assert img[vy0:vy1, vx0:vx1].mean() < 0.6 * 255  # the painted frame is dimmed behind the elements


def test_a_bad_block_stops_the_load(tmp_path):
    with pytest.raises(ValueError, match="title"):
        load(_episode(tmp_path, {"endplate": {**BLOCK, "title": ""}}), tmp_path, tmp_path, silent=True)


def test_the_builder_copies_the_block_and_the_voice_pack_carries_its_line(tmp_path):
    painted = _script("painted")
    script = "## 0. Cold open\n\n> One line.\n"
    sl = {"frames": [{"line": 0, "plate": "ep09/001_fjord_wide", "beat": "environment", "prompt": "sea"}], "endplate": BLOCK}
    doc, _ = painted.build(sl, script)
    assert doc["endplate"] == BLOCK
    voice_pack = _script("voice_pack")
    ep = tmp_path / "ep.yaml"
    ep.write_text(yaml.safe_dump({**doc, "voice": painted.NARRATOR}, allow_unicode=True))
    clips = voice_pack.episode_clips(ep, tmp_path)
    assert len(clips) == 2  # the story's line and the end plate's
    from daystorescue import tts_elevenlabs as el
    s = el.Settings.from_opts(painted.NARRATOR["voice_id"], {k: v for k, v in painted.NARRATOR.items()
                                                             if k not in ("engine", "voice_id")})
    assert clips[-1] == el.clip_path(tmp_path, BLOCK["line"], s)
