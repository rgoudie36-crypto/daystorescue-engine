# Third-party skills

`yt-package`, `yt-seo`, `yt-retention`, `yt-viral` and `yt-script` come from
[youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill) by Jake Schincariol,
MIT licence (see `LICENSE-youtube-agent-skill`). Copied unmodified on 2026-11-28 after a review:
standard-library Python only, no network calls, nothing that publishes.

- `yt-script` is here for its hook scorer, used as a second opinion only. Its own author notes it
  was calibrated on 74 Shorts hooks and barely separates a creator's hits from their misses.
- `yt-edit/deadair.py` is only a support file: `yt-retention` uses its transcript parser. The
  dead-air editor skill itself is not adopted (our narration is generated, not recorded).
- Not adopted: yt-edit, yt-comment, yt-plan, yt-shorts, yt-audit, yt-chapters (chapters come from
  the episode scene file instead; see `chapter:` in episodes/*.yaml).

**Voice profile:** these skills look for `~/.claude/youtube/voice.md`, which does not persist in
cloud sessions. Use `brand/voice.md` in this repo instead.
