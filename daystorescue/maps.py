"""Real maps from Natural Earth (public domain), drawn with Pillow in the painted style.

A painted frame can carry `map:` instead of a plate:

    map:
      center: [4.6, 6.2]          # [lat, lon] of the frame centre
      zoom_km: 800                # kilometres across the frame width (default 800)
      pins:                       # gold pin + label panel; `kind: place` is a small white dot + plain text
      - {at: [4.4, 5.6], label: "JASCON-4", sub: "CAPSIZED 26 MAY 2013"}
      - {at: [5.52, 5.75], label: "WARRI", kind: place}
      route: [[5.52, 5.75], [4.4, 5.6]]   # optional line drawn in over route_dur seconds
      distance: km                # optional label at the route's middle: km | mi | both | true (= km) | any text
      distance_at: [5.0, 6.4]     # optional [lat, lon] for that label, where the route's middle is crowded
      labels: [{at: [8.5, 7.5], text: "NIGERIA"}, {at: [2.5, 5], text: "GULF OF GUINEA", kind: sea}]
      borders: true               # country borders (default true); rivers: true; graticule: true; credit: true

Data: Natural Earth vector GeoJSON (naturalearthdata.com, public domain), fetched once by `make maps` into
cache/maps/ (gitignored). 1:10m is used up to 2,500 km across, 1:50m beyond (either falls back to the other).
Projection: Mercator scaled true at the centre latitude. Distances are great-circle (haversine).

    python -m daystorescue.maps fetch      # download the GeoJSON (no API key)
    python -m daystorescue.maps fixture    # rebuild the tiny test fixture from the cache
"""

from __future__ import annotations

import json
import math
import sys
import urllib.request
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from .look import HELMET as GOLD  # the gold of the fact labels
from .look import INK, LINE, H, W, draw, ease, font

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "cache" / "maps"
SOURCE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_{res}_{layer}.geojson"
LAYERS = ("land", "admin_0_boundary_lines_land", "rivers_lake_centerlines", "lakes")
RESOLUTIONS = ("10m", "50m")
R_KM = 6371.0
S = 2  # the map is drawn at S x the layout size, so camera pushes stay sharp

SEA = (44, 62, 70)
SHALLOW = (78, 104, 106)
LAND = (150, 136, 100)
LAND_DARK = (118, 104, 74)
COAST = (30, 26, 22)
RIVER = (86, 116, 120)
BORDER = (70, 56, 42)
GRID = (226, 216, 192)
SEA_TEXT = (176, 196, 196)
LAND_TEXT = (58, 48, 36)


# -- data -------------------------------------------------------------------------------------------

def fetch(dest: Path = DATA, resolutions=RESOLUTIONS) -> list[Path]:
    """Download the Natural Earth layers once (skips files already there). No API key."""
    dest.mkdir(parents=True, exist_ok=True)
    out = []
    for res in resolutions:
        for layer in LAYERS:
            p = dest / f"ne_{res}_{layer}.geojson"
            if not p.exists() or p.stat().st_size == 0:
                url = SOURCE.format(res=res, layer=layer)
                print(f"fetching {url}")
                with urllib.request.urlopen(url, timeout=120) as r:
                    data = r.read()
                json.loads(data)  # refuse to cache a broken download
                p.write_bytes(data)
            out.append(p)
    return out


def _rings(geom: dict) -> list[list]:
    t, c = geom["type"], geom["coordinates"]
    if t == "Polygon":
        return c
    if t == "MultiPolygon":
        return [r for poly in c for r in poly]
    if t == "LineString":
        return [c]
    if t == "MultiLineString":
        return c
    return []


