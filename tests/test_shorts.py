"""No-network tests for the Shorts opening in scripts/shorts.py: the hook layout, the voice start,
the push-in and the lift of a dark first frame."""

import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import publish  # noqa: E402
import shorts  # noqa: E402


def queued_hooks():
    return [i.hook for i in publish.load_queue().items if i.kind == "short"]


@pytest.mark.parametrize("hook", queued_hooks())
def test_every_queued_hook_is_big_and_fits_the_top_third(hook):
    f, lines, lh = shorts.fit_hook(hook)
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    assert 1 <= len(lines) <= 3
    assert f.size >= 96, (hook, f.size)  # readable at a glance on a phone
    assert all(d.textlength(l, font=f) <= shorts.SW - 2 * shorts.HOOK_MARGIN for l in lines)
    assert " ".join(lines) == hook.upper()
    assert shorts.HOOK_TOP + len(lines) * lh <= shorts.PIC_Y


def test_overlay_puts_white_hook_on_a_dark_band(tmp_path):
    shorts.overlay("SEDATE THEM. THEN DIVE.", tmp_path / "top.png")
    img = Image.open(tmp_path / "top.png").convert("RGBA")
    assert img.size == (shorts.SW, shorts.SH)
    band = np.asarray(img.crop((0, 0, shorts.SW, shorts.PIC_Y)))
    white = np.all(band > 240, axis=2).mean()
    assert white > 0.06  # the hook fills the band
    assert img.getpixel((5, 5))[3] > 200  # the band is solid
    assert img.getpixel((shorts.SW // 2, shorts.PIC_Y + 300))[3] == 0  # the picture shows through


def test_voice_onset_trims_the_lead_in_but_not_the_first_word():
    sr = 16000
    t = np.arange(int(sr * 1.5)) / sr
    bed = 0.004 * np.sin(2 * np.pi * 110 * t)  # quiet music bed
    voice = np.where(t >= 0.3, 0.3 * np.sin(2 * np.pi * 220 * t), 0)
    lead = shorts.voice_onset((bed + voice).astype(np.float32), sr)
    assert 0.24 <= lead <= 0.3
    assert shorts.voice_onset(voice[int(0.3 * sr):].astype(np.float32), sr) == 0.0
    assert shorts.voice_onset(np.zeros(10, np.float32), sr) == 0.0
    late = np.where(t >= 1.2, 0.3 * np.sin(2 * np.pi * 220 * t), 0.0).astype(np.float32)
    assert shorts.voice_onset(late, sr) == shorts.MAX_LEAD


def test_only_a_dark_opening_is_lifted():
    assert shorts.lift_gamma(None) == 1.0
    assert shorts.lift_gamma(120) == 1.0
    assert shorts.lift_gamma(shorts.DARK_LUMA) == 1.0
    g56, g35 = shorts.lift_gamma(56), shorts.lift_gamma(35)
    assert 1.0 < g56 < g35 <= 1.7
    assert abs(255 * (56 / 255) ** (1 / g56) - shorts.TARGET_LUMA) < 2


def test_opening_filters_push_in_and_lift():
    f = shorts.opening_filters(1.0)
    assert f.startswith("zoompan=") and f"{shorts.SW}x{shorts.PIC_H}" in f and "eq=" not in f
    assert f"fps={shorts.FPS}" in f
    assert "eq=gamma=" in shorts.opening_filters(1.4)


# -- placement: the tag under the hook, the captions, the optional end note -----------------------


@pytest.mark.parametrize("hook", queued_hooks())
def test_the_channel_tag_has_clear_space_under_every_hook(hook):
    h = shorts.hook_layout(hook)
    tag_top = shorts.tag_box()[1]
    assert h["ink_bottom"] + 30 <= tag_top, (hook, h["ink_bottom"], tag_top)
    assert h["ink_top"] >= shorts.HOOK_TOP - 1  # below the Shorts top bar
    assert shorts.tag_box()[3] < shorts.PIC_Y - 8  # the tag stays above the gold rule


def test_overlay_leaves_a_gap_between_a_three_line_hook_and_the_tag(tmp_path):
    hook = "AN 800-POUND BOULDER WON'T MOVE"
    assert len(shorts.fit_hook(hook)[1]) == 3
    shorts.overlay(hook, tmp_path / "top.png")
    a = np.asarray(Image.open(tmp_path / "top.png").convert("RGB")).astype(int)
    white = np.where((a[:shorts.PIC_Y - 8] > 235).all(axis=2).any(axis=1))[0]
    gold = np.where(((abs(a[:shorts.PIC_Y - 8] - shorts.GOLD) < 40).all(axis=2)).sum(axis=1) > 3)[0]
    assert gold.min() - white.max() >= 30


def srt(tmp_path, cues):
    p = tmp_path / "ep.srt"
    p.write_text("\n".join(f"{n}\n{shorts.srt_ts(a)} --> {shorts.srt_ts(b)}\n{t}\n"
                           for n, (a, b, t) in enumerate(cues, 1)))
    return p


def events(ass: Path):
    out = []
    for line in ass.read_text().splitlines():
        if line.startswith("Dialogue:"):
            f = line.split(",", 9)
            out.append((shorts.ts(f[1]), shorts.ts(f[2]), int(f[7]), f[9]))
    return out


def test_captions_sit_low_in_the_picture_above_the_player_ui(tmp_path):
    src = srt(tmp_path, [(10, 12, "one two three four"), (12.5, 14, "five six")])
    shorts.captions(src, [(10, 14)], tmp_path / "cap.ass")
    ev = events(tmp_path / "cap.ass")
    assert [e[3] for e in ev] == ["one two three", "four", "five six"]
    style = next(l for l in (tmp_path / "cap.ass").read_text().splitlines() if l.startswith("Style: Cap"))
    margin_v = int(style.split(",")[-2])
    bottom = shorts.SH - margin_v
    assert shorts.PIC_Y + shorts.PIC_H * 2 / 3 <= bottom <= shorts.SH - shorts.UI_BOTTOM
    assert all(shorts.SH - e[2] == bottom for e in ev)  # no end note: every caption in the usual place


def test_end_note_is_left_just_above_the_ui_and_captions_move_up_to_clear_it(tmp_path):
    x0, y0, x1, y1 = shorts.end_note(tmp_path / "note.png")
    assert x0 < 100 and x1 < shorts.SW / 2  # left, where the Related video link shows
    assert shorts.SH - shorts.UI_BOTTOM - 40 <= y1 <= shorts.SH - shorts.UI_BOTTOM
    alpha = np.asarray(Image.open(tmp_path / "note.png"))[:, :, 3]
    ys, xs = np.where(alpha > 0)
    assert ys.max() <= shorts.SH - shorts.UI_BOTTOM and xs.max() < shorts.SW / 2
    src = srt(tmp_path, [(0, 2, "early words here"), (20, 23, "late words here")])
    shorts.captions(src, [(0, 23)], tmp_path / "cap.ass", note_from=20.0)
    ev = events(tmp_path / "cap.ass")
    assert shorts.SH - ev[0][2] == shorts.CAP_BOTTOM  # before the note: the usual place
    raised = shorts.SH - ev[-1][2]
    assert ev[-1][0] >= 20 and raised <= y0 - shorts.NOTE_GAP  # with the note: above the badge


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_rendered_captions_and_end_note_do_not_collide(tmp_path):
    src = srt(tmp_path, [(0, 1, "Thirty-three times."), (1, 3, "Thirty-three times.")])
    shorts.captions(src, [(0, 3)], tmp_path / "cap.ass", note_from=1.0)
    box = shorts.end_note(tmp_path / "note.png")
    rows = {}
    for t in (0.5, 2.0):
        png = tmp_path / f"f{t}.png"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                        f"color=c=black:s={shorts.SW}x{shorts.SH}:d=3:r=24", "-vf",
                        f"subtitles={tmp_path / 'cap.ass'}:fontsdir={shorts.FONTS}", "-ss", str(t),
                        "-frames:v", "1", str(png)], check=True)
        a = np.asarray(Image.open(png).convert("L"))
        ys = np.where((a > 200).any(axis=1))[0]
        rows[t] = (ys.min(), ys.max())
    top, bottom = rows[0.5]
    assert top > shorts.PIC_Y + shorts.PIC_H / 2  # below the middle of the picture, where faces are
    assert bottom < shorts.SH - shorts.UI_BOTTOM
    assert rows[2.0][1] < box[1] - 10  # with the note on, the caption ends above the badge
