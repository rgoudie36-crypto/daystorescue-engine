"""Cut a vertical YouTube Short (1080x1920) from a finished episode.

    python scripts/shorts.py ep04-thai-cave "415.35-431.75,436.73-443.6" "FOUND ALIVE AFTER 10 DAYS" out/shorts/x.mp4 [crop_x]

Segments are start-end times in seconds (or mm:ss) from the episode's .srt, joined in the order given, so a
Short can open on its strongest line. Cut each segment on whole sentences: start at a cue's start, end
just after a cue's end, never across a scene change.

Layout: the hook fills the top third in big white letters with a heavy black outline, on a dark band;
the picture fills the screen below it (scaled up and cropped to a 9:16 window at crop_x, 0..1, default
the centre), big 1-3 word captions over its lower third, and a blurred copy of the frame behind.

The opening is built to stop the swipe (short-ep04-found kept only 24% of Shorts-feed viewers): frame 0
already shows the hook and the picture (no fade from black), the voice starts within about 0.05 s (the
first segment's lead-in before the voice is trimmed), the picture pushes in from 100% to 108% over the
first 1.5 s, and a dark opening frame is lifted for the first 2 s, easing back by 3 s.
"""

from __future__ import annotations

import io
import math
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageStat

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "daystorescue" / "fonts"
SW, SH = 1080, 1920
PIC_H, PIC_Y = 1150, 600  # the picture band, under the hook band (the top third)
HOOK_TOP, HOOK_BOTTOM = 150, 570  # the hook's box: below the Shorts top bar, above the picture
HOOK_SIZES = range(132, 71, -4)  # the hook takes the largest size that fits in 3 lines
HOOK_MARGIN = 56
GOLD = (250, 196, 46)
INK = (14, 11, 10)
FPS = 24  # the engine's frame rate (daystorescue/look.py)
ZOOM, ZOOM_SECONDS = 1.08, 1.5  # the opening push-in
LIFT_SECONDS, LIFT_EASE = 2.0, 1.0  # a dark opening is lifted this long, then eased back
DARK_LUMA, TARGET_LUMA = 80, 92  # mean luma (0-255) under which the opening is lifted, and the aim
MAX_LEAD = 0.6  # never trim more than this before the first word


def ts(s: str) -> float:
    if ":" not in s:
        return float(s)
    p = [float(x) for x in s.replace(",", ".").split(":")]
    return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]


def srt_ts(t: float) -> str:
    t = max(0.0, t)
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def cues(src: Path):
    for block in src.read_text().strip().split("\n\n"):
        lines = block.split("\n")
        if len(lines) >= 3 and "-->" in lines[1]:
            a, b = (ts(x.strip()) for x in lines[1].split("-->"))
            yield a, b, " ".join(lines[2:])


def captions(src: Path, segments, dst: Path, words: int = 3) -> None:
    """Captions for the stitched clip: each cue split into chunks of up to `words` words, timed by length."""
    out, offset = [], 0.0
    for s0, s1 in segments:
        for a, b, text in cues(src):
            if b <= s0 or a >= s1:
                continue
            a, b = max(a, s0), min(b, s1)
            ws = text.split()
            chunks = [" ".join(ws[i:i + words]) for i in range(0, len(ws), words)]
            total = sum(len(c) for c in chunks) or 1
            t = a
            for c in chunks:
                d = (b - a) * len(c) / total
                out.append((offset + t - s0, offset + t + d - s0, c))
                t += d
        offset += s1 - s0
    dst.write_text("\n".join(f"{i}\n{srt_ts(a)} --> {srt_ts(b)}\n{c}\n" for i, (a, b, c) in enumerate(out, 1)))


def _font(name: str, size: int, weight: int) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONTS / name), size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def fit_hook(hook: str, max_lines: int = 3) -> tuple[ImageFont.FreeTypeFont, list[str], int]:
    """The largest hook size whose wrapped lines fit the hook box: (font, lines, line height)."""
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    words = hook.upper().split()
    for size in HOOK_SIZES:
        f = _font("InterTight-Variable.ttf", size, 900)
        lines, line = [], ""
        for w in words:
            trial = f"{line} {w}".strip()
            if d.textlength(trial, font=f) <= SW - 2 * HOOK_MARGIN:
                line = trial
            else:
                lines.append(line)
                line = w
        lines.append(line)
        lh = round(size * 1.08)
        if (len(lines) <= max_lines and all(d.textlength(l, font=f) <= SW - 2 * HOOK_MARGIN for l in lines if l)
                and len(lines) * lh <= HOOK_BOTTOM - HOOK_TOP):
            return f, [l for l in lines if l], lh
    f = _font("InterTight-Variable.ttf", HOOK_SIZES[-1], 900)
    return f, textwrap.wrap(hook.upper(), 18)[:max_lines], round(HOOK_SIZES[-1] * 1.08)