@lru_cache(maxsize=16)
def layer(res: str, name: str, data: str | None = None) -> list[tuple[tuple[float, float, float, float], np.ndarray, dict]]:
    """[(bbox lon0, lat0, lon1, lat1), points (n, 2) lon/lat, properties)] for every ring or line of a layer."""
    p = Path(data or DATA) / f"ne_{res}_{name}.geojson"
    if not p.exists():
        return []
    out = []
    for f in json.loads(p.read_text())["features"]:
        if not f.get("geometry"):
            continue
        for ring in _rings(f["geometry"]):
            a = np.asarray(ring, dtype=np.float64)[:, :2]
            if len(a) < 2:
                continue
            out.append(((a[:, 0].min(), a[:, 1].min(), a[:, 0].max(), a[:, 1].max()), a, f.get("properties") or {}))
    return out


def _pick_res(zoom_km: float, name: str, data: str | None) -> str:
    order = ["10m", "50m"] if zoom_km <= 2500 else ["50m", "10m"]
    for res in order:
        if (Path(data or DATA) / f"ne_{res}_{name}.geojson").exists():
            return res
    return order[0]


def have_data(data: str | None = None) -> bool:
    return any((Path(data or DATA) / f"ne_{r}_land.geojson").exists() for r in RESOLUTIONS)


# -- geometry ---------------------------------------------------------------------------------------

def _merc(lat):
    lat = np.clip(np.radians(lat), -1.5, 1.5)
    return np.log(np.tan(np.pi / 4 + lat / 2))


class Projection:
    """lon/lat -> layout pixels (1280x720): Mercator, true scale at the centre latitude."""

    def __init__(self, center, zoom_km: float):
        self.lat0, self.lon0 = float(center[0]), float(center[1])
        self.k = R_KM * math.cos(math.radians(self.lat0)) * W / float(zoom_km)  # px per radian of longitude
        self.y0 = float(_merc(self.lat0))

    def xy(self, lat, lon):
        x = W / 2 + np.radians(np.asarray(lon, dtype=np.float64) - self.lon0) * self.k
        y = H / 2 - (_merc(np.asarray(lat, dtype=np.float64)) - self.y0) * self.k
        return x, y

    def pt(self, latlon) -> tuple[float, float]:
        x, y = self.xy(latlon[0], latlon[1])
        return float(x), float(y)

    def bounds(self, margin: float = 0.25) -> tuple[float, float, float, float]:
        """(lon0, lat0, lon1, lat1) that the frame shows, with a margin (a fraction of the frame)."""
        dl = math.degrees((W / 2) * (1 + margin) / self.k)
        def lat_at(y):
            m = self.y0 - (y - H / 2) / self.k
            return math.degrees(2 * math.atan(math.exp(m)) - math.pi / 2)
        return self.lon0 - dl, lat_at(H * (1 + margin)), self.lon0 + dl, lat_at(-H * margin)


def haversine_km(a, b) -> float:
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * R_KM * math.asin(math.sqrt(h))


def route_km(route) -> float:
    return sum(haversine_km(a, b) for a, b in zip(route, route[1:]))


def _round(v: float) -> int:
    step = 1 if v < 20 else 5 if v < 200 else 10
    return int(round(v / step) * step)


def distance_text(route, mode=True) -> str:
    km = route_km(route)
    if isinstance(mode, str) and mode not in ("km", "mi", "both"):
        return mode
    if mode == "mi":
        return f"ABOUT {_round(km * 0.621371)} MI"
    if mode == "both":
        return f"ABOUT {_round(km)} KM ({_round(km * 0.621371)} MI)"
    return f"ABOUT {_round(km)} KM"


def clip_ring(pts: np.ndarray, box, closed: bool = True) -> np.ndarray:
    """Sutherland-Hodgman clip of a lon/lat ring to box (lon0, lat0, lon1, lat1); used to build fixtures."""
    out = [tuple(p) for p in pts]
    for axis, val, keep_gt in ((0, box[0], True), (0, box[2], False), (1, box[1], True), (1, box[3], False)):
        inp, out = out, []
        if not inp:
            break
        inside = (lambda p: p[axis] >= val) if keep_gt else (lambda p: p[axis] <= val)
        for i, cur in enumerate(inp):
            prev = inp[i - 1]
            if inside(cur):
                if not inside(prev):
                    out.append(_cross(prev, cur, axis, val))
                out.append(cur)
            elif inside(prev):
                out.append(_cross(prev, cur, axis, val))
    return np.asarray(out, dtype=np.float64).reshape(-1, 2)


