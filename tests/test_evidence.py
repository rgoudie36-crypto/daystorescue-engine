"""No-network tests for the evidence frames: source cards (daystorescue/cards.py) and real maps drawn from
Natural Earth (daystorescue/maps.py, read here from the tiny committed fixture in tests/fixtures/maps)."""

import importlib.util
from pathlib import Path

import numpy as np
import pytest
import yaml
from PIL import Image

from daystorescue import cards, maps
from daystorescue.episode import load
from daystorescue.look import draw
from daystorescue.render import frame

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "tests" / "fixtures" / "maps"


def _script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


painted = _script("painted")

DELTA = {"center": [4.9, 6.0], "zoom_km": 700, "graticule": False, "credit": False, "scale": False,
         "pins": [{"at": [4.4, 5.6], "label": "Jascon-4", "start": 0.0}],
         "route": [[5.52, 5.75], [4.4, 5.6]], "route_start": 0.5, "route_dur": 1.0, "distance": "km"}
CARD = {"source": "ABC News", "date": "Jun 2013", "title": "Man Survives Nearly 3 Days Submerged in Capsized Boat",
        "quote": "After 62 hours trapped in the air pocket", "kind": "News report"}


@pytest.fixture
def fixture_maps(monkeypatch):
    monkeypatch.setattr(maps, "DATA", FIXTURE)
    yield FIXTURE


def _px(img: Image.Image, latlon, spec) -> tuple:
    x, y = maps.Projection(spec["center"], spec["zoom_km"]).pt(latlon)
    k = img.width / 1280
    return img.getpixel((int(x * k), int(y * k)))[:3]


def _near(rgb, ref, tol=60):
    return sum(abs(a - b) for a, b in zip(rgb, ref)) < tol * 3


# -- maps --------------------------------------------------------------------------------------------

def test_projection_is_centred_and_true_to_scale():
    p = maps.Projection([4.9, 6.0], 700)
    assert p.pt([4.9, 6.0]) == pytest.approx((640, 360))
    # a point 350 km due east lands on the right edge of the frame (scale true at the centre latitude)
    east = 6.0 + 350 / (111.195 * np.cos(np.radians(4.9)))
    assert p.pt([4.9, east])[0] == pytest.approx(1280, rel=0.01)
    assert p.pt([5.9, 6.0])[1] < 360  # north is up
    lon0, lat0, lon1, lat1 = p.bounds(0.0)
    assert lon0 < 6.0 < lon1 and lat0 < 4.9 < lat1


def test_great_circle_distance_and_labels():
    assert maps.haversine_km([0, 0], [0, 1]) == pytest.approx(111.19, rel=0.001)
    r = [[5.52, 5.75], [4.4, 5.6]]
    km = maps.route_km(r)
    assert 120 < km < 130
    assert maps.distance_text(r, "km") == "ABOUT 125 KM"
    assert maps.distance_text(r, True) == "ABOUT 125 KM"
    assert maps.distance_text(r, "mi") == "ABOUT 80 MI"
    assert maps.distance_text(r, "both") == "ABOUT 125 KM (80 MI)"
    assert maps.distance_text(r, "ABOUT 20 MILES OFFSHORE") == "ABOUT 20 MILES OFFSHORE"


def test_clip_ring_keeps_only_the_box():
    ring = np.array([[0, 0], [10, 0], [10, 10], [0, 10], [0, 0]], float)
    c = maps.clip_ring(ring, (2, 2, 5, 5))
    assert c[:, 0].min() >= 2 and c[:, 0].max() <= 5 and c[:, 1].min() >= 2 and c[:, 1].max() <= 5
    assert len(c) >= 4


def test_map_draws_real_land_sea_and_the_pin_where_expected(fixture_maps):
    img = maps.map_frame(DELTA, 3.0)
    assert img.size == (2560, 1440)
    land, sea = _px(img, [6.3, 5.0], DELTA), _px(img, [3.6, 4.5], DELTA)  # inland Nigeria; open Gulf of Guinea
    assert sum(land) > sum(sea) + 120  # ochre land, deep slate sea
    assert _near(_px(img, [4.4, 5.6], DELTA), maps.GOLD)  # the gold pin sits on its coordinates


def test_route_draws_in_over_time_with_its_distance(fixture_maps):
    def gold_near_mid(img):
        p = maps.Projection(DELTA["center"], DELTA["zoom_km"])
        x, y = p.pt([(5.52 + 4.4) / 2, (5.75 + 5.6) / 2])
        a = np.asarray(img.convert("RGB"), np.int32)[int(y * 2) - 12:int(y * 2) + 12, int(x * 2) - 12:int(x * 2) + 12]
        g = np.array(maps.GOLD)
        return (np.abs(a - g).sum(axis=2) < 90).sum()
    before, after = maps.map_frame(DELTA, 0.2), maps.map_frame(DELTA, 3.0)
    assert gold_near_mid(before) == 0 and gold_near_mid(after) > 10
    assert maps.map_frame(DELTA, 3.0).tobytes() != maps.map_frame(DELTA, 3.9).tobytes()  # the pin pulses


def test_distance_label_can_be_moved_off_a_crowded_route(fixture_maps):
    moved = dict(DELTA, distance_at=[4.6, 6.6])
    a = np.asarray(maps.map_frame(DELTA, 3.0).convert("RGB"), np.int32)
    b = np.asarray(maps.map_frame(moved, 3.0).convert("RGB"), np.int32)
    x, y = maps.Projection(DELTA["center"], DELTA["zoom_km"]).pt([4.6, 6.6])
    region = (slice(int(y * 2) - 30, int(y * 2) + 30), slice(int(x * 2) + 40, int(x * 2) + 200))
    assert np.abs(a[region] - b[region]).sum() > 0  # the label now sits at distance_at

