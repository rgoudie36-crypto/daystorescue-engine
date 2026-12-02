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


def _shade(d: ImageDraw.ImageDraw, body, color, lw: int, face: int) -> None:
    """Cel shading: the back half of the coveralls a shade darker, so the body reads as round."""
    dark = tuple(int(c * 0.78) for c in color)
    (n0, n1, h1, h0) = body
    mid_n = ((n0[0] + n1[0]) / 2, (n0[1] + n1[1]) / 2)
    mid_h = ((h0[0] + h1[0]) / 2, (h0[1] + h1[1]) / 2)
    back = [n0, mid_n, mid_h, h0] if face == 1 else [mid_n, n1, h1, mid_h]
    d.polygon(back, fill=dark)
    d.polygon(body, outline=LINE, width=lw)


def _tone(c, k: float):
    return tuple(int(v * k) for v in c)


def limb(d: ImageDraw.ImageDraw, pts, w: float, color) -> None:
    """A clothed limb: a tube in `color` with a dark ink outline, round at every joint."""
    o = max(2, int(w * 0.28))
    wline(d, pts, int(w + 2 * o), fill=LINE)
    wline(d, pts, int(w), fill=color)


def hand(d: ImageDraw.ImageDraw, p, h: float, lw: int) -> None:
    r = h * 0.038
    d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=WHITE, outline=LINE, width=max(2, lw - 1))


def boot(d: ImageDraw.ImageDraw, p, h: float, face: int, dark: bool = False) -> None:
    col = (34, 30, 28) if not dark else (60, 54, 50)
    d.rounded_rectangle([p[0] - h * 0.04 + face * h * 0.015, p[1] - h * 0.04, p[0] + h * 0.055 + face * h * 0.03, p[1] + h * 0.008],
                        int(h * 0.02), fill=col, outline=LINE, width=2)


def stripe(d: ImageDraw.ImageDraw, body, h: float) -> None:
    """Reflective safety band across the chest of the coveralls."""
    (n0, n1, h1, h0) = body
    def lerp(a, b, f):
        return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
    band = [lerp(n0, h0, 0.34), lerp(n1, h1, 0.34), lerp(n1, h1, 0.46), lerp(n0, h0, 0.46)]
    d.polygon(band, fill=(226, 226, 120), outline=LINE)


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
            wline(d, [(x - R * 0.13, ey - R * 0.3), (x + R * 0.13, ey - R * 0.33)], lw)
        elif expr == "determined":
            eye(x, False)
            wline(d, [(x - s * R * 0.18, ey - R * 0.32), (x + s * R * 0.16, ey - R * 0.2)], lw + 1)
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
    elif expr == "determined":
        wline(d, [(cx - R * 0.16, my + R * 0.04), (cx + R * 0.16, my + R * 0.02)], lw)
    else:
        d.arc([cx - R * 0.16, my - R * 0.16, cx + R * 0.16, my + R * 0.04], 20, 160, fill=LINE, width=lw)