def _cross(a, b, axis, val):
    t = (val - a[axis]) / (b[axis] - a[axis])
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


# -- drawing ----------------------------------------------------------------------------------------

def _noise(size: tuple[int, int], seed: int, scales=(6, 18, 60, 200), weights=(0.45, 0.3, 0.15, 0.1)) -> np.ndarray:
    """Soft painterly value noise in 0..1 (several octaves of upsampled random grids)."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((size[1], size[0]), np.float32)
    for sc, w in zip(scales, weights):
        g = rng.random((max(2, size[1] // (size[0] // sc) + 2), sc + 2)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize(size, Image.BICUBIC)
        acc += np.asarray(im, np.float32) / 255 * w
    return np.clip(acc, 0, 1)


def _mix(a, b, t: np.ndarray) -> np.ndarray:
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    return a + (b - a) * t[..., None]


def _dashed(d, pts, dash: float, gap: float, fill, width: float) -> None:
    run, on = 0.0, True
    seg = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        pos = 0.0
        while pos < L:
            step = min((dash if on else gap) - run, L - pos)
            a = (x0 + (x1 - x0) * pos / L, y0 + (y1 - y0) * pos / L) if L else (x0, y0)
            pos += step
            run += step
            b = (x0 + (x1 - x0) * pos / L, y0 + (y1 - y0) * pos / L) if L else (x1, y1)
            if on:
                seg = seg or [a]
                seg.append(b)
            if run >= (dash if on else gap) - 1e-9:
                if on and len(seg) > 1:
                    d.line(seg, fill=fill, width=width)
                seg, run, on = [], 0.0, not on
    if on and len(seg) > 1:
        d.line(seg, fill=fill, width=width)


def _nice_step(span: float, n: int = 5) -> float:
    raw = span / n
    for s in (0.5, 1, 2, 5, 10, 15, 20, 30):
        if s >= raw:
            return s
    return 45


def _spaced(text: str, spacing: int) -> str:
    return (" " * spacing).join(text) if spacing else text


@lru_cache(maxsize=8)
def _base(key: str, data: str | None = None) -> Image.Image:
    spec = json.loads(key)
    zoom = float(spec.get("zoom_km", 800))
    proj = Projection(spec["center"], zoom)
    size = (W * S, H * S)
    box = proj.bounds()

    def visible(bb):
        return not (bb[2] < box[0] or bb[0] > box[2] or bb[3] < box[1] or bb[1] > box[3])

    def poly(pts):
        x, y = proj.xy(pts[:, 1], pts[:, 0])
        return list(zip(x.tolist(), y.tolist()))

    seed = int(abs(proj.lat0 * 1000 + proj.lon0 * 37)) % 10_000
    # land mask
    land = Image.new("L", size, 0)
    ld = draw(land, "L")
    res = _pick_res(zoom, "land", data)
    land_rings = [r for r in layer(res, "land", data) if visible(r[0])]
    for _, pts, _ in land_rings:
        if len(pts) >= 3:
            ld.polygon(poly(pts), fill=255)
    for bb, pts, _ in layer(_pick_res(zoom, "lakes", data), "lakes", data):
        if visible(bb) and len(pts) >= 3:
            ld.polygon(poly(pts), fill=0)
    m = np.asarray(land, np.float32) / 255
    # sea: deep slate, lighter in the shallows near every coast
    near = np.asarray(land.filter(ImageFilter.GaussianBlur(14 * S)), np.float32) / 255
    n1 = _noise(size, seed)
    sea = _mix(SEA, SHALLOW, np.clip(near * 2.2, 0, 1) * 0.85) * (0.9 + 0.2 * n1[..., None])
    # land: earthy wash with painterly variation, a little darker just inside the coast
    n2 = _noise(size, seed + 1, scales=(4, 12, 40, 160))
    inner = 1 - np.asarray(land.filter(ImageFilter.GaussianBlur(6 * S)), np.float32) / 255
    ground = _mix(LAND, LAND_DARK, np.clip(n2 * 1.1 - 0.2 + inner * 1.4, 0, 1))
    rgb = sea * (1 - m[..., None]) + ground * m[..., None]
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert("RGBA")
    d = draw(img)

    if spec.get("graticule", True):
        step = _nice_step(box[2] - box[0])
        f = font("body", 14, 500)
        lon = math.ceil(box[0] / step) * step
        while lon <= box[2]:
            x, _ = proj.pt((proj.lat0, lon))
            d.line([(x, 0), (x, H)], fill=GRID + (18,), width=1)
            if 80 < x < W - 120:  # inside what a camera push crops away
                d.text((x + 5, H - 60), f"{abs(lon):g}°{'E' if lon >= 0 else 'W'}", font=f, fill=GRID + (120,))
            lon += step
        lat = math.ceil(box[1] / step) * step
        while lat <= box[3]:
            _, y = proj.pt((lat, proj.lon0))
            d.line([(0, y), (W, y)], fill=GRID + (18,), width=1)
            if 170 < y < H - 80:
                d.text((52, y - 20), f"{abs(lat):g}°{'N' if lat >= 0 else 'S'}", font=f, fill=GRID + (120,))
            lat += step
    if spec.get("rivers", True):
        for bb, pts, props in layer(_pick_res(zoom, "rivers_lake_centerlines", data), "rivers_lake_centerlines", data):
            if visible(bb):
                w = 2.2 if float(props.get("scalerank", 9) or 9) <= 4 else 1.4
                d.line(poly(pts), fill=RIVER + (220,), width=w, joint="curve")
    if spec.get("borders", True):
        for bb, pts, _ in layer(_pick_res(zoom, "admin_0_boundary_lines_land", data), "admin_0_boundary_lines_land", data):
            if visible(bb):
                _dashed(d, poly(pts), 9, 6, BORDER + (190,), 2)
    # coastline: the edge of the land mask, inked
    edge = land.filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 60 else 0).filter(ImageFilter.MaxFilter(3))
    soft = edge.filter(ImageFilter.GaussianBlur(1.2 * S))
    img.alpha_composite(Image.composite(Image.new("RGBA", size, COAST + (225,)), Image.new("RGBA", size, (0, 0, 0, 0)), soft))

    for lab in spec.get("labels") or []:
        sea_label = lab.get("kind") == "sea"
        size_ = float(lab.get("size", 26 if sea_label else 30))
        fnt = font("serif", size_, 400 if sea_label else 600)
        text = _spaced(str(lab["text"]).upper(), int(lab.get("spacing", 1 if sea_label else 1)))
        x, y = proj.pt(lab["at"])
        tw = d.textlength(text, font=fnt)
        x = min(max(x, 70 + tw / 2), W - 70 - tw / 2)  # keep the whole name in frame
        col = SEA_TEXT + (210,) if sea_label else LAND_TEXT + (200,)
        d.text((x - tw / 2, y - size_ / 2), text, font=fnt, fill=col)

    # paper: a fine warm grain over everything
    grain = _noise(size, seed + 2, scales=(320, 640), weights=(0.5, 0.5))
    a = np.asarray(img.convert("RGB"), np.float32) * (0.93 + 0.1 * grain[..., None])
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    d = draw(img)

    if spec.get("scale", True):
        _scale_bar(d, zoom)
    if spec.get("credit", True):
        f = font("body", 13, 500)
        txt = "Map data: Natural Earth (public domain)"
        d.text((W - 72 - d.textlength(txt, font=f), 100), txt, font=f, fill=(236, 230, 218, 170), stroke_width=2,
               stroke_fill=(0, 0, 0, 90))
    return img


def _scale_bar(d, zoom_km: float) -> None:
    target = zoom_km / 6
    mag = 10 ** math.floor(math.log10(target))
    km = max(m * mag for m in (1, 2, 5) if m * mag <= target) if target >= 1 else 1
    px = km * W / zoom_km
    x1, y = W - 72, 72
    x0 = x1 - px
    d.rectangle([x0, y, x1, y + 7], fill=(20, 18, 16, 200))
    for i in range(4):
        if i % 2 == 0:
            d.rectangle([x0 + px * i / 4, y, x0 + px * (i + 1) / 4, y + 7], fill=INK + (230,))
    d.rectangle([x0, y, x1, y + 7], outline=(20, 18, 16, 220), width=1)
    f = font("body", 15, 700)
    txt = f"{km:g} KM"
    d.text((x1 - d.textlength(txt, font=f), y - 22), txt, font=f, fill=INK + (230,), stroke_width=2, stroke_fill=(0, 0, 0, 140))


def _panel_label(d, x, y, text, size=22, color=INK, alpha=1.0, sub=None, align="left"):
    f = font("body", size, 700)
    fs = font("body", size * 0.72, 600)
    tw = d.textlength(text, font=f)
    sw = d.textlength(sub, font=fs) if sub else 0
    w = max(tw, sw)
    if align == "right":
        x = x - w
    pad = size * 0.4
    h = size * 1.15 + (size * 0.95 if sub else 0)
    d.rounded_rectangle([x - pad, y - pad * 0.6, x + w + pad, y + h + pad * 0.5], size * 0.32,
                        fill=(24, 20, 18, int(205 * alpha)), outline=(0, 0, 0, int(255 * alpha)), width=2)
    d.text((x, y), text, font=f, fill=tuple(color)[:3] + (int(255 * alpha),))
    if sub:
        d.text((x, y + size * 1.2), sub, font=fs, fill=GOLD + (int(255 * alpha),))


def map_frame(spec: dict, lt: float, data: str | None = None) -> Image.Image:
    """The map at `lt` seconds into its frame: the cached base plus the route drawing in and the pins."""
    data = str(data or DATA)  # resolved here so the caches key on the folder actually read
    if not have_data(data):
        raise FileNotFoundError(f"no Natural Earth data in {data}: run `make maps` (no API key needed)")
    static = {k: v for k, v in spec.items() if k not in ("pins", "route", "distance", "route_start", "route_dur")}
    img = _base(json.dumps(static, sort_keys=True), data).copy()
    d = draw(img)
    proj = Projection(spec["center"], float(spec.get("zoom_km", 800)))
    route = spec.get("route") or []
    if len(route) >= 2:
        r0, rd = float(spec.get("route_start", 0.6)), float(spec.get("route_dur", 1.8))
        u = ease((lt - r0) / rd) if rd else float(lt >= r0)
        pts = [proj.pt(p) for p in route]
        seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
        total, upto, part = sum(seg), [pts[0]], u * sum(seg)
        for (a, b), L in zip(zip(pts, pts[1:]), seg):
            if part >= L:
                upto.append(b)
                part -= L
            else:
                if L:
                    upto.append((a[0] + (b[0] - a[0]) * part / L, a[1] + (b[1] - a[1]) * part / L))
                break
        if u > 0:
            d.line(upto, fill=(0, 0, 0, 150), width=6, joint="curve")
            _dashed(d, upto, 14, 8, GOLD + (255,), 3.5)
            sx, sy = pts[0]
            d.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=INK, outline=LINE, width=2)
        if spec.get("distance") and total > 0:
            a = ease((lt - r0 - rd * 0.6) / 0.6)
            if a > 0:
                mx, my = proj.pt(spec["distance_at"]) if spec.get("distance_at") else _along(pts, seg, total / 2)
                text = distance_text(route, spec["distance"])
                left = mx > W * 0.62
                _panel_label(d, mx + (-22 if left else 22), my - 12, text, size=20, alpha=a, align="right" if left else "left")
    for i, pin in enumerate(spec.get("pins") or []):
        start = float(pin.get("start", 0.3 + 0.45 * i))
        a = ease((lt - start) / 0.5)
        if a <= 0:
            continue
        x, y = proj.pt(pin["at"])
        if pin.get("kind") == "place":
            r = 5
            d.ellipse([x - r, y - r, x + r, y + r], fill=INK + (int(255 * a),), outline=LINE + (int(255 * a),), width=2)
            f = font("body", 18, 600)
            text = str(pin.get("label", "")).upper()
            tx = x + 10 if pin.get("side", "right") == "right" else x - 10 - d.textlength(text, font=f)
            d.text((tx, y - 12), text, font=f, fill=INK + (int(240 * a),), stroke_width=3, stroke_fill=(0, 0, 0, int(170 * a)))
            continue
        ph = ((lt - start) / 1.8) % 1.0  # a slow pulse ring
        rr = 10 + 26 * ph
        d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=GOLD + (int(200 * a * (1 - ph)),), width=2.5)
        r = 9 * (0.6 + 0.4 * a)
        d.ellipse([x - r - 3, y - r - 3, x + r + 3, y + r + 3], fill=(0, 0, 0, int(120 * a)))
        d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD + (int(255 * a),), outline=LINE + (int(255 * a),), width=3)
        if pin.get("label"):
            text = str(pin["label"]).upper()
            f = font("body", 22, 700)
            w = max(d.textlength(text, font=f), d.textlength(str(pin.get("sub", "")).upper(), font=font("body", 15.8, 600)))
            side = pin.get("side") or ("left" if x + 30 + w > W - 40 else "right")
            lx = x - 24 if side == "left" else x + 24
            _panel_label(d, lx, y - 14, text, size=22, alpha=a, sub=str(pin["sub"]).upper() if pin.get("sub") else None,
                         align="right" if side == "left" else "left")
    return img


def _along(pts, seg, s):
    for (a, b), L in zip(zip(pts, pts[1:]), seg):
        if s <= L and L:
            return (a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L)
        s -= L
    return pts[-1]


def warm(specs) -> None:
    """Build the cached base maps up front (before render forks its workers, so each is drawn once)."""
    for spec in specs:
        map_frame(spec, 0.0)


# -- command line -----------------------------------------------------------------------------------

FIXTURE = ROOT / "tests" / "fixtures" / "maps"
FIXTURE_BOX = (2.0, 2.0, 9.5, 8.0)  # lon0, lat0, lon1, lat1: the Niger Delta and the Bight of Benin


def make_fixture(src: Path = DATA, dest: Path = FIXTURE, box=FIXTURE_BOX, every: int = 3) -> None:
    """A tiny clipped, thinned copy of the 1:50m layers around the Niger Delta for no-network tests."""
    dest.mkdir(parents=True, exist_ok=True)
    for name in LAYERS:
        feats = []
        for bb, pts, props in layer("50m", name, str(src)):
            if bb[2] < box[0] or bb[0] > box[2] or bb[3] < box[1] or bb[1] > box[3]:
                continue
            if name in ("land", "lakes"):
                c = clip_ring(pts[::every] if len(pts) > every * 8 else pts, box)
                if len(c) >= 3:
                    feats.append({"type": "Feature", "properties": {}, "geometry": {
                        "type": "Polygon", "coordinates": [np.round(c, 3).tolist()]}})
            else:
                keep = pts[(pts[:, 0] >= box[0]) & (pts[:, 0] <= box[2]) & (pts[:, 1] >= box[1]) & (pts[:, 1] <= box[3])]
                if len(keep) >= 2:
                    feats.append({"type": "Feature", "properties": {"scalerank": props.get("scalerank", 9)},
                                  "geometry": {"type": "LineString", "coordinates": np.round(keep, 3).tolist()}})
        (dest / f"ne_50m_{name}.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": feats},
                                                                separators=(",", ":")))
        print(dest / f"ne_50m_{name}.geojson", len(feats), "features")


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["fetch"]:
        for p in fetch():
            print(p, f"{p.stat().st_size / 1e6:.1f} MB")
        return 0
    if argv[:1] == ["fixture"]:
        make_fixture()
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
