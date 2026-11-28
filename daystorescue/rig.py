"""The character rig: an expressive cartoon stick figure.

Side-view body (legs and arms swing in the direction the figure faces) with a front-facing big
round head, the convention of hand-drawn explainer cartoons. Walk cycle rules:

* each arm swings opposite to the leg on the same side (left leg forward, left arm back);
* elbows only ever bend forward and knees only ever bend backward;
* the stance leg stays on the ground: the hip height comes from the longer of the two legs.

Angles are radians from straight down; positive means toward the way the figure faces.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from PIL import ImageDraw

from .look import BAND, HELMET, LINE, SUIT, WHITE, Boil, jitter, wline

FAR = (92, 84, 80)  # the far arm and leg are drawn a little lighter, behind the body


@dataclass(frozen=True)
class Limb:
    upper: float  # thigh or upper-arm angle
    lower: float  # shin or forearm angle


def walk_pose(phase: float) -> tuple[list[Limb], list[Limb]]:
    """Leg and arm angles for a walk cycle at `phase` (radians). Index 0 is the near side."""
    legs, arms = [], []
    for i in (0, 1):
        p = phase + i * math.pi
        thigh = 0.42 * math.sin(p)
        bend = 0.85 * max(0.0, math.cos(p))  # knee folds while the leg swings forward
        legs.append(Limb(thigh, thigh - bend))
        upper = -0.6 * math.sin(p)  # opposite to the same-side leg
        lower = upper + 0.3 + 0.45 * max(0.0, upper)  # elbow bends forward, more on the forward swing
        arms.append(Limb(upper, lower))
    return legs, arms


def stand_pose() -> tuple[list[Limb], list[Limb]]:
    return [Limb(0.08, 0.06), Limb(-0.06, -0.08)], [Limb(0.06, 0.25), Limb(-0.04, 0.18)]


def _end(start, ang: float, length: float, face: int):
    return (start[0] + math.sin(ang) * length * face, start[1] + math.cos(ang) * length)


def _alive(cx: float, cy: float) -> tuple[bool, float]:
    """Blink (eyes shut ~0.12 s every few seconds) and breathing offset, different per figure."""
    seed = (cx * 0.013 + cy * 0.007) % 3.1
    t = Boil.time + seed
    return (t % 3.7) < 0.12, math.sin(t * 2.3)


def draw_face(d: ImageDraw.ImageDraw, cx: float, cy: float, R: float, expr: str, look: int = 1) -> None:
    lw = max(2, int(R * 0.07))
    blink, _ = _alive(cx, cy)
    if blink and expr not in ("happy", "tired", "shock"):
        for s in (-1, 1):
            x = cx + s * R * 0.32
            wline(d, [(x - R * 0.13, cy - R * 0.06), (x + R * 0.13, cy - R * 0.06)], lw)
        expr_eyes_done = True
    else:
        expr_eyes_done = False
    ex, ey, lx = R * 0.32, cy - R * 0.08, look * R * 0.12

    def eye(x: float, big: bool) -> None:
        if big:
            d.ellipse([x - R * 0.17, ey - R * 0.22, x + R * 0.17, ey + R * 0.22], fill=WHITE, outline=LINE, width=lw)
            d.ellipse([x + lx - R * 0.05, ey - R * 0.05, x + lx + R * 0.05, ey + R * 0.05], fill=LINE)
        else:
            d.ellipse([x + lx - R * 0.07, ey - R * 0.11, x + lx + R * 0.07, ey + R * 0.11], fill=LINE)
            d.ellipse([x + lx - R * 0.02, ey - R * 0.08, x + lx + R * 0.03, ey - R * 0.03], fill=WHITE)

    for s in (-1, 1) if not expr_eyes_done else ():
        x = cx + s * ex
        if expr in ("scared", "shock"):
            eye(x, True)
            wline(d, [(x - R * 0.18, ey - R * 0.36 + s * R * 0.06), (x + R * 0.18, ey - R * 0.36 - s * R * 0.06)], lw)
        elif expr == "tired":
            d.chord([x - R * 0.15, ey - R * 0.12, x + R * 0.15, ey + R * 0.14], 0, 180, fill=LINE)
            wline(d, [(x - R * 0.17, ey), (x + R * 0.17, ey)], lw)
            d.arc([x - R * 0.15, ey + R * 0.06, x + R * 0.15, ey + R * 0.26], 20, 160, fill=(150, 130, 120), width=lw)
        elif expr == "happy":
            d.arc([x - R * 0.15, ey - R * 0.14, x + R * 0.15, ey + R * 0.14], 200, 340, fill=LINE, width=lw + 1)
        elif expr == "worried":
            eye(x, False)
            wline(d, [(x - R * 0.17, ey - R * 0.22 - s * R * 0.08), (x + R * 0.17, ey - R * 0.30)], lw)
        else:
            eye(x, False)
            wline(d, [(x - R * 0.14, ey - R * 0.27), (x + R * 0.14, ey - R * 0.29)], lw)
    if R > 14 and expr in ("scared", "worried"):  # sweat drop
        sx, sy = cx + look * R * 0.82, cy - R * 0.35 + (Boil.time * 20 % (R * 0.3))
        d.polygon([(sx, sy - R * 0.2), (sx - R * 0.09, sy), (sx + R * 0.09, sy)], fill=(150, 200, 240))
        d.ellipse([sx - R * 0.09, sy - R * 0.09, sx + R * 0.09, sy + R * 0.09], fill=(150, 200, 240), outline=LINE, width=1)
    if R > 14 and expr == "happy":  # blush
        for s in (-1, 1):
            bx = cx + s * R * 0.55
            d.ellipse([bx - R * 0.14, cy + R * 0.14, bx + R * 0.14, cy + R * 0.3], fill=(240, 160, 160))
    my = cy + R * 0.42
    if expr == "shock":
        d.ellipse([cx - R * 0.16, my - R * 0.17, cx + R * 0.16, my + R * 0.2], fill=LINE)
    elif expr == "scared":
        d.ellipse([cx - R * 0.12, my - R * 0.1, cx + R * 0.12, my + R * 0.14], fill=LINE)
    elif expr == "happy":
        d.chord([cx - R * 0.3, my - R * 0.2, cx + R * 0.3, my + R * 0.22], 0, 180, fill=LINE)
        d.chord([cx - R * 0.15, my + R * 0.02, cx + R * 0.15, my + R * 0.2], 0, 180, fill=(220, 90, 90))
    elif expr in ("worried", "tired"):
        d.arc([cx - R * 0.18, my - R * 0.02, cx + R * 0.18, my + R * 0.2], 200, 340, fill=LINE, width=lw)
    else:
        d.arc([cx - R * 0.16, my - R * 0.16, cx + R * 0.16, my + R * 0.04], 20, 160, fill=LINE, width=lw)


def figure(d: ImageDraw.ImageDraw, x: float, y: float, h: float, pose: str = "stand", phase: float = 0.0,
           face: int = 1, expr: str = "neutral", thin: float = 0.0, lamp: bool = True) -> tuple[tuple[float, float], float]:
    """Draw one miner with feet on y. Returns the lamp position and head radius (for the beam)."""
    R = h * 0.2
    lw = max(2, int(h * 0.022))
    L = h * 0.19  # thigh = shin
    A1, A2 = h * 0.18, h * 0.17  # upper arm, forearm
    torso = h * 0.28
    tw = h * 0.085 * (1 - 0.45 * thin)
    bob = 0.0

    if pose == "sit":  # on the floor, knees up, forearms resting on the knees
        hip = (x, y - h * 0.04)
        neck = (x - face * h * 0.03, hip[1] - torso)
        knee = (x + face * h * 0.18, y - h * 0.2)
        far_knee = (knee[0] - face * h * 0.02, knee[1] + h * 0.01)
        wline(d, [hip, far_knee, (far_knee[0] + face * h * 0.06, y)], lw, fill=FAR)
        legs_near = [hip, knee, (knee[0] + face * h * 0.06, y)]
    else:
        if pose == "walk":
            legs, arms = walk_pose(phase)
            bob = -abs(math.sin(phase)) * h * 0.015
        elif pose == "cheer":
            legs, arms = [Limb(0.22, 0.2), Limb(-0.22, -0.2)], []
            bob = -abs(math.sin(phase * 1.6)) * h * 0.05  # little jumps
        else:
            legs, arms = stand_pose()
        reach = max(math.cos(lg.upper) * L + math.cos(lg.lower) * L for lg in legs)
        hip = (x, y - reach + bob)
        neck = (x, hip[1] - torso)
        knee_f = _end(hip, legs[1].upper, L, face)
        wline(d, [hip, knee_f, _end(knee_f, legs[1].lower, L, face)], lw, fill=FAR)
        knee_n = _end(hip, legs[0].upper, L, face)
        legs_near = [hip, knee_n, _end(knee_n, legs[0].lower, L, face)]

    sh = (neck[0], neck[1] + h * 0.04)
    if pose == "walk":
        far_arm, near_arm = arms[1], arms[0]
    elif pose == "sit":
        far_arm = near_arm = None
    elif pose == "cheer":
        far_arm = near_arm = None
    else:
        far_arm, near_arm = stand_pose()[1][1], stand_pose()[1][0]

    def arm(limb: Limb, color) -> None:
        el = _end(sh, limb.upper, A1, face)
        hd = _end(el, limb.lower, A2, face)
        wline(d, [sh, el, hd], lw, fill=color)
        d.ellipse([hd[0] - h * 0.022, hd[1] - h * 0.022, hd[0] + h * 0.022, hd[1] + h * 0.022], fill=WHITE, outline=LINE, width=max(1, lw - 1))

    if far_arm:
        arm(far_arm, FAR)
    if pose == "sit":
        wline(d, [sh, (knee[0] - face * h * 0.04, knee[1] + h * 0.03), (knee[0] + face * h * 0.03, knee[1] - h * 0.01)], lw, fill=FAR)

    # body: coveralls
    body = [(neck[0] - tw, neck[1]), (neck[0] + tw, neck[1]), (hip[0] + tw * 0.95, hip[1] + h * 0.03), (hip[0] - tw * 0.95, hip[1] + h * 0.03)]
    d.polygon([jitter(p, 1, 9 + i) for i, p in enumerate(body)], fill=SUIT, outline=LINE, width=lw)
    wline(d, legs_near, lw)
    foot = legs_near[-1]
    d.ellipse([foot[0] - h * 0.025 + face * h * 0.02, foot[1] - h * 0.025, foot[0] + h * 0.04 + face * h * 0.02, foot[1] + h * 0.005], fill=LINE)

    if near_arm:
        arm(near_arm, LINE)
    elif pose == "sit":
        wline(d, [sh, (knee[0] - face * h * 0.01, knee[1] + h * 0.05), (knee[0] + face * h * 0.06, knee[1] + h * 0.01)], lw)
    # bandana, head, helmet
    d.polygon([(neck[0] - tw * 1.05, neck[1] - h * 0.01), (neck[0] + tw * 1.05, neck[1] - h * 0.01), (neck[0], neck[1] + h * 0.07)], fill=BAND, outline=LINE)
    hc = (neck[0], neck[1] - R * 0.85 + _alive(x, y)[1] * h * 0.006)
    d.ellipse([hc[0] - R, hc[1] - R, hc[0] + R, hc[1] + R], fill=WHITE, outline=LINE, width=lw + 1)
    draw_face(d, hc[0], hc[1], R, expr, face)
    d.chord([hc[0] - R * 1.05, hc[1] - R * 1.18, hc[0] + R * 1.05, hc[1] + R * 0.35], 180, 360, fill=HELMET, outline=LINE, width=lw)
    d.rectangle([hc[0] - R * 1.2, hc[1] - R * 0.43, hc[0] + R * 1.2, hc[1] - R * 0.3], fill=HELMET, outline=LINE, width=max(1, lw - 1))
    lamp_at = (hc[0] + face * R * 0.45, hc[1] - R * 0.78)
    if lamp:
        d.ellipse([lamp_at[0] - R * 0.2, lamp_at[1] - R * 0.2, lamp_at[0] + R * 0.2, lamp_at[1] + R * 0.2], fill=(255, 250, 205), outline=LINE, width=max(1, lw - 1))
    if pose == "cheer":  # both arms up in a V, drawn last so the head never hides them
        for s in (-1, 1):
            wave = 0.04 * math.sin(phase * 3 + s)
            el = (sh[0] + s * h * 0.2, sh[1] - h * 0.08)
            hd = (sh[0] + s * h * (0.3 + wave), sh[1] - h * 0.36)
            wline(d, [(sh[0] + s * tw * 0.7, sh[1]), el, hd], lw)
            d.ellipse([hd[0] - h * 0.025, hd[1] - h * 0.025, hd[0] + h * 0.025, hd[1] + h * 0.025], fill=WHITE, outline=LINE, width=max(1, lw - 1))
    return lamp_at, R


def _head(d: ImageDraw.ImageDraw, hc, R: float, lw: int, expr: str, face: int, lamp: bool, helmet: bool = True):
    d.ellipse([hc[0] - R, hc[1] - R, hc[0] + R, hc[1] + R], fill=WHITE, outline=LINE, width=lw + 1)
    draw_face(d, hc[0], hc[1], R, expr, face)
    if not helmet:
        return (hc[0] + face * R * 0.45, hc[1] - R * 0.78)
    d.chord([hc[0] - R * 1.05, hc[1] - R * 1.18, hc[0] + R * 1.05, hc[1] + R * 0.35], 180, 360, fill=HELMET, outline=LINE, width=lw)
    d.rectangle([hc[0] - R * 1.2, hc[1] - R * 0.43, hc[0] + R * 1.2, hc[1] - R * 0.3], fill=HELMET, outline=LINE, width=max(1, lw - 1))
    lamp_at = (hc[0] + face * R * 0.45, hc[1] - R * 0.78)
    if lamp:
        d.ellipse([lamp_at[0] - R * 0.2, lamp_at[1] - R * 0.2, lamp_at[0] + R * 0.2, lamp_at[1] + R * 0.2],
                  fill=(255, 250, 205), outline=LINE, width=max(1, lw - 1))
    return lamp_at


def figure_clip(d: ImageDraw.ImageDraw, x: float, y: float, h: float, clip: str, t: float, face: int = 1,
                expr: str = "neutral", thin: float = 0.0, lamp: bool = True, suit=SUIT, helmet: bool = True,
                scarf=BAND, angles: dict | None = None):
    """Draw the miner moving with a motion-capture clip (see mocap.py). Same proportions as
    `figure`; only the bone directions come from the recording."""
    from .mocap import pose_at

    a = angles if angles is not None else pose_at(clip, t)
    R, lw, L = h * 0.2, max(2, int(h * 0.022)), h * 0.19
    A1, A2, torso, tw = h * 0.18, h * 0.17, h * 0.28, h * 0.085 * (1 - 0.45 * thin)

    def end(p, ang, ln):
        return _end(p, ang, ln, face)

    legs = {}
    for s in ("l", "r"):
        k = end((0, 0), a[f"thigh_{s}"], L)
        legs[s] = (k, end(k, a[f"shin_{s}"], L))
    reach = max(f[1] for _, f in legs.values())
    hip = (x, y - reach)
    neck = end(hip, a["spine"], torso)
    sh = end(neck, a["spine"] + math.pi, h * 0.04)

    def leg(s, color):
        k, f = legs[s]
        knee, foot = (hip[0] + k[0], hip[1] + k[1]), (hip[0] + f[0], hip[1] + f[1])
        wline(d, [hip, knee, foot], lw, fill=color)
        if color == LINE:
            d.ellipse([foot[0] - h * 0.025 + face * h * 0.02, foot[1] - h * 0.025, foot[0] + h * 0.04 + face * h * 0.02,
                       foot[1] + h * 0.005], fill=LINE)

    def arm(s, color):
        el = end(sh, a[f"upper_{s}"], A1)
        hd = end(el, a[f"fore_{s}"], A2)
        wline(d, [sh, el, hd], lw, fill=color)
        d.ellipse([hd[0] - h * 0.022, hd[1] - h * 0.022, hd[0] + h * 0.022, hd[1] + h * 0.022], fill=WHITE,
                  outline=LINE, width=max(1, lw - 1))

    near, far = ("l", "r") if face == 1 else ("r", "l")  # walking right, we see the left side
    leg(far, FAR)
    arm(far, FAR)
    ux, uy = neck[0] - hip[0], neck[1] - hip[1]
    n = math.hypot(ux, uy) or 1
    px, py = -uy / n, ux / n
    body = [(neck[0] - px * tw, neck[1] - py * tw), (neck[0] + px * tw, neck[1] + py * tw),
            (hip[0] + px * tw * 0.95, hip[1] + py * tw * 0.95 + h * 0.03), (hip[0] - px * tw * 0.95, hip[1] - py * tw * 0.95 + h * 0.03)]
    d.polygon([jitter(p, 1, 9 + i) for i, p in enumerate(body)], fill=suit, outline=LINE, width=lw)
    leg(near, LINE)
    arm(near, LINE)
    d.polygon([(neck[0] - tw * 1.05, neck[1] - h * 0.01), (neck[0] + tw * 1.05, neck[1] - h * 0.01), (neck[0], neck[1] + h * 0.07)],
              fill=scarf, outline=LINE)
    hc = end(neck, a["neck"], R * 0.85)
    hc = (hc[0], hc[1] + _alive(x, y)[1] * h * 0.006)
    return _head(d, hc, R, lw, expr, face, lamp and helmet, helmet), R


# the drawn "stand" pose expressed as clip angles, so a clip can blend in from standing still
STAND_ANGLES = {"spine": math.pi, "neck": math.pi, "thigh_l": 0.08, "shin_l": 0.06, "thigh_r": -0.06, "shin_r": -0.08,
                "upper_l": 0.06, "fore_l": 0.25, "upper_r": -0.04, "fore_r": 0.18}


def blend(a: dict, b: dict, w: float) -> dict:
    """Mix two poses (w=0 → a, w=1 → b), taking the short way round each angle."""
    out = {}
    for k in b:
        x, y = a.get(k, b[k]), b[k]
        dlt = (y - x + math.pi) % (2 * math.pi) - math.pi
        out[k] = x + dlt * w
    return out
