# Subscribers: what acquires and keeps them (15 Dec 2026, updated 28 Dec 2026)

Question: what actually wins and keeps subscribers for a small faceless documentary channel in late 2026, and which
of those methods can Day Count Files use inside its rules?

Tags: **[Certain]** = YouTube official, or hard data I saw (source given). **[Likely]** = several consistent reports
with numbers. **[Guessing]** = one anecdote, folklore, or my judgement. Every method ends **ADOPT**, **TEST** or
**IGNORE**. Hard limits apply throughout: no bought subscribers, views or engagement, no sub-for-sub, no link spam, no
paid ads, no fake urgency or misleading CTAs.

## Summary

- **Where we stand** [Certain]: on 15 Dec at 12:00 UTC the public channel page shows **4 subscribers, 16 public
  videos and 2,862 views** (GetAnyAPI channel lookup). That is lower than the "under about 50" estimate. It works out
  to **1.4 subscribers per 1,000 views**.
- **The rate is normal. The view count is the problem.** A Sept 2026 study of 76 channels found a median of **1.91 net
  subscribers per 1,000 new views**, with the middle half between 0.50 and 4.57 and the 90th percentile at 7.66
  [Certain for that sample; Likely as a general range]. At 1.9 per 1,000, reaching 1,000 subscribers takes about
  **520k views**. Even a top-decile rate (7.7) still needs about 130k. Conversion work can move us 2-4x at best. Reach
  (long-form views from browse and suggested) remains the main lever, as the 3 Dec decision log already says.
- **Long-form converts better than Shorts** [Likely]. YouTube itself says some Shorts-only viewers "may never
  naturally click a long video". One creator measured long-form at 4.7x the Shorts subscribe rate. Our own data agree:
  Saved by Birds got 850 views, 39% stayed, and **0** subscribers.
- **Spoken subscribe asks: the evidence conflicts, so we test.** A 2025 peer-reviewed study of 8,500 videos found
  that spoken "subscribe" CTAs had **no significant effect** on subscribers [Certain that the study says so; it is
  observational]. An old blog test reported about 1 in 1,500 viewers subscribing with no ask, 1 in 950 with on-screen
  text, and 1 in 115 with a spoken ask [Guessing; 2015, no method given]. Among the outliers whose transcripts I read,
  the asks that worked give a **reason tied to the channel's promise**, never a generic "smash subscribe".
- **On-screen arrows that point at the YouTube Subscribe button only work where that button has a fixed place**
  [Likely]. Its position differs by device. The two targets that stay put are the **end-screen Subscribe element**
  (we choose where it sits) and the Shorts player's bottom-left channel row. The design below (section 4) is built
  around that.

## 1. What moves subscribers, ranked by strength of evidence

