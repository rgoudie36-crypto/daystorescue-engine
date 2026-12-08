"""Cut a vertical YouTube Short (1080x1920) from a finished episode.

    python scripts/shorts.py ep04-thai-cave "415.35-431.75,436.73-443.6" "FOUND ALIVE AFTER 10 DAYS" out/shorts/x.mp4 [crop_x] [--end-note]

Segments are start-end times in seconds (or mm:ss) from the episode's .srt, joined in the order given, so a
Short can open on its strongest line. Cut each segment on whole sentences: start at a cue's start, end
just after a cue's end, never across a scene change.

Layout: the hook fills the top third in big white letters with a heavy black outline, on a dark band;
the picture fills the screen below it (scaled up and cropped to a 9:16 window at crop_x, 0..1, default
the centre), big 1-3 word captions low in the picture (clear of faces in the middle of the frame and
of the player's title and channel name over the bottom 420 px), and a blurred copy of the frame behind.
The channel tag sits under the hook with at least TAG_GAP px of clear space.

--end-note adds a gold "FULL VIDEO" badge with an arrow pointing down for the last 3 s, on the left
just above the player's UI, where the Related video link shows; captions in those seconds move up
to clear it. Off by default (publish/queue.yaml: settings shorts_end_note, per-item end_note).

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
TAG_TEXT, TAG_Y, TAG_SIZE = "Full story: @DayCountFiles", 540, 34  # the channel tag under the hook
TAG_GAP = 32  # clear space between the hook's outlined letters and the tag
UI_BOTTOM = 420  # the Shorts player covers the bottom of the frame: title, channel name, related video
# Captions sit in the lower third of the picture, clear of the frame's centre (faces) and above the
# player's UI: the bottom of a caption line is CAP_BOTTOM px from the top of the frame.
CAP_SIZE, CAP_OUTLINE, CAP_BOTTOM = 93, 21, SH - UI_BOTTOM - 20
# The optional end note (off unless asked for): a "FULL VIDEO" badge with an arrow pointing down at
# the Related video link, which the player shows on the left just above the channel name.
END_NOTE_SECONDS, END_NOTE_FADE = 3.0, 0.25
NOTE_X, NOTE_BOTTOM = 40, SH - UI_BOTTOM - 12
NOTE_TEXT, NOTE_TEXT_SIZE, NOTE_H, NOTE_PAD, NOTE_ARROW = "FULL VIDEO", 50, 86, 26, 40
NOTE_GAP = 26  # captions shown with the end note move up to clear the badge by this much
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


def caption_chunks(src: Path, segments, words: int = 3) -> list[tuple[float, float, str]]:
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
    return out


def ass_ts(t: float) -> str:
    cs = int(round(max(0.0, t) * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def caption_bottom(start: float, end: float, note_from: float | None) -> int:
    """Where the bottom of a caption shown from `start` to `end` sits (px from the top): CAP_BOTTOM,
    or above the end-note badge when it is on screen at the same time."""
    if note_from is not None and end > note_from:
        return NOTE_BOTTOM - note_size()[1] - NOTE_GAP
    return CAP_BOTTOM


def captions(src: Path, segments, dst: Path, note_from: float | None = None, words: int = 3) -> None:
    """The burned-in captions as an .ass file on a 1080x1920 canvas, so every position is in frame
    pixels. `note_from`: when the end note shows, captions from then on are raised above it."""
    head = ("[Script Info]\nScriptType: v4.00+\n"
            f"PlayResX: {SW}\nPlayResY: {SH}\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
            "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, "
            "Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            f"Style: Cap,Inter Tight,{CAP_SIZE},&H00FFFFFF,&H00FFFFFF,&H00100C0A,&H00000000,-1,0,0,0,100,100,"
            f"0,0,1,{CAP_OUTLINE},0,2,60,60,{SH - CAP_BOTTOM},1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    lines = []
    for a, b, text in caption_chunks(src, segments, words):
        text = text.replace("\\", "/").replace("{", "(").replace("}", ")")
        lines.append(f"Dialogue: 0,{ass_ts(a)},{ass_ts(b)},Cap,,0,0,{SH - caption_bottom(a, b, note_from)},,{text}")
    dst.write_text(head + "\n".join(lines) + "\n")


def _font(name: str, size: int, weight: int) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONTS / name), size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def hook_layout(hook: str, max_lines: int = 3) -> dict:
    """The hook at the largest size whose wrapped lines fit the width and whose outlined letters fit
    between HOOK_TOP and TAG_GAP above the channel tag, centred in that space. Returns font, lines,
    line height, stroke, y (where the first line is drawn) and the ink's top and bottom."""
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    words = hook.upper().split()
    space_bottom = tag_box()[1] - TAG_GAP
    best = None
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
        lines = [l for l in lines if l]
        lh = round(size * 1.08)
        stroke = max(6, size // 11)
        boxes = [d.textbbox((0, 0), l, font=f, stroke_width=stroke) for l in lines]
        top, bottom = min(b[1] for b in boxes), (len(lines) - 1) * lh + max(b[3] for b in boxes)
        best = dict(font=f, lines=lines, lh=lh, stroke=stroke, ink=(top, bottom))
        if (len(lines) <= max_lines and all(d.textlength(l, font=f) <= SW - 2 * HOOK_MARGIN for l in lines)
                and bottom - top <= space_bottom - HOOK_TOP):
            break
    top, bottom = best["ink"]
    y = HOOK_TOP + (space_bottom - HOOK_TOP - (bottom - top)) / 2 - top
    best.update(y=y, ink_top=y + top, ink_bottom=y + bottom)
    return best


def fit_hook(hook: str, max_lines: int = 3) -> tuple[ImageFont.FreeTypeFont, list[str], int]:
    """(font, lines, line height) of hook_layout()."""
    h = hook_layout(hook, max_lines)
    return h["font"], h["lines"], h["lh"]


def tag_box() -> tuple[int, int, int, int]:
    """The channel tag's ink box (left, top, right, bottom) in frame pixels."""
    f = _font("InterTight-Variable.ttf", TAG_SIZE, 700)
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    w = d.textlength(TAG_TEXT, font=f)
    x0, y0, x1, y1 = d.textbbox(((SW - w) / 2, TAG_Y), TAG_TEXT, font=f)
    return round(x0), round(y0), round(x1), round(y1)


def overlay(hook: str, dst: Path) -> None:
    """The still layer: a dark band over the top third with the hook in big white letters, a heavy
    black outline and a drop shadow, and the channel tag in small gold letters under it."""
    img = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, SW, PIC_Y], fill=(*INK, 236))
    d.rectangle([0, PIC_Y - 8, SW, PIC_Y], fill=(*GOLD, 255))
    h = hook_layout(hook)
    f, lines, lh, stroke, y = h["font"], h["lines"], h["lh"], h["stroke"], h["y"]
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
    tag = _font("InterTight-Variable.ttf", TAG_SIZE, 700)
    w = d.textlength(TAG_TEXT, font=tag)
    d.text(((SW - w) / 2, TAG_Y), TAG_TEXT, font=tag, fill=GOLD)
    img.save(dst)


