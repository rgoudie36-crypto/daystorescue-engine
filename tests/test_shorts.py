"""No-network tests for the Shorts opening in scripts/shorts.py: the hook layout, the voice start,
the push-in and the lift of a dark first frame."""

import math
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


# -- the subscribe pointer (experiment 17) ---------------------------------------------------------


@pytest.mark.parametrize("lt", [i / 24 for i in range(0, 73, 3)])
def test_pointer_stays_left_of_the_action_column_and_clear_of_the_title_lines(lt):
    alpha = np.asarray(shorts.pointer_layer(lt))[:, :, 3]
    ys, xs = np.where(alpha > 0)
    if lt == 0:
        assert len(xs) == 0  # nothing on the first frame: it animates in
        return
    assert xs.max() < shorts.ACTION_X  # the like / comment / share column on the right
    cx, cy = shorts.POINTER_TARGET
    # the only thing below the player's band edge is the ring round the avatar, never the title lines under it
    assert ys.max() <= cy + shorts.POINTER_RING + 4 + shorts.POINTER_LINE
    low = xs[ys > shorts.SH - shorts.UI_BOTTOM]
    assert len(low) == 0 or low.max() <= cx + shorts.POINTER_RING + 4 + shorts.POINTER_LINE
    x0, y0, x1, y1 = shorts.pointer_box()
    assert x0 <= xs.min() and xs.max() <= x1 and y0 <= ys.min() and ys.max() <= y1