| # | Method | Evidence | Tag |
|---|---|---|---|
| 1 | **Long-form reach.** Subscribers arrive as a roughly steady fraction of views. | 76-channel study: median 1.91 / 1,000 views, IQR 0.50-4.57, P90 7.66 ([OverseerOS, Sept 2026](https://www.overseeros.com/blog/youtube-subscriber-conversion-rate)). YouTube's recommendation lead: most views of most videos come from non-subscribers, and each video is judged on its own ([SEJ on Todd Beaupré](https://www.searchenginejournal.com/youtube-algorithm-myths-debunked-insights-from-the-growth-team/510091/)). | Certain (sample) / Likely (general) |
| 2 | **Long-form converts better than Shorts.** | YouTube: Shorts-only viewers "may never naturally click a long video" ([YouTube blog, 14 Jul 2026](https://blog.youtube/creator-and-artist-stories/youtube-related-videos-traffic-guide/)). vidIQ's own channel: long-form 4.7x more subscribers per view ([summary](https://air.io/en/audience-growth/do-youtube-shorts-help-your-long-form-videos-grow-data-from-18000-channels)). Ours: Shorts with 850 and 1,217 views gave 0 and +3. | Likely |
| 3 | **A bridge from Shorts to the episode**: Related video, plus a spoken and visual cue in the Short's last 5 s. | YouTube's own guidance: link the Short to a long video that pays off its promise, and "pair a verbal prompt with a visual cue in the final seconds" ([YouTube blog, 14 Jul 2026](https://blog.youtube/creator-and-artist-stories/youtube-related-videos-traffic-guide/)). The post gives no numbers. Channels that post Shorts alongside long-form have more subscribers, but that is correlation ([AIR, 18k channels](https://air.io/en/audience-growth/do-youtube-shorts-help-your-long-form-videos-grow-data-from-18000-channels)). | Certain (guidance) / Guessing (size of effect) |
| 4 | **A spoken ask that gives a reason**, placed after a payoff. | No effect from verbal subscribe CTAs in 8,500 videos; "like" CTAs worked best mid-video ([Anderson et al., JRIM 2025](https://www.emerald.com/jrim/article-abstract/20/1/49/1256035/Like-comment-and-subscribe-investigating-the)). Old blog: none <1/1,500, text 1/950, spoken 1/115 ([Cast from Clay, 2015](https://castfromclay.co.uk/how-to/increase-youtube-subscription-rates-by-200x/)). Outlier transcripts: see the table below. | Conflicting, so TEST |
| 5 | **Subscribe-button glow** when the narration says "subscribe". | YouTube tested an automatic glow around the Subscribe button, triggered by the spoken word ([9to5Google, Sept 2023](https://9to5google.com/2023/09/08/youtube-subscribe-button-glow/); [Tubefilter](https://www.tubefilter.com/2023/09/11/youtube-subscribe-button-glow/)). How widely it rolled out is not confirmed. It costs nothing if the word is actually spoken (and in our captions). | Likely |
| 6 | **End-screen Subscribe element and branding watermark.** | Both are official. Subscriptions from them are counted together under "Interactive features" in Studio's subscription-source report ([Help: where viewers subscribed](https://support.google.com/youtube/answer/9717879)). End screens run 5-20 s, need a video of at least 25 s, take up to 4 elements, and do not show on mobile web or videos made for kids ([Help: end screens](https://support.google.com/youtube/answer/6388789)). The watermark shows in landscape on computers and phones and is "not clickable on mobile" ([Help: branding](https://support.google.com/youtube/answer/10456525)). Effect: one creator reported nearly 70% more watermark subscriptions after switching to a subscribe-style image ([Backlinko](https://backlinko.com/hub/youtube/watermark)). YouTube's Rene Ritchie: use the end screen for "a big honking avatar-as-subscribe button, if you must", and point to a next video, which raises the odds of more of your videos being recommended ([YouTube blog](https://blog.youtube/creator-and-artist-stories/renes-top-five-february-1-2024/)). | Certain (mechanics) / Guessing (size) |
| 7 | **Channel trailer** for visitors who haven't subscribed; a featured video for returning subscribers. | Official slots in the channel layout ([Help](https://support.google.com/youtube/answer/3219384)). YouTube's own advice: treat it as an advert for the channel, show the content, state what you post and how often, keep it short, and ask clearly ([YouTube blog, 2013](https://blog.youtube/news-and-events/convert-viewers-into-subscribers-with/)). No numbers. Subscriptions are counted under "Your YouTube channel". | Certain (mechanics) / Guessing (size) |
| 8 | **Upload consistency.** | vidIQ, 448k new channels: long-form median views rose 51% from the 1st to the 10th upload, and more uploads meant more chances of a hit. The study does not measure subscribers and says it cannot show cause ([vidIQ, Jul 2026](https://vidiq.com/research/youtube-first-10-videos-study/)). Our cluster: Atlas One (30 videos in about 2 months) grew; Survival Diary went dormant and stalled (2026-12-15.md). | Likely |
| 9 | **Series and playlists** (binge sessions). | Official and free. I found no numbers linking them to subscribers. | Guessing |
| 10 | **Community posts ("Posts").** | No subscriber minimum since 2023; advanced features must be enabled ([Social Media Today](https://www.socialmediatoday.com/news/youtube-makes-community-posts-available-to-all-channels/651083/)). "Posts" is its own subscription source. Reach goes mostly to existing subscribers, and we have 4. There is no API, so the owner would have to post them. | Certain (access) / Guessing (effect) |
| 11 | **Collaborations** (co-authored videos). | Up to 10 collaborators, each with a Subscribe button on the video. YouTube "aims to recommend the video to the audiences of" every collaborator ([Help](https://support.google.com/youtube/answer/16554898)). It needs a partner channel to agree. No numbers found. | Certain (mechanics) / Guessing (effect) |
| 12 | **Off-platform: Reddit and forums.** | Reddit judges spam by posting behaviour. The "90/10" ratio is a community norm, not an official rule, and subreddits set their own rules ([summary of Reddit guidance](https://dev.to/sh20raj/reddit-self-promotion-framework-how-to-post-smart-and-stay-unbanned-1kfg)). Creators report site-wide suppression of a YouTube channel's links after promotion ([YTtalk thread](https://yttalk.com/threads/anyone-else-frustrated-with-reddit-its-like-content-creators-arent-welcome.131566/post-1251082)). No subscriber numbers found. | Guessing, with high downside |
| 13 | **Incentives (giveaways for subscribing).** | 1 in 7 in the 2015 blog test. It buys subscribers who don't watch. | Excluded by the hard limits |

### How comparable channels ask (transcripts pulled 15 Dec 2026 via GetAnyAPI)

| Channel (video, views, length) | Ask | When | Wording (verbatim from auto-captions) |
|---|---|---|---|
| Hadalogy, faceless disasters ([Challenger crew cabin](https://www.youtube.com/watch?v=kIFbYPYo4kY), 2.2M, about 2,700x its median) | Two spoken asks, each with a reason | 2:24, straight after the cold-open payoff ("Uh-oh, the tape ends there"); 13:23 of 14:21, before the final reveal | "If you like stories told from the actual evidence and not the headline, subscribe now. This one goes somewhere most people have never heard, and the channel lives on people who stay for that." / "if this changed how you see that famous cloud of smoke, subscribe and turn on notifications. The next story is built the same way from what was found, not what was assumed." |
| Rocketyard, space history ([Challenger cabin](https://www.youtube.com/watch?v=BDfZGNvi-WU), 1.7M) | Promise, then ask | Last line | "Rocket Yard rebuilds what the cameras missed from the record and the wreckage. Subscribe if you want to see the next one." |
| Immersive Past, WWII ([U-869](https://www.youtube.com/watch?v=EdKJmd_SoRs), 1.9M) | Soft ask plus a comment question | Last 15 s | "If this video was worth your time, a like helps it reach other people, and subscribing means you will see the next one. And tell us in the comments, what do you think sank U 869?" |
| True Survival Stories, competitor ([18 years](https://www.youtube.com/watch?v=TM4LteCLS_I), 2.2M) | Spoken ask with a reason, mid-video; a comment prompt later | 3:28 and 7:10 of 20:51 | "If you want the whole story, the parts that never make it into the movie or the school book, subscribe to True Survival Stories. Every story here is real, and the next ones go to places just as lonely as this beach." |
| Extreme Survival Stories ([40 years](https://www.youtube.com/watch?v=Y6qNUBJS_x4), 325k) | Generic like-and-subscribe | Last line | Only the Arabic dub was returned: "if this story gripped you, like and subscribe ... for more true accounts". |
| Outlived ([Poon Lim](https://www.youtube.com/watch?v=TViIYL7lwF0), 820k) | No subscribe ask; points at the end screen | Last line | "If you want to see another impossible survival story ... watch the video on screen now." |
| The Long Wait ([Poon Lim](https://www.youtube.com/watch?v=vz0dSvgCszk), 120k, 107x its subscribers), Atlas One ([Selkirk](https://www.youtube.com/watch?v=7fITksqadlA), 887k), Be The Captain ([Rose-Noëlle](https://www.youtube.com/watch?v=4HL28zAK0Xc), 1.6M) | None (Be The Captain ends with a host sign-off) | — | — |
| Shorts: The Clunkworks ([668k](https://www.youtube.com/shorts/nTjq7iaojY0)) | None; ends on the story's last line | — | — |

Reading [Likely]: outliers happen with and without asks, so an ask is not what makes a video take off. Where there
is an ask, the big documentary outliers (a) place it **after a payoff**, never in the hook; (b) give a **reason**
that is the channel's promise ("from the actual evidence", "from the record and the wreckage"); and (c) promise a
**next story**, never a deadline. That matches our voice rule ("no subscribe pitch before the payoff").

### Where the Subscribe button is, by surface

This decides whether an on-screen pointer can work. [Likely: from current app layouts; YouTube changes these often.
The watermark and end-screen facts are Certain, from the Help pages above.]

| Surface | Subscribe button during playback | Watermark | End screen | Can a drawn arrow point at it? |
|---|---|---|---|---|
| Phone, portrait (most views) | Below the player, beside the channel name under the title | Not shown | Shown (app) | No. It sits outside the frame, and the frame size varies |
| Phone, landscape or fullscreen | Hidden | Shown, not clickable | Shown | No |
| Desktop | Below the player, left, beside the channel name; glows when "subscribe" is said (tested) | Bottom-right, clickable | Shown | No. It is outside the video and moves with window size |
| TV | Not on the player; in the details panel | Not documented | Partly | No |
| Mobile web | Below the player | — | **Not shown** | No |
| Shorts player (phone) | Bottom-left: avatar, @handle, Subscribe pill. The Related-video link sits in the same corner, just above | — | None (Shorts have no end screens) | **Yes**, roughly. It's a fixed corner, under the bottom ~420 px band our Shorts already keep clear |
| **Inside our own end screen** | The end-screen Subscribe element, placed by us | — | — | **Yes**, exactly where we put it, on every surface that shows end screens |

## 2. What we already do, and the gaps

| Area | Now | Gap |
|---|---|---|
| Spoken ask | None. Episodes end "Next time, a different clock." (ep09). voice.md bans a pitch *before* the payoff. | No ask anywhere, and no reason given. "Next time, a different clock" teases without naming the next story. |
| End screens | Planned per long video, pointing at one specific next episode (shorts-plan.md). The owner sets them by hand in Studio (no API). | No Subscribe element in the plan. The render has no designed end plate, so the elements sit over story frames. Not confirmed as done on every episode. |
| Watermark | Not set (not in the owner checklist). | Missing. A 2-minute Studio setting that covers every video. |
| Shorts → episodes | Related video set on the first 20 Shorts (15 Dec, experiment 6). The "FULL VIDEO" end note is built but switched off. | No spoken or visual cue in the last seconds, which YouTube's own guidance recommends. No subscribe cue. |
| Pinned comment | Planned: the sources comment plus a question (owner, by hand). | 0 comments on any Short so far. Covered by experiment 10. |
| Channel home | Banner, logo and description are live. The public description already says "painted illustrations"; `brand/about.md` in the repo still says "stick figures" (stale copy). | Trailer and featured sections unknown (the owner can check). No trailer video exists. |
| Playlists | "Survival, Day by Day" (eps 1-8) and "Survival Shorts". | No themed series (At sea / Trapped underground / Cold). Ep09 needs adding when it goes public. |
| Consistency | Episode every 3 days plus a Short a day. | None. Keep it. |
| Subscription-source tracking | Not read yet. | The Analytics API gives `subscribersGained` per video, so we can compute subscribers per 1,000 views per video. Studio's "Subscription source" report shows watch page vs interactive features vs channel page. |
| Posts, collaborations, Reddit | None. | See verdicts. |

## 3. Verdicts

### ADOPT (free, inside the rules)

1. **End-screen Subscribe element on every long episode** (with the next-episode video element). Design: section 4,
   part A. Built once as a template; the owner applies it in Studio with "Import from video". *Official element, the
   only fixed spot a pointer can aim at, counted under "Interactive features". Owner: Studio.*
2. **Branding watermark**, display "Entire video". Image: 150x150 PNG, transparent, under 1 MB. Use the gold day
   badge from `scripts/brand.py`, not the round logo, so it reads as a button [Guessing; Backlinko's +70% is one
   creator]. Check that it doesn't collide with the bottom-right of our frames. *Free, one setting, works on desktop
   and landscape for every past and future video. Owner: Studio → Customization → Profile → Video watermark. The Data
   API also has `watermarks.set`, so the publisher could do it [Likely].*
3. **Turn the Shorts "FULL VIDEO" end note back on**, now that Related video links work, and add one spoken bridge
   line when a Short is next re-voiced ("The full sixty-three days are linked below."). *YouTube's own Shorts→long
   guidance; long-form is where subscribers come from. Agent: render and queue. The note's wording must stay true:
   only on Shorts whose Related video is set.*
4. **Channel trailer for non-subscribers**, 45-60 s, cut from existing painted episodes plus 2-3 new narrated lines:
   what the channel is (real survival stories, day by day, every fact sourced), how often (an episode every 3 days),
   and one honest ask. Featured sections: the "Survival, Day by Day" playlist first, then Popular. *Official slot; the
   channel page is a subscription source of its own. Agent: render. Owner: set in Studio (or the publisher via
   `channels.update` `unsubscribedTrailer` and `channelSections` [Likely]).*
5. **Themed series playlists** ("Lost at Sea", "Trapped", "Cold and Ice") alongside the main playlist, with the
   episode end screen pointing to the next episode in the *same* series. *Free through the publisher's playlist kind;
   binge sessions are where a second and third video tip a viewer into subscribing [Guessing].*
6. **Measure subscribers per 1,000 views per video** from the Analytics API in each check-in, plus the Studio
   subscription-source split (owner screenshot, monthly). *Every subscriber test needs it. Agent, plus 1 minute of
   owner time a month.*
7. **Keep the cadence** (an episode every 3 days, a Short a day). *Evidence says more uploads mean more chances at a
   hit; already in place.*

Top 5 ADOPTs by expected effect: 1 (end-screen Subscribe), 3 (Shorts bridge), 2 (watermark), 4 (trailer),
5 (series playlists).

### TEST (at most 5; two proposed)

**S1. The earned ask: "NEXT CLOCK" end plate plus one reason-based spoken ask, on alternating episodes.**
- Change (episodes 10 and 12 get it; 11 and 13 don't; every episode keeps the end-screen Subscribe element from
  ADOPT 1):
  - (a) One mid-episode line at the first chapter break after the cold open's payoff (3-5 min in, never in the first
    60 s): *"Everything in this story comes from the record: the diaries, the reports, the people who were there.
    That's how every story here is built. If that's what you came for, subscribe."*
  - (b) The NEXT CLOCK end plate (section 4, part A), with one narrated line naming the next story.
  - The word "subscribe" is spoken and present in our uploaded captions, for the glow.
- Metric: subscribers gained per 1,000 views at 28 days (Analytics API, per video), ask episodes vs non-ask episodes,
  with eps 6-9 as a second baseline. Guardrails: the retention drop across the 10 s of the mid-episode ask is no more
  than 2 points steeper than the 30 s around it, and average view % does not fall.
- Pass line: ADOPT the ask on every episode if ask episodes reach **≥ 2x the subscribers per 1,000 views** of non-ask
  episodes (and of eps 6-9) **with at least 3,000 views pooled per arm**. Fewer views than that: extend to eps 14-17
  before deciding. Drop part (a) if it fails the retention guardrail, even if (b) passes.
- Decide by: **2027-02-07** (28 days after ep13, expected about 3 Jan; slide with the schedule).
- Why test rather than adopt: the 8,500-video study found no effect from spoken asks; the outliers that use them all
  give a reason. Our sample will be small, so the 2x bar is deliberately coarse.

**S2. A subscribe pointer at the end of Shorts vs the "FULL VIDEO" note.**
- Change: on alternate Shorts from 30 Dec (after experiment 6 decides on 29 Dec), the last 2.0 s show the pointer
  from section 4, part B, *instead of* the FULL VIDEO note; the other Shorts keep the note. 16 Shorts in total.
- Metric: subscribers per 1,000 views per Short (Analytics API), plus related-video clicks per view (Studio).
- Pass line: the pointer Shorts reach **≥ 1.0 subscriber per 1,000 views and ≥ 2x the note Shorts**, with
  related-video clicks per view **no more than 25% lower** and stayed-to-watch no more than 3 points lower. At least
  5,000 views per arm; otherwise extend by 8 Shorts. If the pointer costs more than 25% of related-video clicks, keep
  the note: an episode viewer is worth more than a Shorts subscriber.
- Decide by: **2027-01-31**.

### IGNORE

- **Arrows that point at YouTube's own Subscribe button in long-form.** It sits outside the frame and moves between
  phone, desktop, fullscreen and TV, so an arrow would point at nothing on most screens. Point at our own end-screen
  element instead (ADOPT 1).
- **Generic "like, comment and subscribe" or channel intros.** Banned by voice.md, and the 8,500-video study found no
  effect.
- **Community posts, for now.** Reach goes to existing subscribers (4) and they need owner time on the phone.
  Revisit at 200 subscribers with one story-choice poll a week.
- **Collaborations, for now.** They need a partner and owner outreach, and at 4 subscribers we bring no audience.
  Revisit at about 1,000 subscribers with a sourced joint episode (for example with a small survival channel), never
  a shout-out swap.
- **Reddit and forum self-promotion.** It would need an owner-identified account. Subreddit rules vary and are
  enforced on posting history, and a site-wide block of our channel's links would cost more than a few views gain.
  If anything, only answer questions with sources and no link, and only if the owner chooses to.
- **Giveaways, sub-for-sub, paid promotion, bought engagement.** Hard limits.
- **"Subscribe before it's gone" or other urgency.** Misleading, and against the hard limits.

## 4. Design: the earned ask in our own style (for ADOPT 1 and TESTs S1 and S2)

### A. Long-form: the NEXT CLOCK end plate (last 20 s of every episode)

1. **The clock stops.** On the last story line ("That was day sixty-three."), the survival dashboard's DAY counter
   stops ticking. It turns from white to gold, the gauges fade out, and a small "CLOCK STOPPED" label appears under it.
   The painted frame dims to about 40% and keeps its slow push-in. The music resolves.
2. **NEXT CLOCK card** (right half of the frame, same type and panel as our source cards):
   `NEXT CLOCK` / `DAY 1 · <date>` / `<place>` / one-line teaser. Example for ep09 → ep10
   (the final date and place come from the ep10 script's DAY 1): `DAY 1 · 17 JAN 1960 · KURIL ISLANDS`, "Four soldiers on a barge, torn loose into the Pacific." (Barge T-36)
   Only a story that is **already scheduled** may be named. If none is, the card names an existing episode and the
   line says "Watch next", not "next time". Nothing on the card is invented: the date and place come from that
   episode's script sources.
3. **One narrated line**, under 8 s, after the story ends (never over it). Episodes in S1's ask arm: *"The next clock
   starts in the Kuril Islands, in January nineteen-sixty. If you want to be there for day one, subscribe."* Every other
   episode: *"The next clock starts in the Kuril Islands, in January nineteen-sixty."*
4. **End-screen layout, fixed for all episodes** (the owner sets it once, then uses "Import from video"):
   - Video element over the NEXT CLOCK card: that specific episode, or "Best for viewer" if it isn't public yet.
   - Subscribe element (channel avatar) directly under the stopped counter on the left.
   - A thin gold leader line drawn from the counter to the Subscribe element's circle. This is the "arrow", and it is
     reliable because we place both ends ourselves.
   - Nothing else in the frame; no burned-in text under element positions; the bottom 10% kept clear of player
     controls.
5. **Render work** (agent): an `endplate:` block in the episode YAML (next_title, day_label, place, teaser,
   narrated_line, ask: true|false). The renderer adds 20 s at the end, freezes the dashboard and draws the card and
   leader line at the template coordinates. A test checks the card never overlaps the two element boxes. The
   description adds "Next: <title>" and the playlist link.
   *Built 15 Dec 2026 for episode 10:* `daystorescue/endplate.py`, `tests/test_endplate.py`; fields and the element
   coordinates in docs/style-painted.md, "End plate". The block's fields are `title`, `when` (date and place),
   `teaser`, `line`, `ask`, plus `header` and `plate`.

### B. Shorts: the pointer for the Shorts player (S2 arm only)

- The last 2.0 s of the Short. A gold chevron arrow in the dashboard's style (heavy black outline like the hook text)
  sits at the left edge, just **above the bottom ~420 px player band**, pointing down-left at the avatar, @handle and
  Subscribe row. Label beside it: `MORE TRUE STORIES · SUBSCRIBE`. The arrow appears with a 100->108% push and fades
  at the loop.
- It takes the end-note slot the "FULL VIDEO" note would use. It never covers the source line, which keeps its
  last-4-s slot; captions move up in those seconds as they already do for the source line.
- No spoken ask in Shorts for S2, so only the visual cue changes. On desktop the Shorts channel row is also
  bottom-left of the video, so the arrow still points the right way [Likely].
- Render work: `end_pointer: true` on a queue item, which is exclusive with `end_note`.

## 5. Needs the owner

| What | Where | Why it can't be the agent |
|---|---|---|
| End screens with the Subscribe element on eps 1-9, then "Import from video" on each new episode | YouTube Studio (desktop), about 1 min per video | No API for end screens |
| Video watermark (day badge, "Entire video") | Studio → Customization → Profile | One-time; the publisher's `watermarks.set` could do it if the owner prefers |
| Channel trailer and Home-tab sections once rendered | Studio → Customization → Home tab | Or the publisher via the API, if the owner approves the extra quota |
| Monthly screenshot of Analytics → Subscription source | Studio | Not in the API |
| Pinned comments, Posts (if ever) | Studio or phone app | No API |
| Nothing needs the owner's face or voice | — | Narration uses the channel's existing voice |

Every proposal here is free in outside spend. Narration adds about 300 characters per episode on the existing
ElevenLabs plan.

## Update, 17 Dec 2026

New evidence since 15 Dec (details in 2026-12-17.md). Nothing here changes experiments 16 or 17.

| # | Evidence | Tag | Verdict |
|---|---|---|---|
| U1 | **Shorts cadence.** Metricool's 2026 study (published 14 Dec 2026): channels posting about 5 Shorts a month get about 2x the views per long video of channels posting none; at **35+ Shorts a month the lift disappears** and long videos fall back to the no-Shorts level. The study notes that Shorts-posting channels are also more consistent, so this is not causal, and the methodology is not described ([Metricool](https://metricool.com/youtube-trends/)). We post about 30 a month. | Likely (correlational, vendor) | **TEST (T1 in 2026-12-17.md)**: every other day vs daily, after exp 17 closes on 31 Jan, so the two don't confound. |
| U2 | **Returning viewers matter early.** In the same study, subscribers drove 11% of organic views (Feb 2026), more than YouTube search. | Likely | **ADOPT (already running)**: supports exp 16's NEXT CLOCK end plate, which names the next story. |
| U3 | **Size-group odds.** About 1 in 8 channels with 2k-10k subscribers moved up a size group in 2026; under 2k, about 6%. | Likely | **IGNORE**: a benchmark, not a lever. |
| U4 | **A faceless channel's first 1,000 subscribers** took about 60 videos and about 6 months ([Kapwing](https://kapwing.com/resources/we-grew-a-faceless-youtube-channel-to-1000-subscribers)). | Guessing (one channel) | **IGNORE**: in line with the owner's 12-18 month horizon. |
| U5 | **Cadence of the December survival outliers**: Gaspyre Stories posts about daily (median 2.3k, hits at 156k and 51k); Atlas One every 2-3 days (median 54k). Both keep long-form cadence steady. | Certain (counts) / Guessing (cause) | **IGNORE**: our cadence decision is paused until about 5 Jan; resume at the planned rate. |

No new subscriber-specific evidence from r/NewTubers or r/PartneredYoutube turned up this run. Hard limits unchanged:
no bought engagement, sub4sub, link spam or paid ads.

## Update, 21 Dec 2026

New since 17 Dec (details in 2026-12-21.md). Nothing here changes experiments 6, 16 or 17 before they close.

| # | Evidence | Tag | Verdict |
|---|---|---|---|
| U6 | **Reusing our own episodes in Shorts is not penalised.** YouTube's "Video clips and Shorts in YouTube Studio" page: "You won't be penalized for using your content in a video clip or Short." Shorts made with Studio's own clip tool get the source episode added as the related video automatically (not for private, unlisted or Made for Kids Shorts) ([YouTube Help](https://support.google.com/youtube/answer/15824265?hl=en)). | Certain (YouTube's own page) | **ADOPT (no change)**: our Shorts already carry a manually set related video (exp 6). The Studio tool reframes 16:9 automatically and would lose our hand-made 9:16 crops, so we keep our own render. |
| U7 | **Shorts series** (rolling out since 23 Sep 2026) and **custom Shorts thumbnails for every creator** (23 Nov 2026). Secondary sources only ([youseo.app](https://youseo.app/blogs/made-on-youtube-2026)). | Likely | Series: **TEST (T3 in 2026-12-21.md)** after exp 6 closes. Thumbnails: already exp 13; check in Studio that the option now shows for our channel. |
| U8 | **Channel subscriber engines among the December outliers are story-dense, not ask-dense.** The fastest-growing survival channels (Mas Aconteceu, median 79.5k; JustTheJay, median 1.2k with three videos over 190k in three weeks) post 9-13 minute single-story videos every 2-3 days with no visible subscribe segment in titles or descriptions. | Certain (counts) / Guessing (cause) | **IGNORE as new**: consistent with our earned-ask approach (exp 16); nothing to change before it reads out. |
| U9 | **Faceless channels report reach pressure.** The Next Web (15 Jun 2026) reports that YouTube tunes recommendations towards on-camera faces and since March 2026 tests a viewer survey rating how much a video "resembles AI slop" ([TNW](https://thenextweb.com/news/youtube-ai-slop-crackdown-faceless-creators-collateral-damage)). | Likely (one outlet; YouTube has not confirmed the weighting) | **ADOPT (watch)**: one more reason for the 5 Jan reviewer-view audit (2026-12-21.md, A2). Showing a face or the owner's voice stays off the table. |

Still not found: r/PartneredYoutube or r/NewTubers threads with numbers. Reddit refused both direct and fetcher requests
this run.

## Update, 24 Dec 2026: public repos, checked against our own numbers

91 GitHub repos came up in 12 searches; the 8 most credible were opened. None shows a method with evidence that it won
subscribers. Our own Analytics (1-23 Dec, 3,899 views) says more than all of them.

### What our numbers say

| Finding | Numbers | Tag |
|---|---|---|
| **Long episodes are hardly watched.** Long-form is where the outside data puts most subscribers. | Shorts 3,830 views, long episodes 69 (1.8%). Nine public episodes, 86 public views in total on 24 Dec. | Certain |
| **YouTube hardly passes them on.** | Of the 69: channel page 31, home and subscription feeds 14, suggested 13, search 5, other 6. We can't see impressions through the API, so "not shown" and "shown but not clicked" still look the same. | Certain (sources) / unknown (cause) |
| **Shorts do not send viewers to episodes.** | 1 view from a Short's Related video link; 775 Shorts views since the links went on (16-23 Dec). Experiment 6 closes on 29 Dec. | Certain (few views) |
| **All 5 subscribers gained from Shorts came from one story, the Thai cave.** | Found Alive 3, The Last Day 2: 5 from about 1,590 views of that story's four Shorts. The other Shorts: 0 from about 2,240 views, including Saved by Birds (1,006). | Certain (counts) / Guessing (cause: noticed after the fact, small numbers) |
| **Rate is still normal.** | 5 subscribers now (7 gained, 2 lost), 1.3 per 1,000 views, against a median of 1.91. | Certain |

### Repos

| Repo | Licence | Verdict |
|---|---|---|
| YangGao2023/youtube-small-channel-skill | MIT | **BORROW one habit.** The most honest one: it labels official, reported and inferred claims, and says no case was found of a confirmed cause for near-zero impressions. Borrowed: log impressions, click rate and source for each long episode at day 3 and day 7. Its warning that deleting and re-uploading has no evidence behind it matches our rule. |
| adityaarsharma/youtube-marketing-skills (108 stars) | MIT | **SKIP.** Built for selling plugins. Its "ask at 25% wins 3.2x more subscribers" cites YouTube Creator Academy with no link; experiment 16 already tests the early ask. |
| udify-hq/unbox-channel | Apache-2.0 | **SKIP for now.** Careful outlier tool, but the intel scout already does this job. |
| SimonTheSalesBooster/youtube-growth-agent | none | **SKIP the code (no licence).** Its order is right: clicks, then the first 30 seconds, then trust, then the ask. We are stuck before step one. |
| sharbelxyz/nova-youtube-agent (407 stars) | none | **SKIP.** Idea and script workflow for one creator's AI-tools channel. |
| Chetan-93/youtube-channel-analytics | none | **SKIP.** "60% of subscribers came from Shorts": one channel, no data shown. |
| MoatazSamyy/ranker-youtube; ADII1205/Shorts-Lab | MIT; none | **SKIP.** Analytics dashboards; we read the same numbers directly. |
| View bots, sub-for-sub servers, comment bots, "buy subscribers" (at least 6) | various | **NEVER.** Fake engagement; can end the channel. |

Paid promotion is also out: YouTube's help page, as quoted by the first repo, says subscribers won through Promote do
not count towards monetisation.

### What changes

1. **Find out which wall the long episodes hit.** Owner sends one Studio screenshot with impressions and click rate.
   Under about 1,000 impressions in 28 days: they aren't being shown, so topic and length are the lever. Shown but under
   about 2-3% clicked: titles and thumbnails are.
2. **For the 5 Jan story pick:** add a preference for a rescue people already know, where a group they root for comes
   out alive. This is a hunch from the Thai cave numbers, to be tested by the pick and not treated as proven.

## Update, 24 Dec 2026 (evening): what the scout run adds

Details in 2026-12-24.md. No new method with evidence was found.

| # | Evidence | Tag | Verdict |
|---|---|---|---|
| U10 | **The Shorts feed has nearly stopped showing us**: 110, 24 and 2 feed views on 20, 21 and 22 Dec. YouTube confirmed a Shorts fault on 21 Dec and says it is fixed; creators still report it ([thread](https://support.google.com/youtube/thread/482113939?hl=en)). | Certain (counts) / Likely (same cause) | **ADOPT**: leave Shorts posted during the stall out of experiment 17's subscriber rate. |
| U11 | **Known group rescues are not a sure thing.** On channels under 1,000 subscribers, long videos on six household-name stories had a median of 25 views, against 72 for little-known ones (one story supplies most of the little-known successes). Our Chile Shorts, also a known group rescue, brought no subscribers. | Certain (counts) / Likely (reading) | **TEST** (T2 in 2026-12-24.md): known group rescues against other stories, judged on subscribers. |

The preference for known rescues in "What changes" above stays a hunch.

## Update, 28 Dec 2026

No new method with evidence. Still 5 subscribers: the last gain was on 21 Dec, and none lost since (Analytics, data to 26 Dec) [Certain]. **IGNORE** (nothing to add).

## Spend

GetAnyAPI via Composio (instant account): 1 channel lookup, 2 searches and 13 transcript calls billed in confirmed
batches, **$0.0058**. One batch of 10 transcript calls timed out with an unknown result; if it was billed, add up to
$0.0045, so **at most about $0.010** against the $1.00 cap. Web search and fetch were free. No YOUTUBE_* Data API tools
were used.

## Not verified

- Whether the 2023 subscribe-glow test rolled out on mobile and TV.
- How end screens render on TV.
- Reddit's own help-centre wording (the page returned 403).
- r/NewTubers threads with subscriber numbers: none found through search.
