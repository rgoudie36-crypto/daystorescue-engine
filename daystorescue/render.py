"""Draws every frame of an episode and encodes it with ffmpeg."""

from __future__ import annotations

import math
import random
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from . import scenery
from .episode import Episode, Shot, at, last_change
from .look import DARK, FPS, H, W, Boil
from .look import ease
from .mocap import pose_at
from .rig import STAND_ANGLES, blend, figure, figure_clip
from .voice import SR


def _actor(img: Image.Image, d: ImageDraw.ImageDraw, a: dict, lt: float) -> None:
    pose = at(a.get("pose", "stand"), lt)
    face = int(at(a.get("face", 1), lt))
    clip = at(a.get("clip"), lt)
    x, y, h = at(a.get("x", W / 2), lt), at(a.get("y", 585), lt), at(a.get("h", 300), lt)
    if a.get("shadow", True):
        shadow(d, x, y, h)
    if clip or (pose == "stand" and last_change(a.get("clip"), lt)[0]):
        # motion capture (see mocap.py); blend for BLEND seconds whenever the clip changes
        ct = lt * float(a.get("clip_speed", 1.0)) + float(a.get("clip_offset", 0.0))
        cur = pose_at(clip, ct) if clip else STAND_ANGLES
        prev, tc = last_change(a.get("clip"), lt)
        w = ease((lt - tc) / BLEND)
        if w < 1 and (prev or clip):
            before = pose_at(prev, ct) if prev else STAND_ANGLES
            cur = blend(before, cur, w)
        lamp, R = figure_clip(d, x, y, h, clip or "walk", ct, face=face, expr=at(a.get("expr", "neutral"), lt),
                              thin=at(a.get("thin", 0.0), lt), lamp=a.get("lamp", True), angles=cur)
        if a.get("beam"):
            scenery.beam(img, lamp, R, face)
        return
    lamp, R = figure(d, at(a.get("x", W / 2), lt), at(a.get("y", 585), lt), at(a.get("h", 300), lt), pose=pose,
                     phase=lt * float(a.get("phase_speed", 6)) + float(a.get("phase", 0)), face=face,
                     expr=at(a.get("expr", "neutral"), lt), thin=at(a.get("thin", 0.0), lt), lamp=a.get("lamp", True))
    if a.get("beam"):
        scenery.beam(img, lamp, R, face)


BLEND = 0.35  # seconds to blend from one movement into the next
PLATE_FADE = 0.8  # seconds to cross-fade when a shot's background changes (hidden under dust)


def shadow(d: ImageDraw.ImageDraw, x: float, y: float, h: float) -> None:
    d.ellipse([x - h * 0.2, y - h * 0.025, x + h * 0.2, y + h * 0.03], fill=(0, 0, 0, 32))


def motes(img: Image.Image, t: float, n: int = 22) -> None:
    """Dust drifting through lamp light underground."""
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(n):
        r = random.Random(i * 7919)
        x = (r.uniform(0, W) + t * r.uniform(-12, 12)) % W
        y = (r.uniform(0, H) - t * r.uniform(4, 14)) % H
        s = r.uniform(1.2, 3.2)
        a = int(55 + 45 * math.sin(t * r.uniform(0.5, 1.5) + i))
        d.ellipse([x - s, y - s, x + s, y + s], fill=(255, 236, 190, max(0, a)))


def _crowd(d: ImageDraw.ImageDraw, c: dict, lt: float) -> None:
    n = int(c.get("count", 10))
    if c.get("reveal_per_second"):
        n = min(n, int(lt * float(c["reveal_per_second"])) + 1)
    cols = int(c.get("cols", n))
    exprs = at(c.get("exprs", ["neutral"]), lt)
    exprs = [exprs] if isinstance(exprs, str) else exprs
    pose = at(c.get("pose", "stand"), lt)
    for i in range(n):
        r, col = divmod(i, cols)
        x = c.get("x0", 150) + col * c.get("dx", 80) + (r % 2) * c.get("stagger", 0)
        y = c.get("y0", 585) + r * c.get("dy", 110)
        shadow(d, x, y, c.get("h", 100))
        face = 1 if col < cols * float(c.get("face_split", 1.0)) else -1
        clip = at(c.get("clip"), lt)
        if clip:
            figure_clip(d, x, y, c.get("h", 100), clip, lt + i * 0.37, face=face, expr=exprs[(i * 7) % len(exprs)],
                        lamp=c.get("lamp", False))
        else:
            figure(d, x, y, c.get("h", 100), pose=pose, phase=lt * 5 + i, face=face, expr=exprs[(i * 7) % len(exprs)],
                   lamp=c.get("lamp", False))
        if c.get("mark"):
            d.text((x + c.get("h", 100) * 0.15, y - c.get("h", 100) * 1.25), c["mark"],
                   font=scenery.font("display", 22, 700), fill=(30, 30, 30))


def _props(img: Image.Image, d: ImageDraw.ImageDraw, shot: Shot, lt: float, front: bool) -> None:
    for p in shot.spec.get("props") or []:
        if bool(p.get("front", False)) != front:
            continue
        args = {k: at(v, lt) for k, v in p.items() if k not in ("type", "front")}
        if isinstance(args.get("color"), list):
            args["color"] = tuple(args["color"])
        scenery.PROPS[p["type"]](img, d, lt, **args)


