"""Draws every frame of an episode and encodes it with ffmpeg.

Pipeline per frame:
1. background plate (or a drawn location) on a canvas K times the layout size;
2. props behind the cast;
3. the cast on their own layer, tinted by the plate's ambient light so they sit in the scene;
4. lamp beams, dust motes, props in front;
5. camera (push-in, zoom, shake) cropped from the big canvas and scaled to 1920x1080, which is
   also what smooths every edge;
6. the day badge on top, then a light film finish (vignette + grain).
Captions are not burned in: `render` writes an .srt next to the video for YouTube's subtitles.
"""

from __future__ import annotations

import math
import random
import subprocess
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

from . import cards, dashboard, endplate, maps, scenery
from .episode import Episode, Shot, at, last_change
from .look import DARK, FPS, OUT_H, OUT_W, H, K, W, Boil, draw, ease
from .mocap import pose_at
from .rig import SIT_FLOOR_ANGLES, STAND_ANGLES, blend, figure, figure_clip, role_style
from .voice import SR

BLEND = 0.35  # seconds to blend from one movement into the next
PLATE_FADE = 0.8  # seconds to cross-fade when a shot's background changes (hidden under dust)
UNDERGROUND = {"tunnel", "shelter", "shaft"}


def _visible(spec: dict, lt: float) -> bool:
    return bool(at(spec.get("show", True), lt))


def shadow(d, x: float, y: float, h: float) -> None:
    d.ellipse([x - h * 0.2, y - h * 0.025, x + h * 0.2, y + h * 0.03], fill=(0, 0, 0, 40))


def _actor(d, a: dict, lt: float, beams: list) -> None:
    if not _visible(a, lt):
        return
    pose = at(a.get("pose", "stand"), lt)
    face = int(at(a.get("face", 1), lt))
    clip = at(a.get("clip"), lt)
    x, y, h = at(a.get("x", W / 2), lt), at(a.get("y", 585), lt), at(a.get("h", 300), lt)
    expr, thin = at(a.get("expr", "neutral"), lt), at(a.get("thin", 0.0), lt)
    style = role_style(a.get("role"), int(a.get("look", 0)))
    if a.get("shadow", True):
        shadow(d, x, y, h)
    beard = float(at(a.get("beard", 0.0), lt))
    if pose == "sit" and not clip:
        lamp, R = figure(d, x, y, h, pose="sit", face=face, expr=expr, thin=thin, lamp=a.get("lamp", True))
    elif pose == "sit_floor" and not clip:
        lamp, R = figure_clip(d, x, y, h, "walk", 0, face=face, expr=expr, thin=thin, lamp=a.get("lamp", True),
                              angles=SIT_FLOOR_ANGLES, glasses=a.get("glasses", False), beard=beard, **style)
    else:
        # everything else uses the clip rig: motion capture, or the standing pose expressed as clip angles
        ct = lt * float(a.get("clip_speed", 1.0)) + float(a.get("clip_offset", 0.0))
        cur = pose_at(clip, ct) if clip else STAND_ANGLES
        prev, tc = last_change(a.get("clip"), lt)
        w = ease((lt - tc) / BLEND)
        if w < 1 and (prev or clip):
            before = pose_at(prev, ct) if prev else STAND_ANGLES
            cur = blend(before, cur, w)
        lamp, R = figure_clip(d, x, y, h, clip or "walk", ct, face=face, expr=expr, thin=thin, lamp=a.get("lamp", True),
                              angles=cur, glasses=a.get("glasses", False), beard=beard, **style)
    if a.get("beam"):
        beams.append((lamp, R, face))