def figure(d: ImageDraw.ImageDraw, x: float, y: float, h: float, pose: str = "stand", phase: float = 0.0,
           face: int = 1, expr: str = "neutral", thin: float = 0.0, lamp: bool = True) -> tuple[tuple[float, float], float]:
    """Draw one miner with feet on y. Returns the lamp position and head radius (for the beam)."""
    R = h * 0.2
    lw = max(2, int(h * 0.03))
    L = h * 0.19  # thigh = shin
    A1, A2 = h * 0.18, h * 0.17  # upper arm, forearm
    torso = h * 0.28
    tw = h * 0.11 * (1 - 0.4 * thin)
    bob = 0.0
    LW, AW = h * 0.07, h * 0.058  # leg and arm thickness
    pants, far_pants, far_sleeve = _tone(SUIT, 0.8), _tone(SUIT, 0.6), _tone(SUIT, 0.72)

    if pose == "sit":  # on the floor, knees up, forearms resting on the knees
        hip = (x, y - h * 0.04)
        neck = (x - face * h * 0.03, hip[1] - torso)
        knee = (x + face * h * 0.18, y - h * 0.2)
        far_knee = (knee[0] - face * h * 0.02, knee[1] + h * 0.01)
        limb(d, [hip, far_knee, (far_knee[0] + face * h * 0.06, y)], LW, far_pants)
        boot(d, (far_knee[0] + face * h * 0.06, y), h, face, True)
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
        foot_f = _end(knee_f, legs[1].lower, L, face)
        limb(d, [hip, knee_f, foot_f], LW, far_pants)
        boot(d, foot_f, h, face, True)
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

    def arm(lm: Limb, color) -> None:
        el = _end(sh, lm.upper, A1, face)
        hd = _end(el, lm.lower, A2, face)
        limb(d, [sh, el, hd], AW, color)
        hand(d, hd, h, lw)

    if far_arm:
        arm(far_arm, far_sleeve)
    if pose == "sit":
        p2 = (knee[0] + face * h * 0.03, knee[1] - h * 0.01)
        limb(d, [sh, (knee[0] - face * h * 0.04, knee[1] + h * 0.03), p2], AW, far_sleeve)
        hand(d, p2, h, lw)

    # body: coveralls
    body = [(neck[0] - tw, neck[1]), (neck[0] + tw, neck[1]), (hip[0] + tw * 0.95, hip[1] + h * 0.03), (hip[0] - tw * 0.95, hip[1] + h * 0.03)]
    d.polygon([jitter(p, 1, 9 + i) for i, p in enumerate(body)], fill=SUIT, outline=LINE, width=lw)
    _shade(d, body, SUIT, lw, face)
    stripe(d, body, h)
    limb(d, legs_near, LW, pants)
    boot(d, legs_near[-1], h, face)

    if near_arm:
        arm(near_arm, SUIT)
    elif pose == "sit":
        p2 = (knee[0] + face * h * 0.06, knee[1] + h * 0.01)
        limb(d, [sh, (knee[0] - face * h * 0.01, knee[1] + h * 0.05), p2], AW, SUIT)
        hand(d, p2, h, lw)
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
            limb(d, [(sh[0] + s * tw * 0.7, sh[1]), el, hd], AW, SUIT)
            hand(d, hd, h, lw)
    return lamp_at, R


ROLES = {  # outfit presets: who a figure is should be readable at a glance
    "miner": {},
    "supervisor": {"helmet_color": (246, 246, 240)},
    "elder": {"mustache": (190, 190, 190)},
    "rescuer": {"suit": (52, 96, 160), "helmet_color": (246, 246, 240), "scarf": (230, 230, 230)},
    "doctor": {"suit": (238, 240, 244), "helmet": False, "hair": (70, 52, 40), "scarf": (90, 140, 200)},
    "family": {"helmet": False},
    "sailor": {"suit": (196, 84, 66), "helmet": False, "hair": (92, 62, 40), "scarf": (240, 236, 220)},
    "fisherman": {"suit": (232, 196, 70), "helmet": False, "hair": (34, 28, 24), "scarf": (60, 120, 170)},
    "soldier": {"suit": (92, 108, 68), "helmet_color": (78, 94, 60), "scarf": (60, 72, 44), "stripe_on": False},
    "searcher": {"suit": (170, 120, 70), "helmet": False, "hair": (28, 24, 22), "scarf": (190, 60, 50)},
    "girl": {"suit": (214, 92, 120), "helmet": False, "hair": (30, 24, 22), "scarf": (250, 214, 90), "long_hair": True},
    "girl2": {"suit": (110, 170, 200), "helmet": False, "hair": (30, 24, 22), "scarf": (240, 240, 230), "long_hair": True},
    "boy": {"suit": (240, 190, 70), "helmet": False, "hair": (30, 24, 22), "scarf": (90, 160, 90)},
    "baby": {"suit": (250, 236, 210), "helmet": False, "hair": (40, 32, 28), "scarf": (250, 236, 210)},
    # ep4, the Thai cave: a youth football team, their coach, cave divers and Navy SEALs
    "boar": {"suit": (204, 58, 50), "helmet": False, "hair": (26, 22, 20), "scarf": (250, 250, 246), "stripe_on": False},
    "coach": {"suit": (62, 84, 118), "helmet": False, "hair": (24, 20, 18), "scarf": (204, 58, 50), "stripe_on": False},
    "diver": {"suit": (38, 42, 50), "helmet_color": (246, 200, 40), "scarf": (38, 42, 50), "stripe_on": False},
    "seal": {"suit": (34, 44, 66), "helmet_color": (40, 44, 50), "scarf": (34, 44, 66), "stripe_on": False},
    "official": {"suit": (178, 152, 102), "helmet": False, "hair": (30, 26, 24), "scarf": (120, 96, 60), "stripe_on": False},
    # ep5, the Andes: passengers in their travelling clothes, a Chilean arriero, air-force crews
    "passenger": {"suit": (70, 96, 140), "helmet": False, "hair": (52, 38, 28), "scarf": (200, 190, 170), "stripe_on": False},
    "arriero": {"suit": (150, 98, 56), "helmet": False, "hair": (30, 26, 24), "scarf": (196, 60, 48), "stripe_on": False,
                "mustache": (34, 28, 24)},
    "airforce": {"suit": (86, 100, 76), "helmet_color": (70, 84, 62), "scarf": (64, 76, 56), "stripe_on": False},
}
PASSENGER_COATS = [(70, 96, 140), (130, 60, 52), (90, 110, 80), (150, 120, 70), (60, 60, 70), (110, 80, 120), (40, 90, 110)]
PASSENGER_HAIR = [(52, 38, 28), (30, 26, 24), (120, 90, 56), (40, 32, 28), (80, 60, 40)]
FAMILY_COATS = [(120, 60, 90), (60, 110, 120), (150, 110, 60), (90, 90, 130), (130, 70, 50)]
FAMILY_HAIR = [(40, 30, 26), (70, 50, 36), (30, 26, 24), (110, 80, 50), (60, 60, 60)]