def _camera(img: Image.Image, shot: Shot, lt: float, t: float) -> Image.Image:
    cam = shot.spec.get("camera", {})
    dur = max(0.5, shot.end - shot.start)
    default_zoom = 1.0 + float(cam.get("push", 0.06)) * ease(lt / dur)  # every shot drifts in a little
    zoom = float(at(cam.get("zoom", default_zoom), lt))
    shake = float(at(cam.get("shake", 0.0), lt))
    if zoom == 1.0 and shake == 0.0:
        return img
    r = random.Random(int(t * FPS))
    ox, oy = r.uniform(-shake, shake), r.uniform(-shake, shake)
    cx, cy = float(at(cam.get("cx", W / 2), lt)), float(at(cam.get("cy", H / 2), lt))
    w, h = W / zoom, H / zoom
    x0 = min(max(cx - w / 2 + ox, 0), W - w)
    y0 = min(max(cy - h / 2 + oy, 0), H - h)
    if zoom == 1.0:
        return img.transform(img.size, Image.AFFINE, (1, 0, ox, 0, 1, oy), fillcolor=DARK + (255,))
    return img.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.BICUBIC)


UNDERGROUND = {"tunnel", "shelter", "shaft"}


def shot_at(ep: Episode, t: float) -> Shot:
    for s in ep.shots:
        if s.start <= t < s.end:
            return s
    return ep.shots[-1]


def frame(ep: Episode, t: float) -> Image.Image:
    Boil.set_time(t)
    shot = shot_at(ep, t)
    lt = t - shot.start
    img = Image.new("RGBA", (W, H), DARK + (255,))
    d = ImageDraw.Draw(img, "RGBA")
    loc = shot.spec.get("location", "dark")
    largs = {k: at(v, lt) for k, v in shot.spec.get("location_args", {}).items()}
    plate = at(shot.spec.get("plate"), lt)
    scenery.SURFACE["y"] = scenery.PLATE_SURFACE.get(plate, 120)
    if plate:  # illustrated background (plates/), then only the functional bits drawn on top
        img.alpha_composite(scenery.plate_image(plate))
        prev, tc = last_change(shot.spec.get("plate"), lt)
        if prev and lt - tc < PLATE_FADE:  # cross-fade from the previous background
            img.alpha_composite(Image.blend(scenery.plate_image(prev), scenery.plate_image(plate), (lt - tc) / PLATE_FADE))
        if loc in scenery.OVERLAYS:
            scenery.OVERLAYS[loc](d, **largs)
    else:
        scenery.LOCATIONS[loc](d, **largs)
    _props(img, d, shot, lt, front=False)
    if "crowd" in shot.spec:
        _crowd(d, shot.spec["crowd"], lt)
    for a in shot.spec.get("actors", []):
        _actor(img, d, a, lt)
    if loc in UNDERGROUND:
        motes(img, t)
    _props(img, ImageDraw.Draw(img, "RGBA"), shot, lt, front=True)
    img = _camera(img, shot, lt, t)
    if "day" in shot.spec:
        scenery.day_box(img, f"DAY {int(at(shot.spec['day'], lt))}", shot.get("day_sub", lt))
    if shot.line_start is not None and shot.line_start - 0.1 <= t <= shot.line_end + 0.2:
        scenery.caption(img, shot.spec["line"], (t - shot.line_start) / max(0.01, shot.line_end - shot.line_start))
    return img.convert("RGB")


def mix_audio(ep: Episode) -> np.ndarray:
    aud = ep.audio.copy()
    n = len(aud)
    for fx in ep.sfx:
        if fx.get("type") == "rumble":
            rng = np.random.default_rng(1)
            noise = np.cumsum(rng.standard_normal(n)).astype(np.float32)  # brown noise
            noise -= np.convolve(noise, np.ones(4000) / 4000, mode="same")
            noise /= np.abs(noise).max() + 1e-9
            tt = np.arange(n) / SR
            dur = float(fx.get("dur", 6.5))
            env = np.clip((tt - fx["at"]) / 1.0, 0, 1) * np.clip((fx["at"] + dur - tt) / 2.5, 0, 1)
            aud += noise * env * float(fx.get("gain", 0.35))
    return np.clip(aud, -1, 1)


def render(ep: Episode, out: Path, stills: Path | None = None, stills_every: float = 0.0, limit: float | None = None) -> Path:
    import soundfile as sf

    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    wav = out.with_suffix(".wav")
    sf.write(wav, mix_audio(ep), SR)
    total = ep.duration if limit is None else min(limit, ep.duration)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", str(wav), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", "-b:a", "160k",
           "-shortest", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    if stills:
        stills.mkdir(parents=True, exist_ok=True)
    marks = {int((s.start + (s.end - s.start) * 0.6) * FPS) for s in ep.shots} if stills else set()
    for i in range(int(total * FPS)):
        im = frame(ep, i / FPS)
        p.stdin.write(im.tobytes())
        if i in marks:
            im.save(stills / f"shot_{i:05d}.png")
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("ffmpeg failed")
    wav.unlink(missing_ok=True)
    return out
