# daystorescue-engine

The video engine behind **Days To Rescue**: stick-figure survival countdowns based on real events.
You write an episode file (one shot per line of narration); the engine voices it, times every shot
to the voice, draws the characters and scenes, adds the day counter and captions, and encodes an mp4.

## Quick start

```bash
make setup     # Python deps + the free Kokoro voice model (~350 MB, not in git)
make test      # no-network tests
make proof     # renders episodes/chile-mine-proof.yaml to out/
```

Layout check without a voice: `python -m daystorescue render episodes/chile-mine-proof.yaml --silent`.

## Episode files

See `episodes/chile-mine-proof.yaml`. Each shot has a `line` of narration and says what is on
screen: a `location`, `actors`, a `crowd`, `props`, the `day`, and `camera` moves. Any value can
change over the shot as `[[seconds, value], ...]`:

```yaml
expr: [[0, neutral], [1.0, shock], [3.5, scared]]
x: [[0, 200], [8, 560]]
```

| Piece | Options today |
|---|---|
| locations | `tunnel`, `shelter`, `surface_split`, `dark`, `desert` (`night`), `shaft`, `cross_section` |
| poses | `stand`, `walk`, `sit`, `cheer` (drawn) |
| motion clips | `walk`, `sit_down`, `sit_chair`, `crouch`, `jump` (`clip:` on an actor or crowd) |
| expressions | `neutral`, `shock`, `scared`, `worried`, `tired`, `happy` |
| props | `rockfall`, `dust`, `crate`, `tuna`, `drill`, `note_paper`, `label`, `title`, `borehole`, `rig`, `paloma`, `capsule`, `tents`, `heat`, `envelopes`, `monitor` |
| sound effects | `rumble` |

## Background plates

Illustrated backgrounds in `plates/` were generated with Google Gemini (gemini-2.5-flash-image) from
prompts kept in the episode notes, cropped to 1280x720. A shot names one with `plate:`; the engine draws
characters, props, the day counter and captions on top, and cross-fades when a shot's plate changes.

## Motion capture

Movement clips in `daystorescue/clips/` come from the CMU Graphics Lab Motion Capture Database
(mocap.cs.cmu.edu), which may be copied, modified or redistributed without permission. Thanks to
CMU and the NSF (EIA-0196217) for making it public. `daystorescue/mocap.py` converts a CMU `.asf`
skeleton and `.amc` motion into a clip; the rig re-applies the bone angles to its cartoon proportions.

## Rules

- No keys, tokens or secrets in this repository, ever. It is public.
- Every fact in an episode is sourced; sources go in the episode file's header comment.
- The voice model, voice cache and rendered videos stay out of git (`models/`, `cache/`, `out/`).

All rights reserved. The code is public to read; it is not licensed for reuse.
