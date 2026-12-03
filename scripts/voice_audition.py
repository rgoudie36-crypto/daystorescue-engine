"""Narrator audition: voice the episode 5 cold open plus the start of DAY 1 and three lines with the
hard names (Canessa, Parrado, Turcatti) in several ElevenLabs voices, then measure each clip.

    python scripts/voice_audition.py --dry-run                     # print the text and its cost
    python scripts/voice_audition.py name1=VOICE_ID name2=VOICE_ID  # generate (paid) and measure
    python scripts/voice_audition.py --measure                     # re-measure cached clips only

Clips go to cache/voice-el/audition/ (gitignored). A clip already there is not paid for again.
Measures: duration, words per minute, pauses over 0.4 s, peak dBFS and clipped samples, and
integrated loudness / loudness range from ffmpeg's ebur128 filter.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from daystorescue import tts_elevenlabs as el  # noqa: E402

OUT = ROOT / "cache" / "voice-el" / "audition"
SCRIPT = ROOT / "episodes" / "ep05-andes-script.md"
NAME_LINES = ("Two of the passengers are medical students", "Not everyone could. Numa Turcatti",
              "On day sixty-three, Parrado reaches")


def narration(section: str) -> list[str]:
    t = SCRIPT.read_text()
    block = t.split(f"## {section}", 1)[1].split("\n## ", 1)[0]
    return [re.sub(r"\s*(\[\d+\])+", "", ln[2:]).strip() for ln in block.splitlines()
            if ln.startswith("> ") and ln[2:].strip()]


def audition_text() -> str:
    every = [ln for sec in ("0.", "1.", "2.", "3.", "4.", "9.") for ln in narration(sec)]
    names = [next(ln for ln in every if ln.startswith(p)) for p in NAME_LINES]
    return "\n\n".join(narration("0.") + narration("1.")[:6] + names)


def measure(wav: Path, text: str) -> dict:
    import soundfile as sf
    a, sr = sf.read(wav, dtype="float32")
    dur = len(a) / sr
    frame = int(0.02 * sr)
    env = np.sqrt(np.mean(a[: len(a) // frame * frame].reshape(-1, frame) ** 2, axis=1) + 1e-12)
    quiet = 20 * np.log10(env) < -45
    pauses, run = [], 0
    for q in quiet:
        if q:
            run += 1
        else:
            if run * 0.02 >= 0.4:
                pauses.append(run * 0.02)
            run = 0
    r = subprocess.run(["ffmpeg", "-nostats", "-i", str(wav), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr.split("Summary:")[-1]
    num = lambda k: float(re.search(rf"{k}:\s+(-?[\d.]+)", r).group(1))  # noqa: E731
    return {"seconds": round(dur, 1), "wpm": round(len(text.split()) / dur * 60),
            "pauses_over_0.4s": len(pauses), "mean_pause_s": round(float(np.mean(pauses)), 2) if pauses else 0,
            "peak_dbfs": round(float(20 * np.log10(np.abs(a).max() + 1e-12)), 1),
            "clipped_samples": int((np.abs(a) >= 0.999).sum()),
            "lufs_i": num("I"), "lra_lu": num("LRA")}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("voices", nargs="*", help="name=voice_id")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--measure", action="store_true")
    p.add_argument("--model", default=el.DEFAULT_MODEL)
    a = p.parse_args()
    text = audition_text()
    if a.dry_run:
        print(text, f"\n\n{len(text)} characters per voice", sep="")
        return
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "transcript.txt").write_text(text)
    import soundfile as sf
    for spec in a.voices:
        name, vid = spec.split("=", 1)
        wav = OUT / f"{name}.wav"
        if not wav.exists():
            audio, align = el.request(text, el.Settings(vid, model=a.model, style=0.0))
            sf.write(wav, audio, el.SR, subtype="PCM_16")
            (OUT / f"{name}.json").write_text(json.dumps({"voice_id": vid, "alignment": align}))
            print(f"[elevenlabs] {name}: {len(text)} chars billed")
    report = {w.stem: measure(w, text) for w in sorted(OUT.glob("*.wav"))}
    (OUT / "measures.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