def ring_alpha(img, r_off=0):
    """Alpha sampled round the ring's circle at 24 angles, and at its centre."""
    a = np.asarray(img)[:, :, 3]
    cx, cy, r = shorts.pointer_geometry()["ring"]
    pts = [a[round(cy + (r + r_off) * math.sin(t)), round(cx + (r + r_off) * math.cos(t))]
           for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    return np.array(pts), a[cy, cx]


def test_pointer_rings_the_avatar_and_leads_from_the_label():
    g = shorts.pointer_geometry()
    cx, cy, r = g["ring"]
    assert (cx, cy) == shorts.POINTER_TARGET
    assert cy > shorts.SH - shorts.UI_BOTTOM  # the target is the player's channel row
    assert g["label"][2] < shorts.ACTION_X
    sx, sy = g["start"]
    assert abs(sx - g["label"][0]) <= 6 and g["label"][1] < sy < g["label"][3]  # from the label's left edge
    end = g["path"][-1]
    assert end == (cx, cy - r)  # the line meets the ring at 12 o'clock
    early, _ = ring_alpha(shorts.pointer_layer(shorts.PT_RING - 0.05))
    assert early.max() == 0  # the ring has not started drawing
    half, _ = ring_alpha(shorts.pointer_layer(shorts.PT_RING + shorts.PT_RING_DRAW / 2))
    assert 0.2 < (half > 0).mean() < 0.8  # sweeping round
    done, centre = ring_alpha(shorts.pointer_layer(shorts.POINTER_SECONDS - 0.05))
    assert (done > 0).all() and centre == 0  # a closed ring, open in the middle so the avatar shows


def test_pointer_ring_breathes_without_bouncing():
    """After the sweep the ring only pulses (a few px, some alpha); the label and line hold still."""
    t0 = shorts.PT_RING + shorts.PT_RING_DRAW + 0.01
    frames = [np.asarray(shorts.pointer_layer(t0 + k / 24)) for k in range(0, 48, 4)]
    x0, y0, x1, y1 = shorts.pointer_geometry()["label"]
    for f in frames[1:]:
        assert np.array_equal(f[y0:y1, x0:x1], frames[0][y0:y1, x0:x1])
    alphas = [ring_alpha(Image.fromarray(f))[0].mean() for f in frames]
    assert max(alphas) - min(alphas) > 5  # it breathes


def test_pointer_label_keeps_the_brand_voice():
    text = shorts.POINTER_TEXT.lower()
    for banned in ("smash", "subscribe or", "before it's gone", "now", "don't miss", "insane"):
        assert banned not in text


def test_captions_and_source_line_move_above_the_pointer(tmp_path):
    src = srt(tmp_path, [(0, 2, "early words here"), (20, 23, "late words here")])
    shorts.captions(src, [(0, 23)], tmp_path / "cap.ass", note_from=20.0, source_from=19.0, pointer=True)
    ev = events(tmp_path / "cap.ass")
    top = shorts.pointer_box()[1]
    assert shorts.SH - ev[0][2] == shorts.CAP_BOTTOM
    src_box = shorts.source_line("Sources: Viven; Irish Examiner, 2024", tmp_path / "s.png", pointer=True)
    assert src_box[3] <= top - shorts.SRC_GAP + 1
    assert shorts.SH - ev[-1][2] <= src_box[1] - shorts.SRC_GAP


GOLD_RGB = np.array(shorts.GOLD)


def gold_share(img: np.ndarray, box) -> float:
    x0, y0, x1, y1 = (int(v) for v in box)
    crop = img[y0:y1, x0:x1].astype(int)
    return float((np.abs(crop - GOLD_RGB).sum(axis=2) < 90).mean())


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
@pytest.mark.parametrize("flag", [None, "--end-note", "--end-pointer"])
def test_rendered_short_shows_the_pointer_only_when_asked(tmp_path, monkeypatch, flag):
    """A 6 s Short cut from a synthetic episode: the pointer only with --end-pointer, the FULL VIDEO badge
    only with --end-note, neither in the opening, and nothing new in the right-hand action column."""
    (tmp_path / "out").mkdir()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=0x406080:s=1280x720:d=6:r=24",
                    "-f", "lavfi", "-i", "sine=f=220:d=6", "-shortest", "-c:v", "libx264", "-preset", "ultrafast",
                    "-c:a", "aac", str(tmp_path / "out" / "ep.mp4")], check=True)
    srt(tmp_path / "out", [(0, 6, "word")]).rename(tmp_path / "out" / "ep.srt")
    monkeypatch.setattr(shorts, "ROOT", tmp_path)
    out = tmp_path / "s.mp4"
    monkeypatch.setattr(sys, "argv", ["shorts.py", "ep", "0-6", "A B C", str(out), "0.5",
                                      *([flag] if flag else [])])
    shorts.main()
    frames = {}
    for t in (1.0, 5.8):
        png = tmp_path / f"f{t}.png"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", str(out), "-frames:v", "1",
                        str(png)], check=True)
        frames[t] = np.asarray(Image.open(png).convert("RGB"))
    w, h = shorts.note_size()
    note = (shorts.NOTE_X, shorts.NOTE_BOTTOM - h, shorts.NOTE_X + w, shorts.NOTE_BOTTOM)
    cx, cy, r = shorts.pointer_geometry()["ring"]
    line = (cx - 2, cy - r - 120, cx + 3, cy - r - 30)  # a strip of the leader line, above the ring
    early, late = frames[1.0], frames[5.8]
    assert gold_share(early, note) < 0.02 and gold_share(early, line) < 0.02  # nothing in the opening
    assert (gold_share(late, note) > 0.4) == (flag == "--end-note")  # FULL VIDEO badge only when asked
    assert (gold_share(late, line) > 0.6) == (flag == "--end-pointer")
    right = (shorts.ACTION_X, shorts.PIC_Y + 20, shorts.SW, shorts.SH - 20)
    x0, y0, x1, y1 = right
    assert np.abs(late[y0:y1, x0:x1].astype(int) - early[y0:y1, x0:x1].astype(int)).max() < 24


def test_end_note_and_end_pointer_are_exclusive(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["shorts.py", "ep", "0-6", "A B C", str(tmp_path / "s.mp4"),
                                      "--end-note", "--end-pointer"])
    with pytest.raises(SystemExit):
        shorts.main()
