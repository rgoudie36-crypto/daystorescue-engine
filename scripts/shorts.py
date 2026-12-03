"""Cut a vertical YouTube Short (1080x1920) from a finished episode.

    python scripts/shorts.py ep04-thai-cave 06:55 07:48 "THEY'D BEEN IN THE DARK FOR 10 DAYS" out/shorts/ep04-found.mp4

Layout: the full 16:9 frame in the middle (nothing cropped, so labels survive), a blurred and darkened
copy of it filling the background, a hook line on top, the narration as large captions below, and a
small channel tag at the bottom. The captions come from the episode's own .srt, shifted to the clip.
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
VIDEO_Y = 600  # top of the 16:9 frame inside the Short
GOLD = (250, 196, 46)


def ts(s: str) -> float:
    p = [float(x) for x in s.replace(",", ".").split(":")]
    return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]


def srt_ts(t: float) -> str:
    t = max(0.0, t)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"


def cut_srt(src: Path, start: float, end: float, dst: Path) -> None:
    out, n = [], 0
    for block in src.read_text().strip().split("\n\n"):
        lines = block.split("\n")
        if len(lines) < 3 or "-->" not in lines[1]:
            continue
        a, b = (ts(x.strip()) for x in lines[1].split("-->"))
        if b <= start or a >= end:
            continue
        n += 1
        out.append(f"{n}\n{srt_ts(max(a, start) - start)} --> {srt_ts(min(b, end) - start)}\n" + "\n".join(lines[2:]) + "\n")
    dst.write_text("\n".join(out))


def overlay(hook: str, dst: Path) -> None:
    img = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(str(FONTS / "SpaceGrotesk-Variable.ttf"), 78)
    try:
        f.set_variation_by_axes([700])
    except Exception:
        pass
    lines = textwrap.wrap(hook, 18)
    y = VIDEO_Y - 60 - len(lines) * 92
    for line in lines:
        w = d.textlength(line, font=f)
        d.text(((SW - w) / 2, y), line, font=f, fill=GOLD, stroke_width=6, stroke_fill=(20, 16, 14))
        y += 92
    tag = ImageFont.truetype(str(FONTS / "InterTight-Variable.ttf"), 40)
    try:
        tag.set_variation_by_axes([700])
    except Exception:
        pass
    t = "Full story: @DayCountFiles"
    w = d.textlength(t, font=tag)
    d.rounded_rectangle([(SW - w) / 2 - 28, SH - 230, (SW + w) / 2 + 28, SH - 160], 18, fill=(20, 16, 14, 210))
    d.text(((SW - w) / 2, SH - 222), t, font=tag, fill=(244, 238, 226))
    img.save(dst)


def main() -> None:
    stem, a, b, hook, out = sys.argv[1:6]
    start, end = ts(a), ts(b)
    src = ROOT / "out" / f"{stem}.mp4"
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        cut_srt(ROOT / "out" / f"{stem}.srt", start, end, tmp / "cap.srt")
        overlay(hook, tmp / "top.png")
        # libass sizes and margins for .srt are on a 288-px-tall canvas, scaled to the video: MarginV=62 puts the
        # captions about 410 px above the bottom, in the empty band under the picture
        style = ("FontName=Inter Tight,FontSize=15,Bold=1,PrimaryColour=&H00F4EEE6,OutlineColour=&H00141010,"
                 "BorderStyle=1,Outline=3,Shadow=0,Alignment=2,MarginV=62,MarginL=24,MarginR=24")
        vf = (f"[0:v]split[a][b];"
              f"[a]scale=-2:{SH},crop={SW}:{SH},boxblur=28:2,eq=brightness=-0.28:saturation=0.8[bg];"
              f"[b]scale={SW}:-2[fg];"
              f"[bg][fg]overlay=0:{VIDEO_Y}[v1];[v1][1:v]overlay=0:0[v2];"
              f"[v2]subtitles={tmp / 'cap.srt'}:fontsdir={FONTS}:original_size={SW}x{SH}:force_style='{style}'[v]")
        dur = end - start
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{start}", "-t", f"{dur}", "-i", str(src), "-i", str(tmp / "top.png"),
               "-filter_complex", vf, "-map", "[v]", "-map", "0:a",
               "-af", f"afade=t=in:d=0.3,afade=t=out:st={dur - 0.6}:d=0.6",
               "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)]
        subprocess.run(cmd, check=True)
    print(out, round(out.stat().st_size / 1e6, 1), "MB", round(dur, 1), "s")


if __name__ == "__main__":
    main()