def note_size() -> tuple[int, int]:
    """(width, height) of the end-note badge."""
    f = _font("InterTight-Variable.ttf", NOTE_TEXT_SIZE, 900)
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    w = d.textlength(NOTE_TEXT, font=f)
    return round(NOTE_PAD + w + NOTE_PAD * 0.7 + NOTE_ARROW + NOTE_PAD), NOTE_H


def end_note(dst: Path) -> tuple[int, int, int, int]:
    """The end-note layer: a gold badge, "FULL VIDEO" in heavy black letters and a black arrow
    pointing down, at the left just above the player's bottom UI, where the Related video link shows.
    Returns the badge's box (left, top, right, bottom) in frame pixels."""
    w, h = note_size()
    x0, y1 = NOTE_X, NOTE_BOTTOM
    x1, y0 = x0 + w, y1 - h
    img = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    sh = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0 - 4, y0 - 4, x1 + 4, y1 + 4], radius=h // 2 + 4, fill=(0, 0, 0, 150))
    img.alpha_composite(sh)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, y0, x1, y1], radius=h // 2, fill=(*GOLD, 255), outline=(*INK, 255), width=4)
    f = _font("InterTight-Variable.ttf", NOTE_TEXT_SIZE, 900)
    bx = d.textbbox((0, 0), NOTE_TEXT, font=f)
    ty = y0 + (h - (bx[3] - bx[1])) / 2 - bx[1]
    d.text((x0 + NOTE_PAD, ty), NOTE_TEXT, font=f, fill=(*INK, 255))
    # the arrow: a shaft and a head, pointing down at the Related video link
    ax = x0 + NOTE_PAD + d.textlength(NOTE_TEXT, font=f) + NOTE_PAD * 0.7 + NOTE_ARROW / 2
    top, tip = y0 + 18, y1 - 16
    shaft = 11
    d.rectangle([ax - shaft / 2, top, ax + shaft / 2, tip - 18], fill=(*INK, 255))
    d.polygon([(ax - NOTE_ARROW / 2, tip - 22), (ax + NOTE_ARROW / 2, tip - 22), (ax, tip)], fill=(*INK, 255))
    img.save(dst)
    return x0, y0, x1, y1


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
    args = [a for a in sys.argv[1:] if a != "--end-note"]
    with_note = "--end-note" in sys.argv[1:]
    stem, segs, hook, out = args[:4]
    crop_x = float(args[4]) if len(args) > 4 else 0.5
    segments = [tuple(ts(x) for x in s.split("-")) for s in segs.split(",")]
    episode = ROOT / "out" / f"{stem}.mp4"
    lead = lead_in(episode, segments[0][0]) if episode.exists() else 0.0
    if lead and segments[0][1] - segments[0][0] > lead + 1:
        segments[0] = (segments[0][0] + lead, segments[0][1])  # the voice starts on frame 0
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        dur = sum(b - a for a, b in segments)
        note_from = max(0.0, dur - END_NOTE_SECONDS) if with_note else None
        captions(ROOT / "out" / f"{stem}.srt", segments, tmp / "cap.ass", note_from)
        overlay(hook, tmp / "top.png")
        if with_note:
            end_note(tmp / "note.png")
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
        vf = ("".join(parts) + "".join(labels) + f"concat=n={len(segments)}:v=1:a=1[cv][ca];"
              f"[cv]split[p][q];"
              f"[p]scale=-2:{SH},crop={SW}:{SH},boxblur=30:2,eq=brightness=-0.32:saturation=0.75[bg];"
              f"[q]scale={pic_w}:{PIC_H},crop={SW}:{PIC_H}:{x}:0,{opening_filters(gamma)}[fg];"
              f"[bg][fg]overlay=0:{PIC_Y}[v1];[v1][{ov}:v]overlay=0:0[v2];"
              f"[v2]subtitles={tmp / 'cap.ass'}:fontsdir={FONTS}[v3];")
        if with_note:  # the badge fades in over the last END_NOTE_SECONDS
            vf += (f"[{ov + 1}:v]format=rgba,fade=t=in:st={note_from:.3f}:d={END_NOTE_FADE}:alpha=1[note];"
                   f"[v3][note]overlay=0:0:enable='gte(t,{note_from:.3f})'[v]")
            note_in = ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", str(tmp / "note.png")]
        else:
            vf += "[v3]null[v]"
            note_in = []
        cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-i", str(tmp / "top.png"), *note_in,
               "-filter_complex", vf, "-map", "[v]", "-map", "[ca]",
               "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)]
        subprocess.run(cmd, check=True)
    print(out, round(out.stat().st_size / 1e6, 1), "MB", round(dur, 1), "s",
          f"(lead trimmed {lead:.2f}s, opening gamma {gamma}, end note {'on' if with_note else 'off'})")


if __name__ == "__main__":
    main()
