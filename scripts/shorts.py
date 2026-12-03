"""Cut a vertical YouTube Short (1080x1920) from a finished episode.

    python scripts/shorts.py ep04-thai-cave "415.35-431.75,436.73-443.6" "FOUND ALIVE AFTER 10 DAYS" out/shorts/x.mp4 [crop_x]

Segments are start-end times in seconds (or mm:ss) from the episode's .srt, joined in the order given, so a
Short can open on its strongest line. Cut each segment on whole sentences: start at a cue's start, end
just after a cue's end, never across a scene change.

Layout: the picture fills most of the screen (scaled up and cropped to a 9:16 window at crop_x, 0..1,
default the centre), a hook line in the band above it, big 1-3 word captions over its lower third, a
small channel tag under it (clear of the Shorts buttons), and a blurred copy of the frame behind.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "daystorescue" / "fonts"
SW, SH = 1080, 1920
PIC_H, PIC_Y = 1150, 330  # the picture band
GOLD = (250, 196, 46)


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


def overlay(hook: str, dst: Path) -> None:
    img = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(str(FONTS / "SpaceGrotesk-Variable.ttf"), 76)
    try:
        f.set_variation_by_axes([700])
    except Exception:
        pass
    lines = textwrap.wrap(hook, 20)
    y = PIC_Y - 40 - len(lines) * 88
    for line in lines:
        w = d.textlength(line, font=f)
        d.text(((SW - w) / 2, y), line, font=f, fill=GOLD, stroke_width=6, stroke_fill=(20, 16, 14))
        y += 88
    tag = ImageFont.truetype(str(FONTS / "InterTight-Variable.ttf"), 38)
    try:
        tag.set_variation_by_axes([700])
    except Exception:
        pass
    t = "Full story: @DayCountFiles"
    w = d.textlength(t, font=tag)
    ty = PIC_Y + PIC_H + 40
    d.rounded_rectangle([(SW - w) / 2 - 26, ty - 10, (SW + w) / 2 + 26, ty + 56], 18, fill=(20, 16, 14, 215))
    d.text(((SW - w) / 2, ty), t, font=tag, fill=(244, 238, 226))
    img.save(dst)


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
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        captions(ROOT / "out" / f"{stem}.srt", segments, tmp / "cap.srt")
        overlay(hook, tmp / "top.png")
        clips = clean_segments(stem, segments, tmp)
        if clips:  # one input per clean segment, each already trimmed
            inputs = [x for c in clips for x in ("-i", str(c))]
            parts = [f"[{i}:a]afade=t=in:d=0.08,afade=t=out:st={max(0.0, b - a - 0.12)}:d=0.12[a{i}];"
                     for i, (a, b) in enumerate(segments)]
            labels = [f"[{i}:v][a{i}]" for i in range(len(segments))]
            ov = len(segments)
        else:  # fall back to cutting the finished episode
            inputs = ["-i", str(ROOT / "out" / f"{stem}.mp4")]
            parts, labels = [], []
            for i, (a, b) in enumerate(segments):
                parts.append(f"[0:v]trim=start={a}:end={b},setpts=PTS-STARTPTS[v{i}];"
                             f"[0:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,afade=t=in:d=0.08,"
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
              f"[q]scale={pic_w}:{PIC_H},crop={SW}:{PIC_H}:{x}:0[fg];"
              f"[bg][fg]overlay=0:{PIC_Y}[v1];[v1][{ov}:v]overlay=0:0[v2];"
              f"[v2]subtitles={tmp / 'cap.srt'}:fontsdir={FONTS}:original_size={SW}x{SH}:force_style='{style}'[v]")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-i", str(tmp / "top.png"),
               "-filter_complex", vf, "-map", "[v]", "-map", "[ca]",
               "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)]
        subprocess.run(cmd, check=True)
    dur = sum(b - a for a, b in segments)
    print(out, round(out.stat().st_size / 1e6, 1), "MB", round(dur, 1), "s")


if __name__ == "__main__":
    main()
