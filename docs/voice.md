# Narrator voice (ElevenLabs)

**Status: backend built and tested; voice NOT yet chosen.** The audition could not run: the key in the
environment is an ElevenLabs *API key ID*, not the secret key (ElevenLabs answers
`api_key_id_used_as_api_key`; real keys start with `sk_`). Until the owner saves the real key in the
session's network secrets for `api.elevenlabs.io` (header `xi-api-key`), every episode stays on Kokoro.

## How an episode uses it

```yaml
voice: {engine: elevenlabs, voice_id: <id>, model: eleven_multilingual_v2,
        stability: 0.5, similarity: 0.75, style: 0.0, speed: 1.0}
```

Leave `voice:` out (or `engine: kokoro`) for the free local voice; that is still the default.
Clips cache in `cache/voice-el/` keyed by text + voice + model + settings, so re-renders cost nothing;
changing any setting re-bills every line. Each render prints characters billed vs. served from cache.

## Settings (starting point, to confirm by ear)

| setting | value | why |
|---|---|---|
| model | `eleven_multilingual_v2` | steadiest long-form English read; 1 credit per character |
| stability | 0.5 | below ~0.4 the read drifts in mood between lines; above ~0.7 it goes flat |
| similarity | 0.75 | ElevenLabs default; higher exaggerates artefacts |
| style | 0.0–0.1 | style adds drama and latency; this channel wants restraint |
| speed | 1.0 | pace comes from the writing and the 0.45 s line gap, not the voice |

## Cost

- Characters per episode: episode 5 has 14,955 narration characters for ~21 minutes, so a
  **15-minute episode is about 10,700 characters** (call it 11,000 with retakes).
- Creator plan: 100,000 credits a month for $22 (pricing as of 2025, check the plan page before
  relying on it) → about **$0.22 per 1,000 characters**, ~**$2.40 per 15-minute episode**, and
  roughly **9 episodes a month** inside the allowance. Retakes of a single line cost only that line.

## Audition (to run once the key works)

`scripts/voice_audition.py` voices the episode 5 cold open, the start of DAY 1 and three lines with
Canessa, Parrado and Turcatti: 1,268 characters a voice, about 80 seconds of audio.

```
python scripts/voice_audition.py --dry-run
python scripts/voice_audition.py a=<id> b=<id> c=<id> d=<id>   # ~5,100 characters for four
```

It writes wavs plus `measures.json` (wpm, pauses, peak, clipped samples, EBU R128 loudness) to
`cache/voice-el/audition/`. Candidates to audition, from the ElevenLabs premade set (IDs to be
confirmed against `GET /v1/voices` when the key works; premade voices are cleared for commercial use
on paid plans):

| name | voice_id | why |
|---|---|---|
| Bill | `pqHfZKP75CvOlQylNhV4` | older American male, documentary register |
| Brian | `nPczCjzI2devNBz1zQrb` | deep, resonant American narrator |
| Adam | `pNInz6obpgDQGcFmaJgB` | deep American male, the long-standing narration default |
| Eric | `cjVigY5qzO86Huf0OWal` | smooth, measured American; the less "announcer" option |

Chosen voice: _pending_.