def test_map_without_data_fails_loudly(tmp_path, monkeypatch):
    monkeypatch.setattr(maps, "DATA", tmp_path)
    with pytest.raises(FileNotFoundError, match="make maps"):
        maps.map_frame(DELTA, 0.0)


# -- cards -------------------------------------------------------------------------------------------

def test_card_checks_source_title_and_quote_length():
    assert cards.check(**CARD) == []
    assert cards.check(source="", title="x")
    assert cards.check(source="AP", title="")
    long = " ".join(["word"] * 25)
    assert any("under 25" in p for p in cards.check(source="AP", title="T", quote=long))
    img = Image.new("RGBA", (1920, 1080), (10, 10, 10, 255))
    with pytest.raises(ValueError):
        cards.card(img, draw(img), 2.0, source="AP", title="T", quote=long)


def test_card_draws_paper_with_text_in_the_middle_and_fades_in():
    img = Image.new("RGBA", (1920, 1080), (10, 10, 10, 255))
    cards.card(img, draw(img), 0.0, **CARD)
    assert np.asarray(img)[..., :3].max() <= 10  # nothing before it starts
    cards.card(img, draw(img), 2.5, **CARD)
    a = np.asarray(img.convert("L"), np.int32)
    assert (a[330:570, 600:1320] > 180).mean() > 0.6  # paper around the centre (layout y 300)
    assert a[60, 960] < 40 and a[1040, 960] < 40  # the backdrop shows above and below
    rows = a[300:600, 500:1400]
    assert ((rows < 90).sum()) > 2000  # dark type on the card
    paper = np.argwhere(a > 180)
    assert 340 < paper[:, 1].min() < 520 and 1400 < paper[:, 1].max() < 1580  # about 760 layout px wide, centred


# -- shot list and render ----------------------------------------------------------------------------

SCRIPT = """# Test

## 0. Cold open

> Thirty metres down, a tugboat lies upside down.
>
> Reuters had the story a week later.
>
> The boat went down off the Niger Delta.
"""


def _sl():
    return {"script": "x.md", "title": "T", "frames": [
        {"line": 0, "plate": "t/a", "beat": "environment", "prompt": "the sea floor"},
        {"line": 1, "plate": "t/a", "card": dict(CARD)},
        {"line": 2, "beat": "map", "map": dict(DELTA)},
    ]}


def test_shot_list_passes_cards_and_maps_through():
    doc, _ = painted.build(_sl(), SCRIPT)
    card_fr, map_fr = doc["shots"][1]["frames"][0], doc["shots"][2]["frames"][0]
    assert card_fr["card"]["source"] == "ABC News" and card_fr["plate"] == "t/a"
    assert card_fr["dim"] == 0.4 and card_fr["blur"] == 3  # the plate steps back behind the card
    assert map_fr["map"]["center"] == [4.9, 6.0] and "plate" not in map_fr
    assert map_fr["camera"] == {"move": "slow_push"} and card_fr["camera"] == {"move": "slow_push"}
    assert painted.check_policy(_sl()) == []


def test_policy_flags_bad_cards_maps_and_empty_frames():
    sl = _sl()
    sl["frames"][1]["card"]["quote"] = " ".join(["word"] * 30)
    sl["frames"][2]["map"] = {"zoom_km": 500}
    sl["frames"].append({"line": 2})
    problems = painted.check_policy(sl)
    assert any("quote is 30 words" in p for p in problems)
    assert any("map needs a center" in p for p in problems)
    assert any("needs a plate, a map or a card" in p for p in problems)


def test_prompts_skip_drawn_frames(tmp_path, capsys):
    p = tmp_path / "s.yaml"
    p.write_text(yaml.safe_dump(_sl()))
    painted.main(["prompts", str(p)])
    out = capsys.readouterr().out.strip().splitlines()
    assert len(out) == 1 and "the sea floor" in out[0]


def test_episode_frames_render_a_card_on_the_desk_and_a_map(fixture_maps, tmp_path):
    doc = {"title": "T", "voice": {"engine": "silent"}, "lead": 0.0, "gap": 0.0, "shots": [
        {"hold": 4, "frames": [{"from": 0.0, "card": dict(CARD), "camera": {"move": "slow_push"}, "fade": 0.0}]},
        {"hold": 4, "frames": [{"from": 0.0, "map": dict(DELTA), "camera": {"move": "slow_push"}, "fade": 0.5}]},
    ]}
    p = tmp_path / "ep.yaml"
    p.write_text(yaml.safe_dump(doc))
    ep = load(p, tmp_path / "cache", tmp_path / "models", silent=True)
    c = np.asarray(frame(ep, 2.5).convert("L"), np.int32)
    m = np.asarray(frame(ep, 7.0), np.int32)
    assert c.shape == (1080, 1920) and m.shape == (1080, 1920, 3)
    assert (c[330:570, 600:1320] > 170).mean() > 0.6 and c[60, 960] < 60  # the paper card on the dark desk
    assert frame(ep, 4.2).size == (1920, 1080)  # dissolving from the card into the map


def test_demo_clip_is_valid():
    doc = yaml.safe_load((ROOT / "episodes" / "demo-cards-maps.yaml").read_text())
    frs = [f for s in doc["shots"] for f in s["frames"]]
    assert sum(float(s["hold"]) for s in doc["shots"]) == 20
    assert any(f.get("card") for f in frs) and any(f.get("map") for f in frs)
    for f in frs:
        if f.get("card"):
            assert cards.check(**f["card"]) == []
        if f.get("map"):
            assert len(f["map"]["center"]) == 2
