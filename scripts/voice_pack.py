"""Carry paid ElevenLabs narration to CI without the API key.

The voice cache (cache/voice-el/<hash>.wav) is gitignored and CI has no ElevenLabs key, so an
episode voiced with ElevenLabs could not be rendered by the publish workflow. This packs the
clips one episode uses into voice/<episode>/ as Opus (about 6 MB per episode instead of 30 MB of
WAV), and unpacks them back into the cache before a render. The cache is keyed by hash, so an
unpacked clip is a cache hit and nothing is billed.

    python scripts/voice_pack.py pack episodes/ep06-ralston.yaml   # here, after a voiced build
    python scripts/voice_pack.py unpack                            # in CI, before rendering

Each clip's exact sample count is kept in manifest.json and restored on unpack, so the decoded
clip has the same length as the original and the episode timing does not move.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from daystorescue import tts_elevenlabs as el  # noqa: E402

PACKS = ROOT / "voice"
CACHE = ROOT / "cache" / "voice-el"
BITRATE = "64k"


def episode_clips(episode: Path, cache: Path = CACHE) -> list[Path]:
    """The cached clip for every narrated line, in order, exactly as the loader would look it up."""
    data = yaml.safe_load(episode.read_text())
    v = data.get("voice", {})
    if v.get("engine") != "elevenlabs":
        raise SystemExit(f"{episode} is not voiced with ElevenLabs")
    opts = {k: v[k] for k in v if k not in ("engine", "voice_id", "name", "speed")}
    s = el.Settings.from_opts(v.get("voice_id") or v.get("name", ""),
                              {**opts, "speed": float(v.get("speed", 1.0))})
    lines = [shot["line"] for shot in data["shots"] if shot.get("line")]
    if (data.get("endplate") or {}).get("line"):  # the NEXT CLOCK end plate's narrated line
        lines.append(data["endplate"]["line"])
    return [el.clip_path(cache, line, s) for line in lines]


def _ffmpeg(*args: str) -> None:
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args], check=True)


def pack(episode: Path, packs: Path = PACKS, cache: Path = CACHE) -> Path:
    clips = episode_clips(episode, cache)
    missing = [c.name for c in clips if not c.exists()]
    if missing:
        raise SystemExit(f"{len(missing)} clips not in {cache}; run the voiced build first: {missing[:3]}")
    out = packs / episode.stem
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    manifest = {}
    for c in dict.fromkeys(clips):  # a line repeated word for word shares one clip
        manifest[c.stem] = sf.info(c).frames
        _ffmpeg("-i", str(c), "-c:a", "libopus", "-b:a", BITRATE, "-ac", "1", str(out / f"{c.stem}.opus"))
        if c.with_suffix(".json").exists():
            shutil.copy(c.with_suffix(".json"), out / f"{c.stem}.json")
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    return out


def unpack(packs: Path = PACKS, cache: Path = CACHE) -> int:
    """Decode every packed clip into the cache. Clips already there are left alone."""
    n = 0
    cache.mkdir(parents=True, exist_ok=True)
    for manifest in sorted(packs.glob("*/manifest.json")):
        for key, frames in json.loads(manifest.read_text()).items():
            wav = cache / f"{key}.wav"
            if wav.exists():
                continue
            with tempfile.TemporaryDirectory() as tmp:
                raw = Path(tmp) / "clip.wav"
                _ffmpeg("-i", str(manifest.parent / f"{key}.opus"), "-ar", str(el.SR), "-ac", "1", str(raw))
                a, _ = sf.read(raw, dtype="float32")
            a = np.pad(a, (0, max(0, frames - len(a))))[:frames]
            sf.write(wav, a, el.SR, subtype="PCM_16")
            align = manifest.parent / f"{key}.json"
            if align.exists():
                shutil.copy(align, cache / f"{key}.json")
            n += 1
    return n


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("pack").add_argument("episode", type=Path)
    sub.add_parser("unpack")
    a = p.parse_args()
    if a.cmd == "pack":
        out = pack(a.episode)
        size = sum(f.stat().st_size for f in out.iterdir()) / 1e6
        print(f"packed {len(list(out.glob('*.opus')))} clips -> {out.relative_to(ROOT)} ({size:.1f} MB)")
    else:
        print(f"unpacked {unpack()} clips into {CACHE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