def _crowd(d, c: dict, lt: float) -> None:
    if not _visible(c, lt):
        return
    n = int(c.get("count", 10))
    if c.get("reveal_per_second"):
        n = min(n, int(lt * float(c["reveal_per_second"])) + 1)
    cols = int(c.get("cols", n))
    exprs = at(c.get("exprs", ["neutral"]), lt)
    exprs = [exprs] if isinstance(exprs, str) else exprs
    pose = at(c.get("pose", "stand"), lt)
    clip = at(c.get("clip"), lt)
    jit = float(c.get("jitter", 0))
    h0 = c.get("h", 100)
    for i in range(n):
        r, col = divmod(i, cols)
        rr = random.Random(i * 31 + 7)
        x = c.get("x0", 150) + col * c.get("dx", 80) + (r % 2) * c.get("stagger", 0) + rr.uniform(-jit, jit)
        y = c.get("y0", 585) + r * c.get("dy", 110) + rr.uniform(-jit, jit) * 0.3
        y += (x - c.get("x0", 150)) * float(c.get("slope", 0.0))  # follow a sloping floor
        h = h0 * (1 + (rr.uniform(-0.06, 0.06) if jit else 0))
        if c.get("face_mode") == "random":
            face = 1 if rr.random() < 0.5 else -1
        else:
            face = 1 if col < cols * float(c.get("face_split", 1.0)) else -1
        expr = exprs[(i * 7) % len(exprs)]
        style = role_style(c.get("role"), i)
        look = dict(thin=float(at(c.get("thin", 0.0), lt)), beard=float(at(c.get("beard", 0.0), lt)) * (0.6 + 0.4 * rr.random()))
        if c.get("role") in ("girl", "girl2", "kids", "baby") or style.get("long_hair"):
            look["beard"] = 0.0
        shadow(d, x, y, h)
        if clip:
            figure_clip(d, x, y, h, clip, lt * float(c.get("clip_speed", 1.0)) + i * 0.37, face=face, expr=expr,
                        lamp=c.get("lamp", False), **look, **style)
        elif pose == "sit":
            figure(d, x, y, h, pose="sit", phase=lt * 5 + i, face=face, expr=expr, lamp=c.get("lamp", False))
        elif pose == "sit_floor":
            figure_clip(d, x, y, h, "walk", 0, face=face, expr=expr, lamp=c.get("lamp", False), angles=SIT_FLOOR_ANGLES,
                        **look, **style)
        else:
            figure_clip(d, x, y, h, "walk", 0, face=face, expr=expr, lamp=c.get("lamp", False), angles=STAND_ANGLES,
                        **look, **style)


HUD_TYPES = {"label", "title", "note"}  # text: drawn after the camera, so zooms never crop or move it


def _layer(p: dict) -> str:
    if p.get("hud", p["type"] in HUD_TYPES):
        return "hud"
    return "front" if p.get("front", False) else "back"


def _props(img: Image.Image, d, shot: Shot, lt: float, front) -> None:
    want = front if isinstance(front, str) else ("front" if front else "back")
    for p in shot.spec.get("props") or []:
        if _layer(p) != want or not _visible(p, lt):
            continue
        args = {k: at(v, lt) for k, v in p.items() if k not in ("type", "front", "show", "hud")}
        if isinstance(args.get("color"), list):
            args["color"] = tuple(args["color"])
        scenery.PROPS[p["type"]](img, d, lt, **args)


def motes(img: Image.Image, t: float, n: int = 22) -> None:
    """Dust drifting through lamp light underground."""
    d = draw(img)
    for i in range(n):
        r = random.Random(i * 7919)
        x = (r.uniform(0, W) + t * r.uniform(-12, 12)) % W
        y = (r.uniform(0, H) - t * r.uniform(4, 14)) % H
        s = r.uniform(1.0, 2.6)
        a = int(50 + 40 * math.sin(t * r.uniform(0.5, 1.5) + i))
        d.ellipse([x - s, y - s, x + s, y + s], fill=(255, 236, 190, max(0, a)))


def _tint(layer: Image.Image, rgb) -> Image.Image:
    if tuple(rgb) == (1.0, 1.0, 1.0):
        return layer
    r, g, b, a = layer.split()
    r = r.point(lambda v: int(v * rgb[0]))
    g = g.point(lambda v: int(v * rgb[1]))
    b = b.point(lambda v: int(v * rgb[2]))
    return Image.merge("RGBA", (r, g, b, a))


# named camera moves: (push, drift) where push is the zoom gained over the shot (negative pulls out) and
# drift is how far the centre travels, in layout pixels, over the shot
CAMERA_MOVES = {
    "hold": (0.02, (0, 0)), "push_in": (0.12, (0, 0)), "slow_push": (0.06, (0, 0)), "pull_out": (-0.12, (0, 0)),
    "pan_left": (0.0, (-90, 0)), "pan_right": (0.0, (90, 0)), "tilt_up": (0.0, (0, -60)), "tilt_down": (0.0, (0, 60)),
    "push_left": (0.08, (-60, 0)), "push_right": (0.08, (60, 0)), "push_up": (0.08, (0, -40)), "push_down": (0.08, (0, 40)),
}


