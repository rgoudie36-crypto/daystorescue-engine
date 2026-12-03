# Narrator voice (ElevenLabs)

**Chosen: Steven - Deep Documentary Narrator, `VMCgCMbBs53ElBxVD4VB`** (ElevenLabs voice library).
**Runner-up and fallback: Bill - Wise, Mature, Balanced, `pqHfZKP75CvOlQylNhV4`** (premade).
Chosen 2026-12-03 from numbers and a two-agent council; nobody had listened yet, so the owner's ear
overrides this. Library voices can be withdrawn by their publisher (Steven: 365-day notice); premade
voices cannot, which is why the fallback is a premade voice.

```yaml
voice: {engine: elevenlabs, voice_id: VMCgCMbBs53ElBxVD4VB, model: eleven_multilingual_v2,
        stability: 0.5, similarity: 0.75, style: 0.0, speed: 1.0}
```

## How an episode uses it

```yaml
voice: {engine: elevenlabs, voice_id: <id>, model: eleven_multilingual_v2,
        stability: 0.5, similarity: 0.75, style: 0.0, speed: 1.0}
```

Leave `voice:` out (or `engine: kokoro`) for the free local voice; that is still the default.
Clips cache in `cache/voice-el/` keyed by text + voice + model + settings, so re-renders cost nothing;
changing any setting re-bills every line. Each render prints characters billed vs. served from cache.

## Settings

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

## Audition, 2026-12-03

Text: episode 5 cold open, the start of DAY 1, and lines with Canessa, Zerbino, Turcatti and Parrado
(1,268 characters, `scripts/voice_audition.py`). Same settings for all four. 5,084 characters spent in total.

| voice | id | s | wpm | mean pause | LRA LU | f0 Hz* | beat after "This is how." | Parrado / Zerbino s |
|---|---|---|---|---|---|---|---|---|
| **Steven** (library) | `VMCgCMbBs53ElBxVD4VB` | 91.8 | 143 | 0.82 | 4.6 | 85 | **1.3 s** | .57 / .59 |
| Bill (premade) | `pqHfZKP75CvOlQylNhV4` | 95.7 | 137 | 0.71 | 2.4 | 137 | 0.6 s | .55 / .59 |
| David - Documentary (library) | `ppLqTilh7rH7fbUVlXsf` | 96.4 | 136 | 0.65 | 4.7 | 142 | 0.6 s | .55 / .69 |
| Brian (premade) | `nPczCjzI2devNBz1zQrb` | 77.2 | 170 | 0.54 | 1.5 | 92 | 0.38 s | .38 / .44 |

*crude autocorrelation tracker; the ~140 Hz readings may be octave errors. No clipping in any clip,
and every alignment matched the input text word for word (no skipped or invented words).

Why Steven: the deepest voice, inside the 130-150 wpm documentary band, real dynamics (LRA 4.6),
and the only one that lets the cold open land. Viewer ranked it 1st, Producer 2nd. Bill: steady,
unhurried and premade (no withdrawal risk), but flatter (LRA 2.4); Producer's 1st, Viewer's 3rd.
David: good pace but by far the most-used narrator on the platform (~324M characters a year), so it is
the voice viewers have most likely heard on other channels. Brian: explainer speed and clipped names. Both
council members ranked it last.

Open risks, to check by ear before episode 6 is final: monotony over 15 minutes (Steven's pitch
spread is the narrowest); stability across ~200 one-line requests (the audition was one long request
per voice; raise stability to 0.6 if lines drift); Spanish stress on CaNEssa / TurCAtti / ZerBIno.
