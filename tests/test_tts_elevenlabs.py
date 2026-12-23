"""ElevenLabs backend, with the HTTP layer mocked: no network, no key, no spend."""

import base64
import json

import numpy as np
import pytest
import yaml

from daystorescue import tts_elevenlabs as el
from daystorescue import voice
from daystorescue.episode import load


def _ok(n_samples=2400):
    pcm = (np.sin(np.arange(n_samples) / 10) * 8000).astype("<i2").tobytes()
    body = {"audio_base64": base64.b64encode(pcm).decode(),
            "alignment": {"characters": list("Hi"), "character_start_times_seconds": [0.0, 0.05],
                          "character_end_times_seconds": [0.05, 0.1]}}
    return 200, {}, json.dumps(body).encode()


@pytest.fixture
def http(monkeypatch):
    calls, replies = [], []

    def fake_post(url, headers, body, timeout):
        calls.append({"url": url, "headers": headers, "body": json.loads(body)})
        return replies.pop(0) if replies else _ok()

    monkeypatch.setattr(el, "_post", fake_post)
    monkeypatch.setattr(el, "_sleep", lambda s: calls.append({"slept": s}))
    el.reset_counter()
    return calls, replies


def test_sample_rate_matches_engine():
    assert el.SR == voice.SR


def test_request_shape_and_decode(http, tmp_path):
    calls, _ = http
    s = el.Settings("VOICE123", stability=0.5, similarity=0.75, style=0.1)
    a = el.synth("Seventy-two days.", s, tmp_path)
    assert a.dtype == np.float32 and len(a) == 2400 and np.abs(a).max() <= 1.0
    c = calls[0]
    assert "/text-to-speech/VOICE123/with-timestamps" in c["url"] and "output_format=pcm_24000" in c["url"]
    assert c["body"]["model_id"] == "eleven_multilingual_v2"
    assert c["body"]["voice_settings"]["similarity_boost"] == 0.75
    assert "xi-api-key" in c["headers"]
    assert json.loads(next(tmp_path.glob("*.json")).read_text())["characters"] == ["H", "i"]


def test_cache_hit_costs_nothing(http, tmp_path):
    calls, _ = http
    s = el.Settings("V")
    el.synth("The tail is gone.", s, tmp_path)
    el.synth("The tail is gone.", s, tmp_path)
    assert len(calls) == 1
    assert el.chars_used() == {"billed": len("The tail is gone."), "cached": len("The tail is gone.")}


def test_cache_key_covers_settings(tmp_path):
    a = el.clip_path(tmp_path, "x", el.Settings("V", stability=0.5))
    b = el.clip_path(tmp_path, "x", el.Settings("V", stability=0.6))
    c = el.clip_path(tmp_path, "x", el.Settings("W", stability=0.5))
    assert len({a, b, c}) == 3


def test_retries_429_and_5xx_then_succeeds(http, tmp_path):
    calls, replies = http
    replies += [(429, {"Retry-After": "3"}, b"slow down"), (503, {}, b"busy"), _ok()]
    el.synth("On the radio.", el.Settings("V"), tmp_path)
    sleeps = [c["slept"] for c in calls if "slept" in c]
    assert sleeps[0] == 3.0 and len(sleeps) == 2
    assert sum("url" in c for c in calls) == 3


def test_client_error_raises_without_retry(http, tmp_path):
    calls, replies = http
    replies.append((401, {}, b'{"detail":"invalid_api_key"}'))
    with pytest.raises(el.ElevenLabsError, match="401"):
        el.synth("x", el.Settings("V"), tmp_path)
    assert sum("url" in c for c in calls) == 1
    assert el.chars_used()["billed"] == 0


def test_gives_up_after_retries(http, tmp_path):
    _, replies = http
    replies += [(500, {}, b"err")] * 3
    with pytest.raises(el.ElevenLabsError, match="500"):
        el.request("x", el.Settings("V"), retries=2)


def test_episode_yaml_selects_elevenlabs(http, tmp_path):
    calls, _ = http
    ep = tmp_path / "ep.yaml"
    ep.write_text(yaml.safe_dump({
        "voice": {"engine": "elevenlabs", "voice_id": "VID", "stability": 0.45, "style": 0.0},
        "shots": [{"line": "A plane is lying on a glacier."}, {"hold": 1.0}]}))
    e = load(ep, tmp_path / "voice", tmp_path / "models")
    assert calls[0]["url"].count("/VID/") == 1
    assert calls[0]["body"]["voice_settings"]["stability"] == 0.45
    assert calls[0]["body"]["voice_settings"]["speed"] == 1.0
    assert list((tmp_path / "voice-el").glob("*.wav"))
    assert e.shots[0].line_end - e.shots[0].line_start == pytest.approx(2400 / voice.SR)