def cam_box(cam: dict, lt: float, dur: float, t: float) -> tuple[float, float, float, float]:
    """The part of the 1280x720 layout the camera sees: (x0, y0, w, h).

    `move` names a preset from CAMERA_MOVES; `push` and `drift` set the same thing by hand (a push with a
    drift is a push in a direction). `zoom`, `cx`, `cy` and `shake` can be keyed and override the move."""
    dur = max(0.5, dur)
    push, drift = CAMERA_MOVES.get(cam.get("move", ""), (0.05, (0, 0)))  # every shot drifts in a little
    push = float(cam.get("push", push))
    dx, dy = (float(v) for v in cam.get("drift", drift))
    u = ease(lt / dur)
    base = 1.0 + (-push if push < 0 else 0.0)  # a pull-out starts pushed in
    zoom = max(1.0, float(at(cam.get("zoom", base + push * u), lt)))
    zoom = max(zoom, W / max(1.0, W - abs(dx)), H / max(1.0, H - abs(dy)))  # room to drift without an edge
    shake = float(at(cam.get("shake", 0.0), lt))
    r = random.Random(int(t * FPS))
    ox, oy = r.uniform(-shake, shake), r.uniform(-shake, shake)
    cx = float(at(cam.get("cx", W / 2), lt)) + dx * (u - 0.5)
    cy = float(at(cam.get("cy", H / 2), lt)) + dy * (u - 0.5)
    zoom = max(zoom, 1.0 + 2.2 * shake / W)  # leave room to shake without showing the edge
    w, h = W / zoom, H / zoom
    x0 = min(max(cx - w / 2 + ox, 0), W - w)
    y0 = min(max(cy - h / 2 + oy, 0), H - h)
    return x0, y0, w, h


def _camera(img: Image.Image, shot: Shot, lt: float, t: float) -> Image.Image:
    x0, y0, w, h = cam_box(shot.spec.get("camera", {}), lt, shot.end - shot.start, t)
    k = img.width / W
    return img.resize((OUT_W, OUT_H), Image.LANCZOS, box=(x0 * k, y0 * k, (x0 + w) * k, (y0 + h) * k))


# -- painted frames ---------------------------------------------------------------------------------
# A shot can carry `frames:`, a list of painted plates shown in turn while its line is spoken. Each frame
# starts at `from` (a fraction 0..1 of the shot, so it follows the real voice timing), has its own camera
# move, props (particles, labels) and `fade` (seconds of cross-dissolve from the frame before; 0 = cut).
# The first frame of a shot dissolves from the previous shot's last frame the same way.

FRAME_FADE = 0.5


def frame_starts(shot: Shot) -> list[float]:
    dur = shot.end - shot.start
    return [float(f.get("from", 0.0)) * dur for f in shot.spec["frames"]]


def _frame_index(shot: Shot, lt: float) -> tuple[int, list[float]]:
    starts = frame_starts(shot)
    i = 0
    for j, s0 in enumerate(starts):
        if lt >= s0:
            i = j
    return i, starts


def _source(fr: dict, flt: float) -> Image.Image:
    """A frame's picture before the camera: a real map, a plate (softened behind a source card) or the desk."""
    if fr.get("map"):
        return maps.map_frame(fr["map"], flt)
    if fr.get("plate"):
        blur = float(fr.get("blur", 0) or 0)
        return scenery.plate_blur(fr["plate"], round(blur * 2) / 2) if blur > 0 else scenery.plate_image(fr["plate"])
    return cards.desk()


def _painted_view(fr: dict, flt: float, fdur: float, t: float) -> Image.Image:
    """One painted frame through its camera, at output size, with its particles drawn in screen space."""
    src = _source(fr, flt)
    x0, y0, w, h = cam_box(fr.get("camera", {}), flt, fdur, t)
    k = src.width / W
    out = src.resize((OUT_W, OUT_H), Image.LANCZOS, box=(x0 * k, y0 * k, (x0 + w) * k, (y0 + h) * k))
    dim = at(fr.get("dim"), flt)
    if dim is not None and float(dim) < 0.999:
        out = Image.blend(Image.new("RGBA", out.size, (12, 10, 9, 255)), out, float(dim))
    _props(out, draw(out), Shot(fr), flt, front=False)
    _props(out, draw(out), Shot(fr), flt, front=True)
    if fr.get("card"):  # the source card sits over the picture with its own slow drift
        cards.card(out, draw(out), flt, **fr["card"])
    return out


