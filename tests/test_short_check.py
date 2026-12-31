"""The finished-Short check finds the faults that people used to catch by eye."""
import importlib.util
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("short_check", Path(__file__).parents[1] / "scripts/short_check.py")
sc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sc)


def film(seconds=8):
    """Moving noise with an amber block where the day counter goes."""
    f = np.random.default_rng(1).integers(60, 200, (seconds * sc.FPS, sc.H, sc.W, 3), dtype=np.uint8)
    f[..., 0] = f[..., 0] // 2  # nothing in the picture itself is amber
    f[:, 18:23, 44:64] = (255, 190, 92)
    return f


def test_a_good_short_passes():
    assert sc.look(film()) == {"black": [], "still": [], "no day counter": []}


def test_a_missing_counter_is_found_with_its_times():
    f = film()
    f[12:24, 15:26, 24:84] = (40, 60, 120)
    assert sc.look(f)["no day counter"] == [(2.0, 4.0)]


def test_only_a_long_black_stretch_counts():
    f = film()
    f[6:8, 26:] = 0      # a third of a second: a cut to black
    f[24:36, 26:] = 0    # two seconds: the video looks stopped
    assert sc.look(f)["black"] == [(4.0, 6.0)]


def test_a_shot_that_does_not_move_is_found():
    f = film()
    f[12:36] = f[12]
    assert sc.look(f)["still"] == [(2.2, 6.0)]
