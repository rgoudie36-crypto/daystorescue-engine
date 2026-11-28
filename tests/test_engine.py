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
