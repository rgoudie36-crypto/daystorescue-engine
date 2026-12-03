"""No-network tests: rig rules, keyed values, episode timing, and a short silent render."""

import math
import shutil
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

from daystorescue.episode import at, is_keyed, load
from daystorescue.render import frame, render
from daystorescue.rig import figure, walk_pose

ROOT = Path(__file__).resolve().parent.parent
PROOF = ROOT / "episodes" / "chile-mine-proof.yaml"


@pytest.mark.parametrize("phase", [i * math.pi / 8 for i in range(16)])
def test_arms_swing_opposite_the_same_side_leg(phase):
    legs, arms = walk_pose(phase)
    for leg, arm in zip(legs, arms):
        if abs(leg.upper) > 0.05:
            assert math.copysign(1, leg.upper) != math.copysign(1, arm.upper)


@pytest.mark.parametrize("phase", [i * math.pi / 8 for i in range(16)])
def test_elbows_bend_forward_and_knees_bend_back(phase):
    legs, arms = walk_pose(phase)
    for arm in arms:
        assert arm.lower >= arm.upper
    for leg in legs:
        assert leg.lower <= leg.upper


@pytest.mark.parametrize("pose", ["stand", "walk", "sit", "cheer"])
@pytest.mark.parametrize("expr", ["neutral", "shock", "scared", "tired", "happy", "worried"])
def test_every_pose_and_expression_draws(pose, expr):
    img = Image.new("RGB", (400, 400))
    figure(ImageDraw.Draw(img), 200, 380, 300, pose=pose, expr=expr, phase=1.0, face=-1)


def test_keyed_values():
    assert not is_keyed([214, 64, 52]) and not is_keyed(["a", "b"])
    assert at([[0, "a"], [1, "b"]], 0.5) == "a" and at([[0, "a"], [1, "b"]], 1.0) == "b"
    assert at([[0, 0], [2, 10]], 1.0) == pytest.approx(5.0)
    assert at([[0, 0], [2, 10]], 9) == 10


def test_silent_timing_and_frames(tmp_path):
    ep = load(PROOF, tmp_path / "cache", tmp_path / "models", silent=True)
    assert ep.shots[0].start == 0
    for a, b in zip(ep.shots, ep.shots[1:]):
        assert a.end == b.start and a.start < a.end
    for s in ep.shots:
        frame(ep, (s.start + s.end) / 2)


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="needs ffmpeg")
def test_short_render(tmp_path):
    ep = load(PROOF, tmp_path / "cache", tmp_path / "models", silent=True)
    out = render(ep, tmp_path / "x.mp4", limit=1.0)
    assert out.stat().st_size > 1000


def test_motion_clips_load_and_draw():
    from daystorescue.mocap import available, clip, pose_at
    from daystorescue.rig import figure_clip

    names = available()
    assert {"walk", "sit_down", "sit_chair", "crouch", "jump"} <= set(names)
    img = Image.new("RGB", (400, 400))
    for n in names:
        assert len(clip(n)["frames"]) > 5
        for t in (0.0, 0.5, 1.3):
            assert set(pose_at(n, t)) >= {"spine", "thigh_l", "upper_l"}
            figure_clip(ImageDraw.Draw(img), 200, 380, 300, n, t, face=-1)


def test_recorded_walk_swings_arms_opposite_the_legs():
    from daystorescue.mocap import clip

    frames = [f for f in clip("walk")["frames"] if abs(f["thigh_l"]) > 0.2]
    opposite = sum(math.copysign(1, f["thigh_l"]) != math.copysign(1, f["upper_l"]) for f in frames)
    assert opposite / len(frames) > 0.8


def test_blend_and_clip_changes():
    from daystorescue.episode import last_change
    from daystorescue.rig import STAND_ANGLES, blend

    assert last_change([[0, None], [2, "walk"]], 1.0) == (None, float("-inf"))
    assert last_change([[0, None], [2, "walk"]], 2.5) == (None, 2)
    assert last_change([[0, "walk"], [3, "jump"]], 3.1) == ("walk", 3)
    walk0 = {**STAND_ANGLES, "thigh_l": 0.5}
    mid = blend(STAND_ANGLES, walk0, 0.5)
    assert mid["thigh_l"] == pytest.approx((STAND_ANGLES["thigh_l"] + 0.5) / 2)
    assert blend(STAND_ANGLES, walk0, 1.0)["spine"] == pytest.approx(STAND_ANGLES["spine"])


def test_chapters_follow_youtube_rules(tmp_path):
    from daystorescue.render import write_chapters

    ep = load(ROOT / "episodes" / "ep01-chile-mine.yaml", tmp_path / "cache", tmp_path / "models", silent=True)
    out = write_chapters(ep, tmp_path / "c.txt")
    lines = out.read_text().splitlines()
    assert lines[0].startswith("0:00 ") and len(lines) >= 3


def test_day_sub_has_dark_backing():
    """The date under the day badge sits on a dark backing, so it reads over a bright plate."""
    from daystorescue.scenery import day_box

    img = Image.new("RGB", (1280, 720), (250, 250, 250))
    day_box(img, "DAY 1", "SATURDAY 26 APRIL 2003")
    r, g, b = img.getpixel((29, 140))  # inside the backing, below the glyphs
    assert max(r, g, b) < 120
    plain = Image.new("RGB", (1280, 720), (250, 250, 250))
    day_box(plain, "DAY 1")
    assert plain.getpixel((29, 140)) == (250, 250, 250)