def _painted(ep: Episode, shot: Shot, lt: float, t: float) -> tuple[Image.Image, dict, float]:
    """The picture for a shot with frames, including any dissolve. Returns (image, frame, time into frame)."""
    frs = shot.spec["frames"]
    dur = shot.end - shot.start
    i, starts = _frame_index(shot, lt)
    fr, f0 = frs[i], starts[i]
    f1 = starts[i + 1] if i + 1 < len(frs) else dur
    flt = lt - f0
    out = _painted_view(fr, flt, f1 - f0, t)
    fade = float(fr.get("fade", shot.spec.get("plate_fade", FRAME_FADE)))
    if fade > 0 and flt < fade:
        prev = None
        if i > 0:
            prev = (frs[i - 1], lt - starts[i - 1], f0 - starts[i - 1])
        else:
            k = ep.shots.index(shot)
            if k > 0 and ep.shots[k - 1].spec.get("frames"):
                ps = ep.shots[k - 1]
                pi, pst = _frame_index(ps, ps.end - ps.start)
                prev = (ps.spec["frames"][pi], t - ps.start - pst[pi], ps.end - ps.start - pst[pi])
        if prev:
            # the outgoing frame holds the end of its move through the dissolve
            out = Image.blend(_painted_view(prev[0], prev[1], max(prev[2], prev[1]), t), out, ease(flt / fade))
    return out, fr, flt


@lru_cache(maxsize=1)
def _vignette() -> np.ndarray:
    yy, xx = np.mgrid[0:OUT_H, 0:OUT_W].astype(np.float32)
    dx, dy = (xx - OUT_W / 2) / (OUT_W / 2), (yy - OUT_H / 2) / (OUT_H / 2)
    v = 1.0 - 0.22 * np.clip(dx * dx * 0.8 + dy * dy, 0, 1.6) ** 1.4
    return v[..., None]