def overlay(hook: str, dst: Path) -> None:
    """The still layer: a dark band over the top third with the hook in big white letters, a heavy
    black outline and a drop shadow, and the channel tag in small gold letters under it."""
    img = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, SW, PIC_Y], fill=(*INK, 236))
    d.rectangle([0, PIC_Y - 8, SW, PIC_Y], fill=(*GOLD, 255))
    f, lines, lh = fit_hook(hook)
    stroke = max(6, f.size // 11)
    tag = _font("InterTight-Variable.ttf", 34, 700)
    t = "Full story: @DayCountFiles"
    block = len(lines) * lh
    y = HOOK_TOP + (HOOK_BOTTOM - 44 - HOOK_TOP - block) / 2
    shadow = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    for i, line in enumerate(lines):
        w = d.textlength(line, font=f)
        sd.text(((SW - w) / 2 + 6, y + i * lh + 8), line, font=f, fill=(0, 0, 0, 200),
                stroke_width=stroke, stroke_fill=(0, 0, 0, 200))
    img.alpha_composite(shadow)
    for i, line in enumerate(lines):
        w = d.textlength(line, font=f)
        d.text(((SW - w) / 2, y + i * lh), line, font=f, fill=(255, 255, 255),
               stroke_width=stroke, stroke_fill=(0, 0, 0))
    w = d.textlength(t, font=tag)
    d.text(((SW - w) / 2, HOOK_BOTTOM - 30), t, font=tag, fill=GOLD)
    img.save(dst)


def voice_onset(samples: np.ndarray, sr: int, window: float = 0.02, drop_db: float = 12.0) -> float:
    """Seconds of lead-in before the voice in a clip's opening (mono float samples): the first
    20 ms window within `drop_db` of the loudest one, less one window so the first consonant
    survives. The music bed sits well below the voice, so it does not count as a start."""
    n = max(1, int(sr * window))
    frames = len(samples) // n
    if frames == 0:
        return 0.0
    rms = np.sqrt(np.mean(samples[: frames * n].reshape(frames, n) ** 2, axis=1))
    db = 20 * np.log10(rms + 1e-9)
    hit = int(np.argmax(db >= db.max() - drop_db))
    return round(min(MAX_LEAD, max(0, hit - 1) * window), 3)


def lead_in(src: Path, start: float, seconds: float = 1.5) -> float:
    """voice_onset() for the episode's audio at `start`; 0 when it cannot be read."""
    sr = 16000
    try:
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{start:.3f}", "-t", str(seconds),
                              "-i", str(src), "-vn", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                             capture_output=True, check=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        return 0.0
    return voice_onset(np.frombuffer(raw, np.int16).astype(np.float32) / 32768, sr)


def frame_luma(src: Path, at: float = 0.0) -> float | None:
    """Mean luma (0-255) of the frame of `src` at `at` seconds, or None."""
    try:
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{at:.3f}", "-i", str(src),
                              "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
                             capture_output=True, check=True).stdout
        return ImageStat.Stat(Image.open(io.BytesIO(raw)).convert("L")).mean[0]
    except Exception:
        return None


def lift_gamma(luma: float | None) -> float:
    """Gamma for a dark opening: 1.0 (no change) at or above DARK_LUMA, else the gamma that brings
    the mean up to about TARGET_LUMA, capped at 1.7 so it stays natural."""
    if luma is None or luma >= DARK_LUMA:
        return 1.0
    m = max(luma, 8) / 255
    return round(min(1.7, max(1.0, math.log(m) / math.log(TARGET_LUMA / 255))), 3)


def opening_filters(gamma: float) -> str:
    """ffmpeg filters for the picture's opening: the push-in, and the lift when gamma > 1."""
    z = f"if(lt(it,{ZOOM_SECONDS}),1+{ZOOM - 1:.3f}*(1-pow(1-it/{ZOOM_SECONDS},2)),{ZOOM})"  # ease-out
    out = (f"zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={SW}x{PIC_H}:fps={FPS}")
    if gamma > 1.0:
        # full lift to LIFT_SECONDS, then eased back to none over LIFT_EASE
        k = f"clip(1-(t-{LIFT_SECONDS})/{LIFT_EASE},0,1)"
        out += (f",eq=gamma='1+{gamma - 1:.3f}*{k}':contrast='1+0.06*{k}'"
                f":saturation='1+0.08*{k}':eval=frame")
    return out


