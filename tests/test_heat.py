"""No-network tests for the Body heat pictures (daystorescue/heat.py) and the Short that pilots them."""

import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import publish  # noqa: E402
import shorts  # noqa: E402
from daystorescue import gait, heat, heat_ep11_sled as sled, heat_ep11_walk as walk  # noqa: E402

WARM = (np.array(heat.GLOW), np.array(heat.GLOW2))


R = heat.RES


class Body:
    """A stand-in for a Figure: any mask, placed on a layer."""

    def __init__(self, mask, at=(300, 700), floor=None):
        self.body, self.at, self.scale, self.floor = mask, at, R, floor


def trousers():
    m = Image.new("L", (360, 630), 0)
    d = ImageDraw.Draw(m)
    d.rectangle([0, 0, 360, 240], fill=255)
    d.rectangle([0, 240, 120, 630], fill=255)
    d.rectangle([240, 240, 360, 630], fill=255)
    return m


def whole(figs, lee=0.0, deep=60, **k):
    w = heat.warmth(figs, lee, deep, **k)
    return np.asarray(w.masks()[0]) > 128, w.at


def test_the_glow_wraps_the_sheltered_side_and_the_top_and_leaves_the_windward_side_and_the_legs_cold():
    a, (x0, y0) = whole([Body(trousers())])  # the wind blows to the right
    row = a[700 + 120 - y0]
    lee, windward = row[300 + 363 - x0:].sum(), row[:300 - 2 - x0].sum()
    top = a[:700 - 2 - y0, 300 + 180 - x0].sum()
    assert 50 < lee < 130 and top > 0.5 * lee and windward == 0
    legs = a[700 + 300 - y0:700 + 600 - y0, 300 + 135 - x0:300 + 225 - x0]
    assert legs.mean() < 0.02


def test_the_glow_thins_smoothly_towards_the_wind():
    m = Image.new("L", (400, 400), 0)
    ImageDraw.Draw(m).ellipse([0, 0, 399, 399], fill=255)
    a, (x0, y0) = whole([Body(m)])
    cx, cy = 500 - x0, 900 - y0
    r = np.arange(203, 330)
    deep = [a[(cy + r * np.sin(t)).astype(int), (cx + r * np.cos(t)).astype(int)].sum() for t in np.radians(range(-45, -200, -5))]
    assert deep[0] > 50 and deep[-1] == 0
    assert max(abs(p - q) for p, q in zip(deep, deep[1:])) < 16  # no step anywhere on the way round


def test_nothing_glows_below_the_snow_a_figure_stands_in():
    a, (_, y0) = whole([Body(trousers(), floor=700 + 450)])
    assert not a[700 + 460 - y0:].any()


def test_two_glows_meet_only_when_joined():
    m = Image.new("L", (180, 450), 255)
    pair = [Body(m, (300, 700)), Body(m, (578, 700))]

    def bridged(join):
        a, (x0, y0) = whole(pair, join=join)
        return a[925 - y0, 483 - x0:575 - x0].mean()

    assert bridged(1.0) > bridged(0.0)


def test_layers_move_by_their_distance_and_to_the_sub_pixel():
    v = heat.View(10, 0, 1.0)
    assert [v.place(500, 900, d)[0] for d in (0, .5, 1)] == [500, 495, 490]
    layer = heat.sheet()
    heat.ink(layer, heat.Cut().poly([(400, 800), (600, 800), (600, 1000), (400, 1000)]), heat.GLOW)
    layer = heat.finished(layer)

    def edge(x):
        im, _ = heat.shown(layer, heat.View(x), 1.0)
        return np.asarray(im)[900, :, 3].sum() / 255, np.asarray(im)[900, :500, 3].sum() / 255

    left = [edge(x / 4)[1] for x in range(5)]
    assert np.allclose(np.diff(left), 0.25, atol=0.08)


@pytest.mark.parametrize("i", range(len(walk.SHOTS)))
def test_every_picture_is_bright_enough_carries_a_little_warmth_and_never_shows_a_layer_s_edge(i):
    s = walk.SHOTS[i][1]()
    for view in (s.a, s.b):
        for part in s.parts[:1]:  # the farthest sheet always covers the frame
            im, at = heat.shown(part.im, view, part.depth, part.at)
            assert at == (0, 0) and im.size == (heat.W, heat.H) and im.split()[3].getextrema()[0] == 255
    im = s.frame(1.0, 0.4)
    assert im.size == (heat.W, heat.H)
    pic = np.asarray(im)[600:1500].astype(int)
    assert heat.lstar(im)[600:1500].mean() > 28
    warm = np.minimum(*(np.abs(pic - c).sum(-1) for c in WARM)) < 60
    assert 0.0004 < warm.mean() < 0.15
    sky = pic[:40, 20:200].reshape(-1, 3).mean(0)  # only the last two pictures leave the blue family
    assert (sky[0] / sky[2] > 0.75) == (i >= len(walk.SHOTS) - 2)


