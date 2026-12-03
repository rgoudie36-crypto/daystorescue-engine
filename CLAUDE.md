# daystorescue-engine — agent conventions

Lane 5 (Day Count Files, @DayCountFiles, a faceless YouTube channel). Business notes live in the
company library under Business Lanes / Day Count Files; this repo is the master copy for the code.

## Rules
1. This repository is PUBLIC. Never commit keys, tokens, account details, or anything about the owner.
   Paid-service keys (voice, images) stay in the session's credential proxy.
2. One language (Python), one process. Pillow draws, ffmpeg encodes. No new paid services without the
   owner's approval; Claude usage is the preferred spend.
3. Real events only, with sourced facts. No zombies or monsters. Sources go in the episode header.
4. The rig's walk rules are tested: arms swing opposite to the same-side leg, elbows bend forward,
   knees bend back. Keep `make test` green.
5. Large files (models, voice cache, videos) never go in git. One exception, approved by the owner on
   3 Dec 2026: the final ElevenLabs narration of a published episode goes in `voice/<episode>/` as
   Opus via `scripts/voice_pack.py pack`, so CI can render it without the API key.

## Packaging
- Titles and thumbnails: run `.claude/skills/yt-package/title.py` on every candidate; keep titles
  inside the mobile cut and never repeat the title on the thumbnail.
- The yt-* skills (see `.claude/skills/README.md`) read the voice profile at `brand/voice.md`, not
  `~/.claude/youtube/voice.md`. The hook scorer is a second opinion: it is tuned for how-to videos.
- Chapters come from `chapter:` on shots; a render writes `out/<episode>.chapters.txt`.

## Working here
- `make test` runs the no-network suite. `make proof` renders the proof episode.
- Commits: imperative subject, body explains why. End with the attribution lines the session gives.