def clean_segments(stem: str, segments, tmp: Path):
    """Render each segment from the episode's scene file without its on-screen text (labels, title cards,
    day badge), so the picture can be cropped to 9:16 without cutting words in half. Needs the episode's
    voice cache (present after any full render). Returns None when the scene file is missing."""
    yaml_path = ROOT / "episodes" / f"{stem}.yaml"
    if not yaml_path.exists():
        return None
    sys.path.insert(0, str(ROOT))
    from daystorescue.episode import load
    from daystorescue.render import render_range
    ep = load(yaml_path, ROOT / "cache" / "voice", ROOT / "models")
    return [render_range(ep, tmp / f"seg{i}.mp4", a, b) for i, (a, b) in enumerate(segments)]


def main() -> None:
    stem, segs, hook, out = sys.argv[1:5]
    crop_x = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5
    segments = [tuple(ts(x) for x in s.split("-")) for s in segs.split(",")]
    episode = ROOT / "out" / f"{stem}.mp4"
    lead = lead_in(episode, segments[0][0]) if episode.exists() else 0.0
    if lead and segments[0][1] - segments[0][0] > lead + 1:
        segments[0] = (segments[0][0] + lead, segments[0][1])  # the voice starts on frame 0
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        captions(ROOT / "out" / f"{stem}.srt", segments, tmp / "cap.srt")
        overlay(hook, tmp / "top.png")
        clips = clean_segments(stem, segments, tmp)
        gamma = lift_gamma(frame_luma(clips[0]) if clips else frame_luma(episode, segments[0][0]))
        if clips:  # one input per clean segment, each already trimmed
            inputs = [x for c in clips for x in ("-i", str(c))]
            parts = [f"[{i}:a]afade=t=in:d={0.02 if i == 0 else 0.08},"
                     f"afade=t=out:st={max(0.0, b - a - 0.12)}:d=0.12[a{i}];"
                     for i, (a, b) in enumerate(segments)]
            labels = [f"[{i}:v][a{i}]" for i in range(len(segments))]
            ov = len(segments)
        else:  # fall back to cutting the finished episode
            inputs = ["-i", str(ROOT / "out" / f"{stem}.mp4")]
            parts, labels = [], []
            for i, (a, b) in enumerate(segments):
                parts.append(f"[0:v]trim=start={a}:end={b},setpts=PTS-STARTPTS[v{i}];"
                             f"[0:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,afade=t=in:d={0.02 if i == 0 else 0.08},"
                             f"afade=t=out:st={max(0.0, b - a - 0.12)}:d=0.12[a{i}];")
                labels.append(f"[v{i}][a{i}]")
            ov = 1
        pic_w = round(PIC_H * 16 / 9)
        x = round((pic_w - SW) * crop_x)
        # libass measures .srt sizes and margins on a 288-px-tall canvas: FontSize 14 ~ 95 px,
        # MarginV 92 puts the captions about 615 px above the bottom, over the picture's lower third
        style = ("FontName=Inter Tight,FontSize=14,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00100C0A,"
                 "BorderStyle=1,Outline=3.2,Shadow=0,Alignment=2,MarginV=92,MarginL=20,MarginR=20")
        vf = ("".join(parts) + "".join(labels) + f"concat=n={len(segments)}:v=1:a=1[cv][ca];"
              f"[cv]split[p][q];"
              f"[p]scale=-2:{SH},crop={SW}:{SH},boxblur=30:2,eq=brightness=-0.32:saturation=0.75[bg];"
              f"[q]scale={pic_w}:{PIC_H},crop={SW}:{PIC_H}:{x}:0,{opening_filters(gamma)}[fg];"
              f"[bg][fg]overlay=0:{PIC_Y}[v1];[v1][{ov}:v]overlay=0:0[v2];"
              f"[v2]subtitles={tmp / 'cap.srt'}:fontsdir={FONTS}:original_size={SW}x{SH}:force_style='{style}'[v]")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-i", str(tmp / "top.png"),
               "-filter_complex", vf, "-map", "[v]", "-map", "[ca]",
               "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)]
        subprocess.run(cmd, check=True)
    dur = sum(b - a for a, b in segments)
    print(out, round(out.stat().st_size / 1e6, 1), "MB", round(dur, 1), "s",
          f"(lead trimmed {lead:.2f}s, opening gamma {gamma})")


if __name__ == "__main__":
    main()
