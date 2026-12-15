# The YouTube publisher

`.github/workflows/publish.yml` runs `scripts/publish.py` once a day (05:37 UTC, and by hand from the
Actions tab). It renders queued videos from this repository on GitHub's free runners and uploads
them to @DayCountFiles with the channel's own OAuth credentials. Nothing is posted until the owner
adds the three repository secrets below; until then each run prints the plan and stops.

## What a run does

1. **Updates** (`kind: update`): changes the title, description, tags or "made for kids" setting of
   a video that is already up. It reads the video first (videos.list) and sends back every field it
   does not change, so nothing is wiped.
2. **Uploads** (`kind: episode` and `kind: short`): takes the pending items due within 21 days whose
   parent episode is already on YouTube, earliest first. It renders **one** episode per run (the
   episode of the first such item, about an hour on a runner) and uploads everything cut from it:
   the episode itself, re-encoded at CRF 20 (`libx264 -preset medium`, AAC 192k), and its Shorts,
   cut by `scripts/shorts.py`. Other episodes wait for the next run. Each upload then gets its
   thumbnail, its English subtitles (episodes, from the render's `.srt`) and its playlist.
3. **Playlists** (`kind: playlist`): creates a missing playlist and adds the listed videos that
   exist, in order.
4. The workflow commits `publish/state.json` back to `main` as `github-actions[bot]`.

Publish times: a time in the future goes up **private with publishAt**, and YouTube makes it public
then. A time that has passed goes public at once for an episode; a Short instead takes the next
day at 17:00 UTC that no other Short holds, and never before its parent episode is public.

Safety:
- `publish/state.json` maps each queue id to its YouTube video id and is saved after every step, so
  the same queue id is never uploaded twice. Before an upload the channel's last 50 uploads are
  also checked for the same title (a crash between upload and save); a match is recorded, not
  re-uploaded. Queue titles must therefore be unique.
- A failed thumbnail, subtitle or playlist step is logged and retried on the next two runs; the
  video stays up.
- Tokens are never printed. `--dry-run` prints the plan and makes no API calls.
- Shorts were timed on local renders. `publish/srt/` keeps those subtitles; when a fresh render's
  timing differs, each cut moves with its sentence, and a Short whose sentences changed is skipped
  with a warning instead of cut wrong.

## Replacing a scheduled Short

To swap a Short that is already uploaded but not yet public for a new cut (new hook, new segments, a
new opening in `scripts/shorts.py`), add `replaces: <its video id>` to its queue item, keeping the
title and `publish_at`. The id must be the one `publish/state.json` holds for the item. The next run
that renders its parent episode then:

1. cuts the new Short first, so a failed cut never leaves the slot empty;
2. reads the old video (videos.list) and deletes it (videos.delete) **only if** it is on this channel
   (`snippet.channelId` equals the token's channel), `privacyStatus` is `private`, and it has a
   `publishAt` more than an hour away. A public or unlisted video, another channel's video, a video
   with no schedule, a missing video or a time within the hour is never touched: the run prints
   `::error::`, records `replace_skipped` (the reason) in state.json and moves on. Delete that key to
   try again;
3. records the old id under `replaced` in state.json before anything else happens, then uploads the
   new cut with the same title, publish time, metadata and playlist. Deleting a video takes it out
   of every playlist; the new one is added at the old one's place in the queue's playlist order.

Idempotent: once state.json holds a new id, `replaces` no longer matches it and nothing happens. If
the delete went through but the upload did not, the item has no video id, so the next run uploads it
(it ignores the deleted id when it checks the channel for an upload with the same title). The plan
never offers a replacement whose publish time is past or within an hour, and the run checks the
clock again after its render; then the old video simply stays. Replacements go in publish-time
order, one parent episode per run like any upload; `--dry-run` marks them `[replaces <id>]`.

By hand afterwards, in YouTube Studio: set each new Short's **Related video** to its full episode
again (the API cannot), and check any comment you pinned on the old one.

## Replacing a scheduled episode

The same `replaces: <its video id>` works on a `kind: episode` item, for a re-rendered episode that
is uploaded but not yet public. The same safety rules apply (this channel, `private`, a `publishAt`
more than an hour away; anything else is refused with `::error::` and `replace_skipped`), but the
order is the other way round, because an episode has no slot to protect and losing it costs a week:

1. renders and encodes the episode, checks the clock again, then reads the old video and checks it;
2. uploads the new episode with the same title, publish time and metadata. If the upload fails, the
   old video is untouched and the next run tries again;
3. records the old id under `replaced` with `delete_pending: true` and the new id as the item's
   video id, saves state.json, then runs the thumbnail, captions and playlist steps for the new
   upload;
4. reads the old video again and deletes it only if it is still private and ours (here any schedule
   or none is fine: the new one already holds the slot). Then `delete_pending` becomes `deleted_at`.

If that read or delete fails, the entry keeps `delete_pending` and every later run retries the delete
alone, without a render or upload (`--dry-run` lists it under "Old videos to delete"). If the old
video went public or unlisted meanwhile, it is never deleted: the run prints `::error::` and records
`delete_skipped`, and the two videos must be sorted out by hand. A run that crashed after the upload
adopts the new upload by title (never the old id) instead of uploading twice.

Shorts already uploaded link to the old episode id in their description; the run warns with their
ids. Replace those Shorts too (`replaces:` on each) or edit their descriptions in YouTube Studio,
and set their **Related video** to the new episode.

## The end note on Shorts (off)

`scripts/shorts.py --end-note` puts a gold "FULL VIDEO" badge with an arrow pointing down over a
Short's last 3 seconds, on the left just above the player's title and channel name, where the
Related video link shows; captions in those seconds move up to clear it. It is off: pointing at a
link that is not there would confuse viewers. Once Related video can be set on new Shorts, turn it on
for every Short cut from then with `shorts_end_note: true` under `settings` in `publish/queue.yaml`,
or for one Short with `end_note: true` on its item (`end_note: false` keeps one off). It changes only
Shorts cut after the switch; a Short already up keeps its cut unless it is replaced.

## Quota

Costs from Google's table (https://developers.google.com/youtube/v3/determine_quota_cost, checked
3 Dec 2026). videos.insert now has its own bucket of 100 calls a day at 1 per call; everything else
draws on the 10,000-unit daily pool, which resets at midnight Pacific time.

| Call | Units |
|---|---|
| videos.insert | 1 (own 100-a-day bucket) |
| videos.update, videos.delete, thumbnails.set, playlistItems.insert, playlists.insert | 50 |
| captions.insert | 400 |
| videos.list, channels.list, playlistItems.list, playlists.list | 1 |

A run stops before any item that would take it past `budget_units` (5,000) or `max_uploads` (12)
in `publish/queue.yaml`; the next run carries on. A `quotaExceeded` reply also ends the run
cleanly. The first run costs about 1,100 units (3 updates, the Thai cave episode with subtitles,
4 Shorts, 2 playlists); later runs a few hundred. If Google changes the table, edit `COSTS` in
`scripts/yt_api.py`.

## Adding to the queue

Add items to `publish/queue.yaml` (its header lists the fields) and push. `python scripts/publish.py
--dry-run` shows what the next run will do; `--now 2026-12-10T06:00:00Z` plans as of another time.
To upload something again, delete its entry from `publish/state.json`.

## One-time setup (owner, about 15 minutes)

1. In Google Cloud, open the business project used for Lane 3 (or make a new free project). APIs &
   Services → Library → **YouTube Data API v3** → Enable.
2. OAuth consent screen: user type **External**, then **Publish app** so it shows **In production**.
   (In Testing, refresh tokens die after 7 days.) Google may warn that the app is unverified; that
   is fine for the owner's own account.
3. Credentials → Create credentials → OAuth client ID → **Web application**. Authorised redirect
   URI: `https://developers.google.com/oauthplayground`. Keep the client ID and secret.
4. Open https://developers.google.com/oauthplayground. Gear icon → tick **Use your own OAuth
   credentials** → paste the client ID and secret.
5. In "Input your own scopes" paste, space-separated:
   `https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.force-ssl https://www.googleapis.com/auth/yt-analytics.readonly`
   (`youtube.force-ssl` is what subtitle uploads need.) Authorise APIs, signed in as the Google
   account that owns @DayCountFiles; when asked to choose an account or channel, pick **Day Count
   Files**. Then **Exchange authorization code for tokens** and copy the **refresh token**.
6. GitHub → this repository → Settings → Secrets and variables → Actions → New repository secret:
   `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.
7. Actions → publish → Run workflow, first with "Only print the plan" ticked, then without.

## Limits and what stays manual

- **Unaudited API projects upload private.** Google keeps every video uploaded from an API project
  that has not passed the YouTube API Services audit private, whatever the request says, and a
  scheduled publishAt then never fires. The publisher records this as `"warning": "locked_private"`
  in `state.json` and prints a warning. Until the audit passes (apply on the "YouTube API Services
  - Audit and Quota Extension" form in Google Cloud), make each locked video public or scheduled in
  YouTube Studio by hand. Updates to existing videos are not affected.
- Not in the API, so done in YouTube Studio: a Short's **Related video** (set it to the full
  episode), **end screens**, **pinning a comment** (the sources comment for each episode), and
  checking that HD processing has finished.
- Thumbnails need a verified channel (phone verification); without it that step fails and is
  retried twice, the video stays up.
- A run renders one episode; a runner has about 14 GB of free disk and 6 hours, so an episode of
  more than about 40 minutes may not fit.