def role_style(role: str | None, i: int = 0) -> dict:
    if role == "kids":  # a group of siblings: alternate the younger children's looks
        role = ("girl2", "boy")[i % 2]
    if role == "passengers":  # the Old Christians and their families: everyone in different travelling clothes
        st = dict(ROLES["passenger"])
        st.update(suit=PASSENGER_COATS[i % len(PASSENGER_COATS)], hair=PASSENGER_HAIR[(i * 2) % len(PASSENGER_HAIR)],
                  scarf=PASSENGER_COATS[(i + 3) % len(PASSENGER_COATS)])
        return st
    if role == "team":  # the Wild Boars: same red kit, a little variety in the shorts/trim
        st = dict(ROLES["boar"])
        st["scarf"] = ((250, 250, 246), (30, 30, 34), (246, 200, 60))[i % 3]
        return st
    st = dict(ROLES.get(role or "miner", {}))
    if role == "family":
        st.update(suit=FAMILY_COATS[i % len(FAMILY_COATS)], hair=FAMILY_HAIR[(i * 3) % len(FAMILY_HAIR)],
                  scarf=FAMILY_COATS[(i + 2) % len(FAMILY_COATS)])
    return st


def _head(d: ImageDraw.ImageDraw, hc, R: float, lw: int, expr: str, face: int, lamp: bool, helmet: bool = True,
          helmet_color=HELMET, hair=None, mustache=None, glasses: bool = False, beard: float = 0.0, long_hair: bool = False):
    if long_hair and hair:  # hair falling behind the shoulders, drawn before the face
        d.rounded_rectangle([hc[0] - R * 1.12, hc[1] - R * 0.6, hc[0] + R * 1.12, hc[1] + R * 1.55], R * 0.5, fill=hair,
                            outline=LINE, width=lw)
    d.ellipse([hc[0] - R, hc[1] - R, hc[0] + R, hc[1] + R], fill=WHITE, outline=LINE, width=lw + 1)
    # soft cel shade on the side away from where the figure looks
    sx = hc[0] - face * R * 0.62
    d.chord([hc[0] - R, hc[1] - R, hc[0] + R, hc[1] + R], 100 if face == 1 else -80, 260 if face == 1 else 80,
            fill=(234, 228, 216))
    d.ellipse([hc[0] - R, hc[1] - R, hc[0] + R, hc[1] + R], outline=LINE, width=lw + 1)
    draw_face(d, hc[0], hc[1], R, expr, face)
    if beard > 0.2:  # grows over the days: a jaw-line beard (U-shape) that leaves cheeks and mouth open
        bc = hair or (80, 60, 46)
        col = bc if beard > 0.45 else (150, 140, 132, int(90 + 140 * beard))  # early days: stubble shadow
        depth = 0.18 + 0.22 * min(1.0, beard)  # how far up the jaw the beard reaches
        pts = []
        for i in range(25):  # outer edge: the jaw, from one cheek round the chin to the other
            ang = math.radians(8 + 164 * i / 24)
            pts.append((hc[0] + math.cos(ang) * R * 0.99, hc[1] + math.sin(ang) * R * 0.99))
        for i in range(25):  # inner edge: up the cheek, under the mouth, back up the other cheek
            u = i / 24
            ix = hc[0] + R * (-0.92 + 1.84 * u) * 0.98 + face * R * 0.05
            iy = hc[1] + R * (0.25 + (0.62 - depth * 0.6) * math.sin(math.pi * u) - depth * 0.3)
            pts.append((ix, iy))
        d.polygon(pts, fill=col)
        if beard > 0.45:  # mustache joins in once it has grown
            mx = hc[0] + face * R * 0.1
            d.chord([mx - R * 0.3, hc[1] + R * 0.22, mx + R * 0.3, hc[1] + R * 0.46], 180, 360, fill=bc)
        d.ellipse([hc[0] - R, hc[1] - R, hc[0] + R, hc[1] + R], outline=LINE, width=lw + 1)
    if glasses:
        for s_ in (-1, 1):
            gx = hc[0] + s_ * R * 0.32 + face * R * 0.12
            d.rounded_rectangle([gx - R * 0.22, hc[1] - R * 0.24, gx + R * 0.22, hc[1] + R * 0.06], R * 0.08, fill=(30, 30, 34),
                                outline=LINE, width=lw)
        d.line([(hc[0] - R * 0.1 + face * R * 0.12, hc[1] - R * 0.14), (hc[0] + R * 0.1 + face * R * 0.12, hc[1] - R * 0.14)],
               fill=LINE, width=lw)
    if mustache:
        mx, my_ = hc[0] + face * R * 0.12, hc[1] + R * 0.3
        d.chord([mx - R * 0.32, my_ - R * 0.14, mx + R * 0.32, my_ + R * 0.16], 180, 360, fill=mustache, outline=LINE, width=max(1, lw - 1))
    if not helmet:
        if hair:
            # hairline sits above the brows so every expression stays readable
            d.chord([hc[0] - R * 1.03, hc[1] - R * 1.06, hc[0] + R * 1.03, hc[1] + R * 0.12], 180, 360, fill=hair, outline=LINE, width=lw)
        return (hc[0] + face * R * 0.45, hc[1] - R * 0.78)
    hcol = helmet_color
    # curved brim first, then the dome over it
    d.chord([hc[0] - R * 1.28, hc[1] - R * 0.58, hc[0] + R * 1.28, hc[1] - R * 0.18], 180, 360, fill=tuple(int(c * 0.85) for c in hcol),
            outline=LINE, width=max(1, lw - 1))
    d.chord([hc[0] - R * 1.05, hc[1] - R * 1.2, hc[0] + R * 1.05, hc[1] + R * 0.3], 180, 360, fill=hcol, outline=LINE, width=lw)
    d.arc([hc[0] - R * 0.7, hc[1] - R * 1.05, hc[0] + R * 0.5, hc[1] - R * 0.2], 200, 260, fill=(255, 255, 240), width=max(1, lw - 1))
    lamp_at = (hc[0] + face * R * 0.45, hc[1] - R * 0.78)
    if lamp:
        d.ellipse([lamp_at[0] - R * 0.2, lamp_at[1] - R * 0.2, lamp_at[0] + R * 0.2, lamp_at[1] + R * 0.2],
                  fill=(255, 250, 205), outline=LINE, width=max(1, lw - 1))
    return lamp_at