def test_default_engine_is_still_kokoro(tmp_path):
    ep = tmp_path / "ep.yaml"
    ep.write_text(yaml.safe_dump({"shots": [{"line": "hello there"}]}))
    import daystorescue.episode as episode
    seen = []
    orig = episode.synth
    episode.synth = lambda text, v, cache, models: seen.append(v) or np.zeros(100, np.float32)
    try:
        load(ep, tmp_path / "voice", tmp_path / "models")
    finally:
        episode.synth = orig
    assert seen[0].engine == "kokoro" and seen[0].name == "am_michael" and seen[0].opts == ()


def test_silent_flag_overrides_elevenlabs(http, tmp_path):
    calls, _ = http
    ep = tmp_path / "ep.yaml"
    ep.write_text(yaml.safe_dump({"voice": {"engine": "elevenlabs", "voice_id": "VID"},
                                  "shots": [{"line": "no spend in tests"}]}))
    load(ep, tmp_path / "voice", tmp_path / "models", silent=True)
    assert calls == []


def test_kokoro_cache_names_unchanged(tmp_path):
    # Adding `opts` to Voice must not invalidate existing Kokoro clips.
    v = voice.Voice("kokoro", "am_michael", 0.9)
    import hashlib
    want = hashlib.sha1("kokoro|am_michael|0.9|hi".encode()).hexdigest()[:16]
    assert voice.clip_path(tmp_path, "hi", v).name == f"{want}.wav"


def test_quiet_lines_are_brought_up_to_the_same_level_as_the_rest():
    from daystorescue.voice import LINE_LEVEL_DB, LINE_PEAK, SR, level_line, speech_level
    t = np.arange(SR * 2) / SR
    voice = np.sin(2 * np.pi * 180 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t)) * (t % 1 < 0.7)
    for scale in (0.5, 0.1, 0.007):  # normal, 14 dB down, 37 dB down (within LINE_MAX_GAIN)
        out = level_line((voice * scale).astype(np.float32))
        assert abs(speech_level(out) - LINE_LEVEL_DB) < 0.5 and out.dtype == np.float32
    spiky = (voice * 0.01).astype(np.float32)
    spiky[100] = 0.8
    assert np.abs(level_line(spiky)).max() <= LINE_PEAK + 1e-6  # never clips
    silent = np.zeros(SR, np.float32)
    assert np.array_equal(level_line(silent), silent)


def test_the_master_is_louder_and_never_clips():
    from daystorescue.render import MASTER_CEILING, MASTER_GAIN_DB, master
    from daystorescue.voice import SR
    t = np.arange(SR * 2) / SR
    quiet = (0.1 * np.sin(2 * np.pi * 200 * t)).astype(np.float32)
    assert np.allclose(master(quiet), quiet * 10 ** (MASTER_GAIN_DB / 20), atol=1e-4)  # below the limit: gain only
    burst = quiet.copy()
    burst[SR:SR + 2400] *= 9
    out = master(burst)
    assert len(out) == len(burst) and np.abs(out).max() <= MASTER_CEILING + 0.02
    assert np.allclose(out[: SR // 2], quiet[: SR // 2] * 10 ** (MASTER_GAIN_DB / 20), atol=1e-4)
    assert np.abs(out[-2400:]).max() > 0.19  # recovered after the burst


def test_load_levels_elevenlabs_lines(tmp_path, monkeypatch):
    import daystorescue.episode as episode
    t = np.arange(voice.SR) / voice.SR
    clips = {"loud line": 0.2, "quiet line": 0.01}
    monkeypatch.setattr(episode, "synth", lambda text, v, cache, models:
                        (clips[text] * np.sin(2 * np.pi * 200 * t)).astype(np.float32))
    ep = tmp_path / "ep.yaml"
    ep.write_text(yaml.safe_dump({"voice": {"engine": "elevenlabs", "voice_id": "VID"},
                                  "shots": [{"line": "loud line"}, {"line": "quiet line"}]}))
    e = load(ep, tmp_path / "voice", tmp_path / "models")
    levels = [voice.speech_level(e.audio[int(s.line_start * voice.SR):int(s.line_end * voice.SR)]) for s in e.shots]
    assert levels == pytest.approx([voice.LINE_LEVEL_DB] * 2, abs=0.5)