def test_a_sheet_leaves_no_rim_where_it_matches_what_is_behind_it():
    patch = heat.sheet()
    heat.ink(patch, heat.Cut().ell(500, 1000, 200, 150), heat.CREAM)
    out = Image.new("RGB", (heat.W, heat.H), heat.CREAM)
    heat.over(out, *heat.shown(heat.finished(patch), heat.View(3.3, 1.7, 1.03), 1.0))
    assert np.abs(np.asarray(out).astype(int) - heat.CREAM).max() <= 3


def test_the_camera_moves_evenly():
    k = [0.45 * u + 0.55 * walk.ease(u) for u in np.linspace(0, 1, 61)]
    step = np.diff(k)
    assert step.min() > 0 and np.abs(np.diff(step)).max() < 0.15 * step.max()


def test_wind_moves_cloth_smoothly_and_the_glow_with_it():
    m = Image.new("L", (400, 400), 0)
    ImageDraw.Draw(m).rectangle([0, 0, 200, 399], fill=255)
    at, cloth = (round((300 + heat.PAD) * R), round((800 + heat.PAD) * R)), ((430, 930, 90, 90, 12, 0.0),)
    edge = [np.asarray(heat.bend(m, at, t / 24, cloth), float).sum(1) / 255 for t in range(48)]
    move = np.array(edge) - 201
    assert 4 < np.abs(move).max() < 12 * R  # it can be seen, and it stays within its reach
    assert np.abs(np.diff(move, axis=0)).max() < 5  # from frame to frame
    assert np.abs(np.diff(move[:, 2:-2], axis=1)).max() < 1  # along the edge: no tear
    assert np.abs(move[:, [0, 399]]).max() < 0.5  # still at the rim
    assert heat.bend(m, at, 1.0, ()) is m


def test_the_wind_never_jumps_or_turns_round():
    t = np.linspace(0, 6, 600)
    g = np.array([heat.gust(x, 0.7) for x in t])
    way = np.array([heat.blown(x, 0.7) for x in t])
    assert g.min() > 0.2 and way[0] == 0
    assert np.allclose(np.gradient(way, t)[1:-1], g[1:-1], atol=0.01)


def test_breath_starts_small_at_the_mouth_and_is_gone_before_the_next():
    puffs = heat.Puffs(400, 900, (255, 255, 255), drift=(200, -50), every=3.2, out=0.8, life=1.5)

    def seen(t):
        im = Image.new("RGB", (heat.W, heat.H))
        puffs.draw(im, t, heat.View())
        a = np.asarray(im)[..., 0].astype(float)
        return a.sum(), (a.sum(0) @ np.arange(heat.W)) / max(a.sum(), 1), a.max()

    assert seen(0.2)[1] < 440 and seen(1.6)[1] > 500
    assert seen(1.0)[2] < 240  # never a solid shape
    assert seen(3.1)[0] < 0.02 * seen(1.0)[0]


@pytest.mark.parametrize("i", range(len(walk.SHOTS)))
def test_every_picture_has_a_camera_move_that_can_be_seen_and_no_sheet_ends_inside_the_frame(i):
    s = walk.SHOTS[i][1]()
    grow = max(s.a.zoom, s.b.zoom) / min(s.a.zoom, s.b.zoom)
    assert grow > 1.08 or abs(s.a.x - s.b.x) > 0.08 * heat.W
    full = round((heat.W + 2 * heat.PAD) * R)
    for part in (q for q in s.parts if isinstance(q, walk.Layer) and q.im.width >= full - 2):
        for v in (s.a, s.b):
            assert v.place(-heat.PAD, 0, part.depth)[0] <= 0
            assert v.place(heat.W + heat.PAD, heat.H + heat.PAD, part.depth)[0] >= heat.W
            assert v.place(0, heat.H + heat.PAD, part.depth)[1] >= heat.H


def test_cuts_follow_the_trimmed_lead():
    spans = walk.cuts(27.2, 0.1)
    assert spans[0][0] == 0 and spans[-1][1] == 27.2
    assert spans[1][0] == pytest.approx(walk.SHOTS[1][0] - 0.1)
    assert all(1.2 < b - a < 3.5 for a, b in spans)