def figure_clip(d: ImageDraw.ImageDraw, x: float, y: float, h: float, clip: str, t: float, face: int = 1,
                expr: str = "neutral", thin: float = 0.0, lamp: bool = True, suit=SUIT, helmet: bool = True,
                scarf=BAND, angles: dict | None = None, helmet_color=HELMET, hair=None, mustache=None,
                glasses: bool = False, stripe_on: bool | None = None, beard: float = 0.0, long_hair: bool = False):
    """Draw the miner moving with a motion-capture clip (see mocap.py). Same proportions as
    `figure`; only the bone directions come from the recording."""
    from .mocap import pose_at

    a = angles if angles is not None else pose_at(clip, t)
    R, lw, L = h * 0.2, max(2, int(h * 0.03)), h * 0.19
    A1, A2, torso, tw = h * 0.18, h * 0.17, h * 0.28, h * 0.11 * (1 - 0.4 * thin)
    LW, AW = h * 0.07, h * 0.058
    pants, far_pants, far_sleeve = _tone(suit, 0.8), _tone(suit, 0.6), _tone(suit, 0.72)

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

    def leg(s, color, dark):
        k, f = legs[s]
        knee, foot = (hip[0] + k[0], hip[1] + k[1]), (hip[0] + f[0], hip[1] + f[1])
        limb(d, [hip, knee, foot], LW, color)
        boot(d, foot, h, face, dark)

    def arm(s, color):
        el = end(sh, a[f"upper_{s}"], A1)
        hd = end(el, a[f"fore_{s}"], A2)
        limb(d, [sh, el, hd], AW, color)
        hand(d, hd, h, lw)

    near, far = ("l", "r") if face == 1 else ("r", "l")  # walking right, we see the left side
    leg(far, far_pants, True)
    arm(far, far_sleeve)
    ux, uy = neck[0] - hip[0], neck[1] - hip[1]
    n = math.hypot(ux, uy) or 1
    px, py = -uy / n, ux / n
    body = [(neck[0] - px * tw, neck[1] - py * tw), (neck[0] + px * tw, neck[1] + py * tw),
            (hip[0] + px * tw * 0.95, hip[1] + py * tw * 0.95 + h * 0.03), (hip[0] - px * tw * 0.95, hip[1] - py * tw * 0.95 + h * 0.03)]
    d.polygon([jitter(p, 1, 9 + i) for i, p in enumerate(body)], fill=suit, outline=LINE, width=lw)
    _shade(d, body, suit, lw, face)
    if stripe_on if stripe_on is not None else helmet:
        stripe(d, body, h)
    leg(near, pants, False)
    arm(near, suit)
    d.polygon([(neck[0] - tw * 1.05, neck[1] - h * 0.01), (neck[0] + tw * 1.05, neck[1] - h * 0.01), (neck[0], neck[1] + h * 0.07)],
              fill=scarf, outline=LINE)
    hc = end(neck, a["neck"], R * 0.85)
    hc = (hc[0], hc[1] + _alive(x, y)[1] * h * 0.006)
    return _head(d, hc, R, lw, expr, face, lamp and helmet, helmet, helmet_color, hair, mustache, glasses, beard, long_hair), R


# the drawn "stand" pose expressed as clip angles, so a clip can blend in from standing still
STAND_ANGLES = {"spine": math.pi - 0.03, "neck": math.pi - 0.05, "thigh_l": 0.16, "shin_l": 0.12, "thigh_r": -0.14,
                "shin_r": -0.16, "upper_l": 0.22, "fore_l": 0.62, "upper_r": -0.28, "fore_r": 0.02}


def blend(a: dict, b: dict, w: float) -> dict:
    """Mix two poses (w=0 → a, w=1 → b), taking the short way round each angle."""
    out = {}
    for k in b:
        x, y = a.get(k, b[k]), b[k]
        dlt = (y - x + math.pi) % (2 * math.pi) - math.pi
        out[k] = x + dlt * w
    return out


# sitting on the floor, knees up, forearms on the knees: in clip angles so every role can sit
SIT_FLOOR_ANGLES = {"spine": math.pi - 0.12, "neck": math.pi - 0.1, "thigh_l": 2.15, "shin_l": 0.22, "thigh_r": 2.05,
                    "shin_r": 0.12, "upper_l": 0.75, "fore_l": 1.75, "upper_r": 0.6, "fore_r": 1.55}
