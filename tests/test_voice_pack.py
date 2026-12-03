import importlib.util
import shutil
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf
import yaml

from daystorescue import tts_elevenlabs as el

pytestmark = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="needs ffmpeg")

spec = importlib.util.spec_from_file_location("voice_pack", Path(__file__).parent.parent / "scripts" / "voice_pack.py")
vp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vp)


def _episode(tmp_path):
    ep = tmp_path / "ep99-test.yaml"
    ep.write_text(yaml.safe_dump({
        "voice": {"engine": "elevenlabs", "voice_id": "abc", "model": "eleven_multilingual_v2", "speed": 1.0},
        "shots": [{"line": "Day one."}, {"hold": 2}, {"line": "Day two, the water runs out."}],
    }))
    return ep


def test_packed_clips_unpack_to_cache_hits_of_the_same_length(tmp_path):
    ep, cache, packs = _episode(tmp_path), tmp_path / "cache", tmp_path / "voice"
    cache.mkdir()
    clips = vp.episode_clips(ep, cache)
    assert len(clips) == 2
    t = np.arange(int(1.37 * el.SR)) / el.SR
    for i, c in enumerate(clips):
        sf.write(c, 0.3 * np.sin(2 * np.pi * (220 + 110 * i) * t), el.SR, subtype="PCM_16")
        c.with_suffix(".json").write_text('{"characters": []}')
    want = {c.name: sf.info(c).frames for c in clips}

    vp.pack(ep, packs, cache)
    shutil.rmtree(cache)
    assert vp.unpack(packs, cache) == 2

    for c in clips:
        assert c.exists() and c.with_suffix(".json").exists()
        assert sf.info(c).frames == want[c.name]
        assert sf.info(c).samplerate == el.SR
    assert vp.unpack(packs, cache) == 0  # already there: nothing redone


def test_pack_refuses_when_a_clip_was_never_voiced(tmp_path):
    with pytest.raises(SystemExit):
        vp.pack(_episode(tmp_path), tmp_path / "voice", tmp_path / "empty")
