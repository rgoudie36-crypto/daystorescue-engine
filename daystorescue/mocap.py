"""Real human motion for the rig, from the CMU Graphics Lab Motion Capture Database
(mocap.cs.cmu.edu: "may be copied, modified, or redistributed without permission").

`convert` reads a CMU skeleton (.asf) and motion (.amc), runs forward kinematics, looks at the
body from the side, and keeps only the 2D direction of each bone per frame at 24 fps. The rig then
re-applies those directions to its own cartoon bone lengths (short legs, big head), so the figure
moves like a person but keeps its proportions. Clips are small JSON files in daystorescue/clips/.
"""

from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np

CLIPS = Path(__file__).parent / "clips"

# rig bone -> (CMU start joint, CMU end joint). Directions are taken from start to end.
BONES = {
    "spine": ("root", "thorax"),
    "neck": ("thorax", "head"),
    "thigh_l": ("lfemur", "ltibia"), "shin_l": ("ltibia", "lfoot"),
    "thigh_r": ("rfemur", "rtibia"), "shin_r": ("rtibia", "rfoot"),
    "upper_l": ("lhumerus", "lradius"), "fore_l": ("lradius", "lwrist"),
    "upper_r": ("rhumerus", "rradius"), "fore_r": ("rradius", "rwrist"),
}


def _rot(x: float, y: float, z: float) -> np.ndarray:
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return rz @ ry @ rx


def parse_asf(text: str) -> tuple[dict, dict]:
    bones, parents, section, cur = {}, {}, None, None
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith(":"):
            section = line.split()[0]
            continue
        parts = line.split()
        if section == ":bonedata":
            if parts[0] == "begin":
                cur = {"dof": []}
            elif parts[0] == "end":
                bones[cur["name"]] = cur
            elif parts[0] == "name":
                cur["name"] = parts[1]
            elif parts[0] == "direction":
                cur["direction"] = np.array([float(v) for v in parts[1:4]])
            elif parts[0] == "length":
                cur["length"] = float(parts[1])
            elif parts[0] == "axis":
                cur["axis"] = np.radians([float(v) for v in parts[1:4]])
            elif parts[0] == "dof":
                cur["dof"] = parts[1:]
        elif section == ":hierarchy" and parts[0] != "begin" and parts[0] != "end":
            for child in parts[1:]:
                parents[child] = parts[0]
    return bones, parents


def parse_amc(text: str) -> list[dict]:
    frames, cur = [], None
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith(("#", ":")):
            continue
        parts = line.split()
        if parts[0].isdigit() and len(parts) == 1:
            cur = {}
            frames.append(cur)
        elif cur is not None:
            cur[parts[0]] = [float(v) for v in parts[1:]]
    return frames


def positions(bones: dict, parents: dict, motion: dict) -> dict:
    """World positions of every joint end for one frame (CMU convention: y is up)."""
    order, seen = [], {"root"}
    while len(order) < len(bones):
        for name in bones:
            if name not in seen and parents.get(name) in seen:
                order.append(name)
                seen.add(name)
    r = motion["root"]
    pos = {"root": np.array(r[:3])}
    mat = {"root": _rot(*np.radians(r[3:6]))}
    for name in order:
        b = bones[name]
        c = _rot(*b["axis"])
        vals = dict(zip(b["dof"], motion.get(name, [])))
        m = _rot(*np.radians([vals.get("rx", 0.0), vals.get("ry", 0.0), vals.get("rz", 0.0)]))
        mat[name] = mat[parents[name]] @ c @ m @ c.T
        pos[name] = pos[parents[name]] + b["length"] * (mat[name] @ b["direction"])
    # a joint named in BONES is the *start* of that bone, i.e. its parent's end point
    starts = {name: pos[parents[name]] for name in order}
    starts["root"] = pos["root"]
    return {"start": starts, "end": pos}


def convert(asf: Path, amc: Path, out: Path, src_fps: int = 120, fps: int = 24, start: int = 0,
            end: int | None = None, in_place: bool = True) -> Path:
    bones, parents = parse_asf(asf.read_text())
    frames = parse_amc(amc.read_text())[start:end:src_fps // fps]
    pts = [positions(bones, parents, f) for f in frames]
    # side view: the horizontal axis is the way the feet point (averaged over the clip), so a
    # person stepping backward to sit down still faces forward
    f = sum((p["end"][k] - p["start"][k]) for p in pts for k in ("lfoot", "rfoot"))
    fwd = np.array([f[0], 0.0, f[2]])
    fwd = fwd / np.linalg.norm(fwd)

    def side(v: np.ndarray) -> tuple[float, float]:
        return float(v @ fwd), float(-v[1])  # screen y grows downward

    out_frames = []
    for p in pts:
        fr = {}
        for bone, (a, b) in BONES.items():
            a_pos = p["start"][a] if a in p["start"] else p["end"][a]
            b_pos = p["start"][b] if b in p["start"] else p["end"][b]
            dx, dy = side(b_pos - a_pos)
            fr[bone] = round(math.atan2(dx, dy), 4)  # radians from straight down, + = forward
        out_frames.append(fr)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"source": f"CMU mocap {amc.name}", "fps": fps, "frames": out_frames}))
    return out


@lru_cache(maxsize=None)
def clip(name: str) -> dict:
    return json.loads((CLIPS / f"{name}.json").read_text())


EXAGGERATE = 1.3  # cartoon timing: real motion looks timid on short cartoon limbs


def pose_at(name: str, t: float, loop: bool = True, exaggerate: float = EXAGGERATE) -> dict:
    c = clip(name)
    n = len(c["frames"])
    i = int(t * c["fps"])
    fr = c["frames"][i % n if loop else min(i, n - 1)]
    out = {}
    for k, v in fr.items():
        if k in ("spine", "neck"):  # lean, measured from straight up
            up = v - math.copysign(math.pi, v)
            out[k] = math.copysign(math.pi, v) + up * exaggerate
        else:
            out[k] = v * exaggerate
    return out


def available() -> list[str]:
    return sorted(p.stem for p in CLIPS.glob("*.json"))
