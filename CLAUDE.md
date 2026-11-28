# daystorescue-engine — agent conventions

Lane 5 (Days To Rescue, a faceless YouTube channel). Business notes live in the
company library under Business Lanes / Days To Rescue; this repo is the master copy for the code.

## Rules
1. This repository is PUBLIC. Never commit keys, tokens, account details, or anything about the owner.
   Paid-service keys (voice, images) stay in the session's credential proxy.
2. One language (Python), one process. Pillow draws, ffmpeg encodes. No new paid services without the
   owner's approval; Claude usage is the preferred spend.
3. Real events only, with sourced facts. No zombies or monsters. Sources go in the episode header.
4. The rig's walk rules are tested: arms swing opposite to the same-side leg, elbows bend forward,
   knees bend back. Keep `make test` green.
5. Large files (models, voice cache, videos) never go in git.

## Working here
- `make test` runs the no-network suite. `make proof` renders the proof episode.
- Commits: imperative subject, body explains why. End with the attribution lines the session gives.
