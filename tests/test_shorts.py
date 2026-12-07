"""No-network tests for the Shorts opening in scripts/shorts.py: the hook layout, the voice start,
the push-in and the lift of a dark first frame."""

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