def test_the_queue_gives_the_look_to_two_shorts_and_the_rest_keep_gold():
    q = publish.load_queue()
    using = {i.id: publish.short_options(i)[-4:] for i in q.items if i.get("pictures") or i.get("accent")}
    assert using == {f"short-ep11-{k}": ["--pictures", f"ep11_{k}", "--accent", "cream"] for k in ("walk", "sled")}
    assert q.by_id("short-ep11-sled").publish_at > q.by_id("short-ep11-walk").publish_at  # the pilot is read first
    assert shorts.GOLD == shorts.ACCENTS["gold"] == (250, 196, 46)


@pytest.mark.parametrize("bad", [["--accent", "teal"], ["--pictures", "../x"], ["--pictures", "nothing"]])
def test_unknown_options_stop_before_any_work(bad, tmp_path):
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "shorts.py"), "x", "0-1", "HOOK", str(tmp_path / "o.mp4"), *bad],
                       capture_output=True, text=True)
    assert r.returncode != 0 and "--" in r.stderr


@pytest.mark.parametrize("take", [gait.HAUL, gait.WADE, gait.HERS])
def test_a_planted_foot_never_slides_and_every_step_leaves_one_print(take):
    n = np.arange(take.frames)
    for off in (0.0, .5):
        spots = {}
        for i in n:
            ph = take.phase(i) + off
            if ph % 1 < gait.ON_GROUND:
                spots.setdefault(int(ph // 1), []).append(take.way(i) + gait.foot(ph, take.step)[0])
        assert spots and all(max(v) - min(v) < 0.002 for v in spots.values())  # metres
    ahead = sorted(p[2] for p in take.prints())
    assert np.allclose(np.diff(ahead), take.step)


@pytest.mark.parametrize("take", [gait.HAUL, gait.WADE, gait.HERS])
def test_the_walk_sags_and_pushes_but_never_stops_or_goes_back(take):
    v = np.diff([take.way(i) for i in range(take.frames)])
    assert v.min() > 0 and v.max() / v.min() > 1.5
    lag = [take.way(i) - take.camera(i) for i in range(take.frames)]
    assert max(map(abs, lag)) < 0.25  # they stay in the picture


def test_every_frame_of_every_take_is_drawn():
    for who, take in sled.TAKES.items():
        for i in range(take.frames):
            for name in (f"{i:03d}", f"t{i:03d}"):
                assert (heat.ASSETS / "ep11-sled" / who / f"{name}.png").exists()


@pytest.mark.parametrize("i", range(len(sled.SHOTS)))
def test_the_family_s_pictures_are_bright_carry_a_little_warmth_and_stay_inside_their_take(i):
    s = sled.SHOTS[i][1]()
    end = (sled.SHOTS[i + 1][0] if i + 1 < len(sled.SHOTS) else 29.04) - sled.SHOTS[i][0]
    for w in (q for q in s.parts if isinstance(q, sled.Walker) and q.who != "zip"):
        assert w.first + end * sled.FPS <= w.take.frames  # nobody freezes in mid-step
    im = s.frame(1.0, 0.4)
    assert im.size == (heat.W, heat.H)
    pic = np.asarray(im)[600:1500].astype(int)
    assert heat.lstar(im)[600:1500].mean() > 28
    warm = np.minimum(*(np.abs(pic - c).sum(-1) for c in WARM)) < 60
    assert 0.0004 < warm.mean() < 0.15
    for t in (0.0, end):  # the country reaches both sides of the frame wherever the camera has got to
        a = np.asarray(s.frame(t, t / end))[1500:1900].astype(int)
        assert np.abs(a[:, :6] - heat.BLUE["ink"]).sum(-1).min() > 30 and np.abs(a[:, -6:] - heat.BLUE["ink"]).sum(-1).min() > 30


def test_the_sled_follows_late_and_its_rope_never_shrinks_to_nothing():
    him = sled.Walker("haul", 655, 1326, .60, sled.coats(heat.BLUE)[0])
    s = sled.Sled(him, heat.BLUE)
    way = np.array([s.way(k / 24) for k in range(80)])
    assert np.diff(way).min() > -0.5
    assert all(abs(him.way(k / 24) - way[k]) < .12 * s.m for k in range(80))


def test_the_sled_s_cuts_are_short_and_in_order():
    spans = sled.cuts(29.03, 0.0)
    assert all(1.2 < b - a < 3.8 for a, b in spans)