@lru_cache(maxsize=4)
def _grain(i: int) -> np.ndarray:
    rng = np.random.default_rng(i)
    g = rng.normal(0, 4.5, (OUT_H // 2, OUT_W // 2, 1)).astype(np.float32)
    return np.repeat(np.repeat(g, 2, axis=0), 2, axis=1)


def _finish(img: Image.Image, t: float) -> Image.Image:
    a = np.asarray(img.convert("RGB"), dtype=np.float32)
    a = a * _vignette() + _grain(int(t * 12) % 4)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def shot_at(ep: Episode, t: float) -> Shot:
    for s in ep.shots:
        if s.start <= t < s.end:
            return s
    return ep.shots[-1]


HUD = True  # labels, title cards, the day badge and burned captions; off for clean Shorts renders


def frame(ep: Episode, t: float) -> Image.Image:
    Boil.set_time(t)
    shot = shot_at(ep, t)
    lt = t - shot.start
    if shot.spec.get("frames"):
        out, fr, flt = _painted(ep, shot, lt, t)
        _props(out, draw(out), shot, lt, front=False)  # shot-wide particles, in screen space
        _props(out, draw(out), shot, lt, front=True)
        if not HUD:
            return _finish(out, t)
        _props(out, draw(out), Shot(fr), flt, front="hud")
        return _hud(ep, shot, out, lt, t)
    size = (W * K, H * K)
    img = Image.new("RGBA", size, DARK + (255,))
    d = draw(img)
    loc = shot.spec.get("location", "dark")
    largs = {k: at(v, lt) for k, v in shot.spec.get("location_args", {}).items()}
    plate = at(shot.spec.get("plate"), lt)
    scenery.SURFACE["y"] = scenery.PLATE_SURFACE.get(plate, 120)
    if plate:  # illustrated background (plates/), then only the functional bits drawn on top
        dim = at(shot.spec.get("dim"), lt)
        if dim is not None and float(dim) < 0.999:  # keyed dims are rounded so the dimmed-plate cache stays small
            img.alpha_composite(scenery.plate_dim(plate, size, round(float(dim) * 20) / 20))
        else:
            img.alpha_composite(scenery.plate_image(plate, size))
            prev, tc = last_change(shot.spec.get("plate"), lt)
            fade = float(shot.spec.get("plate_fade", PLATE_FADE))
            if prev and fade > 0 and lt - tc < fade:  # cross-fade from the previous background
                img.alpha_composite(Image.blend(scenery.plate_image(prev, size), scenery.plate_image(plate, size),
                                                (lt - tc) / fade))
        if loc in scenery.OVERLAYS:
            scenery.OVERLAYS[loc](d, **largs)
    else:
        scenery.LOCATIONS[loc](d, **largs)
    _props(img, d, shot, lt, front=False)

    cast = Image.new("RGBA", size, (0, 0, 0, 0))
    cd = draw(cast)
    for c in shot.spec.get("crowds") or ([shot.spec["crowd"]] if "crowd" in shot.spec else []):
        _crowd(cd, c, lt)
    beams: list = []
    for a in shot.spec.get("actors") or []:
        _actor(cd, a, lt, beams)
    img.alpha_composite(_tint(cast, scenery.PLATE_TINT.get(plate, (1.0, 1.0, 1.0))))
    for lamp, R, face in beams:
        scenery.beam(img, lamp, R, face)
    if loc in UNDERGROUND or (plate or "").split("/")[-1].startswith(("tunnel", "shelter", "shaft")):
        motes(img, t)
    _props(img, draw(img), shot, lt, front=True)

    out = _camera(img, shot, lt, t).convert("RGBA")
    if not HUD:  # clean frames (for vertical Shorts, which crop the picture and carry their own text)
        return _finish(out, t)
    return _hud(ep, shot, out, lt, t)


# The survival dashboard on 16:9 (top left, where the day badge sits; it takes the badge's place when an
# episode has one). Position in layout px; panel scale 0.94 on the 1920 px output frame (Shorts use 1.25).
DASH_XY, DASH_SCALE = (28, 24), 0.94


def dash_box(ep: Episode) -> tuple[float, float, float, float]:
    """The largest box the episode's dashboard covers, in layout px (left, top, right, bottom)."""
    w, h = dashboard.max_size(ep.dashboard, DASH_SCALE)
    k = OUT_W / W
    return DASH_XY[0], DASH_XY[1], DASH_XY[0] + w / k, DASH_XY[1] + h / k


def _hud(ep: Episode, shot: Shot, out: Image.Image, lt: float, t: float) -> Image.Image:
    _props(out, draw(out), shot, lt, front="hud")
    if shot.spec.get("endplate"):  # the clock has stopped: the end plate draws its own counter, card and leader line
        out.alpha_composite(endplate.overlay(out.size, shot.spec["endplate"], lt,
                                             endplate.stopped_counter(shot.spec["endplate"], ep.dashboard)))
    elif ep.dashboard is not None:
        k = out.width / W
        dashboard.draw_on(out, ep.dashboard, t, (round(DASH_XY[0] * k), round(DASH_XY[1] * k)), DASH_SCALE * out.width / OUT_W)
    elif "day" in shot.spec:
        scenery.day_box(out, f"DAY {int(at(shot.spec['day'], lt))}", shot.get("day_sub", lt))
    if ep.burn_captions and shot.line_start is not None and shot.line_start - 0.1 <= t <= shot.line_end + 0.2:
        scenery.caption(out, shot.spec["line"], (t - shot.line_start) / max(0.01, shot.line_end - shot.line_start))
    return _finish(out, t)


def write_srt(ep: Episode, path: Path) -> Path:
    """Subtitles for YouTube: one cue per caption chunk, timed across its narration line."""
    def ts(x: float) -> str:
        ms = int(round(x * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"

    cues, n = [], 0
    for s in ep.shots:
        if s.line_start is None:
            continue
        chunks = scenery.caption_chunks(s.spec["line"])
        total = sum(len(c) for c in chunks)
        t0 = s.line_start
        for c in chunks:
            t1 = t0 + (s.line_end - s.line_start) * len(c) / total
            n += 1
            cues.append(f"{n}\n{ts(t0)} --> {ts(t1)}\n{c}\n")
            t0 = t1
    path.write_text("\n".join(cues))
    return path


def write_chapters(ep: Episode, path: Path) -> Path | None:
    """YouTube chapters from the shots marked `chapter:`. YouTube needs the first at 0:00, at least
    three, each at least 10 seconds long; returns None (and writes nothing) if the episode fails that."""
    marks = [(0.0 if i == 0 else s.start, s.spec["chapter"]) for i, s in enumerate(ep.shots) if s.spec.get("chapter")]
    if len(marks) < 3 or marks[0][0] != 0.0:
        return None
    ends = [m[0] for m in marks[1:]] + [ep.duration]
    if any(e - m[0] < 10 for m, e in zip(marks, ends)):
        return None
    path.write_text("\n".join(f"{int(t // 60)}:{int(t % 60):02d} {name}" for t, name in marks) + "\n")
    return path


def _brown(n: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    noise = np.cumsum(rng.standard_normal(n)).astype(np.float32)
    noise -= np.convolve(noise, np.ones(4000) / 4000, mode="same")
    return noise / (np.abs(noise).max() + 1e-9)


MASTER_GAIN_DB = 6.0  # brings an episode from about -24 to -19 LUFS; YouTube never turns a quiet video up
MASTER_CEILING = 0.79  # about -2 dBFS, so the AAC encode does not overshoot


def master(a: np.ndarray, sr: int = SR, gain_db: float = MASTER_GAIN_DB, ceiling: float = MASTER_CEILING) -> np.ndarray:
    """The finished mix, louder, with a look-ahead peak limiter: only the loudest syllables are held back
    (over 3 dB about 0.5% of the time), smoothly, so nothing clips."""
    hop, ahead, keep = max(1, sr // 1000), 5, math.exp(-1 / 120)  # 1 ms blocks, 5 ms look-ahead, 120 ms release
    if len(a) == 0:
        return a
    x = a * 10 ** (gain_db / 20)
    n = -(-len(x) // hop)
    peak = np.abs(np.pad(x, (0, n * hop - len(x)))).reshape(n, hop).max(axis=1)
    need = np.minimum(1.0, ceiling / np.maximum(peak, 1e-9))
    held = np.lib.stride_tricks.sliding_window_view(np.pad(need, ahead, constant_values=1.0), 2 * ahead + 1).min(axis=1)
    gain, g = np.empty(n), 1.0
    for i, want in enumerate(held):  # down at once, back up slowly
        g = min(want, 1 - (1 - g) * keep)
        gain[i] = g
    gain = np.convolve(np.pad(gain, ahead, mode="edge"), np.ones(ahead + 1) / (ahead + 1), mode="same")[ahead:-ahead]
    curve = np.interp(np.arange(len(x)), (np.arange(n) + 0.5) * hop, gain)
    return np.clip(x * curve, -0.9, 0.9).astype(np.float32)


def mix_audio(ep: Episode) -> np.ndarray:
    aud = ep.audio.copy()
    n = len(aud)
    tt = np.arange(n) / SR
    for fx in ep.sfx:
        at_, dur, gain = fx["at"], float(fx.get("dur", 6.5)), float(fx.get("gain", 0.35))
        env = np.clip((tt - at_) / 1.0, 0, 1) * np.clip((at_ + dur - tt) / 2.5, 0, 1)
        if fx.get("type") == "rumble":
            aud += _brown(n, 1) * env * gain
        elif fx.get("type") == "drill":  # grinding whine with a gritty edge
            whine = np.sin(2 * np.pi * (180 + 40 * np.sin(2 * np.pi * 3 * tt)) * tt) * 0.5
            aud += (whine + _brown(n, 2) * 0.6) * env * gain * 0.6
        elif fx.get("type") == "wind":
            aud += _brown(n, 3) * env * gain * 0.5
    if ep.music is not None:
        m = np.resize(ep.music, n)
        voice_env = np.convolve(np.abs(ep.audio), np.ones(SR // 4) / (SR // 4), mode="same")
        duck = 1.0 - 0.55 * np.clip(voice_env / 0.05, 0, 1)  # music dips under the voice
        fade = np.clip(tt / 2.0, 0, 1) * np.clip((tt[-1] - tt) / 3.0, 0, 1)
        aud += m * duck * fade * ep.music_gain
    return master(aud)


_EP: Episode | None = None


def _init_worker(ep: Episode) -> None:
    global _EP
    _EP = ep


def _render_one(i: int) -> bytes:
    return frame(_EP, i / FPS).tobytes()


def render(ep: Episode, out: Path, stills: Path | None = None, stills_every: float = 0.0, limit: float | None = None) -> Path:
    import soundfile as sf

    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    wav = out.with_suffix(".wav")
    sf.write(wav, mix_audio(ep), SR)
    write_srt(ep, out.with_suffix(".srt"))
    write_chapters(ep, out.with_suffix(".chapters.txt"))
    total = ep.duration if limit is None else min(limit, ep.duration)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OUT_W}x{OUT_H}", "-r", str(FPS),
           "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-pix_fmt", "yuv420p", "-crf", "18",
           "-c:a", "aac", "-b:a", "192k", "-shortest", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    maps.warm(fr["map"] for s in ep.shots for fr in s.spec.get("frames") or [] if fr.get("map"))  # once, before the fork
    if stills:
        stills.mkdir(parents=True, exist_ok=True)
    marks = {int((s.start + (s.end - s.start) * 0.6) * FPS) for s in ep.shots} if stills else set()
    import multiprocessing as mp
    workers = max(1, (mp.cpu_count() or 1) - 1)
    ctx = mp.get_context("fork")
    n = int(total * FPS)
    window = 240  # imap does not wait for the encoder; bound how many finished frames can queue up in memory
    with ctx.Pool(workers, initializer=_init_worker, initargs=(ep,)) as pool:  # frames drawn in parallel, written in order
        for w0 in range(0, n, window):
            for i, raw in enumerate(pool.imap(_render_one, range(w0, min(n, w0 + window)), chunksize=8), start=w0):
                p.stdin.write(raw)
                if i in marks:
                    Image.frombytes("RGB", (OUT_W, OUT_H), raw).save(stills / f"shot_{i:05d}.png")
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("ffmpeg failed")
    wav.unlink(missing_ok=True)
    return out


def entry_dissolves(ep: Episode, start: float, slack: float = 0.1) -> list[dict]:
    """The painted frames still dissolving in at `start` (or starting within `slack` seconds after it)."""
    found = []
    for shot in ep.shots:
        if not shot.spec.get("frames"):
            continue
        for fr, f0 in zip(shot.spec["frames"], frame_starts(shot)):
            fade = float(fr.get("fade", shot.spec.get("plate_fade", FRAME_FADE)))
            if fade > 0 and shot.start + f0 - slack <= start < shot.start + f0 + fade:
                found.append(fr)
    return found


@contextmanager
def clean_entry(ep: Episode, start: float):
    """Cut straight to the picture at `start`. A clip taken from the middle of an episode would otherwise
    open on a double image: its own picture blended with the last one of a scene the viewer never sees."""
    frames = entry_dissolves(ep, start)
    before = [dict(fr) for fr in frames]
    for fr in frames:
        fr["fade"] = 0.0
    try:
        yield
    finally:
        for fr, old in zip(frames, before):
            fr.clear()
            fr.update(old)


def render_range(ep: Episode, out: Path, start: float, end: float, hud: bool = False) -> Path:
    """Render only [start, end) seconds of an episode, by default without the on-screen text, with its audio.
    The clip opens on a clean picture, never part-way through a dissolve."""
    with clean_entry(ep, start):
        return _render_range(ep, out, start, end, hud)


def _render_range(ep: Episode, out: Path, start: float, end: float, hud: bool) -> Path:
    import soundfile as sf

    global HUD
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    wav = out.with_suffix(".wav")
    audio = mix_audio(ep)
    sf.write(wav, audio[int(start * SR):int(end * SR)], SR)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OUT_W}x{OUT_H}", "-r", str(FPS),
           "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-pix_fmt", "yuv420p", "-crf", "16",
           "-c:a", "aac", "-b:a", "192k", "-shortest", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    import multiprocessing as mp
    prev, HUD = HUD, hud
    try:
        ctx = mp.get_context("fork")
        with ctx.Pool(max(1, (mp.cpu_count() or 1) - 1), initializer=_init_worker, initargs=(ep,)) as pool:
            for raw in pool.imap(_render_one, range(int(start * FPS), int(end * FPS)), chunksize=8):
                p.stdin.write(raw)
    finally:
        HUD = prev
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("ffmpeg failed")
    wav.unlink(missing_ok=True)
    return out
