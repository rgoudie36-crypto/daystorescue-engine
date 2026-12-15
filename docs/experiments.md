# Experiments

Each experiment changes one thing, names a success metric and a decision date, and ends in keep or drop.

| # | Started | Change | Metric | Decide by | Result |
|---|---|---|---|---|---|
| 1 | 2026-12-03 | Shorts from every episode, one a day, linked to the full episode | Shorts median views; any Short past 500 by 15 Dec; viewed-vs-swiped > 50% | 2026-12-15 | |
| 2 | 2026-12-03 | Retitle eps 1-3 with the event name people search | Search views per video over 21 days | 2026-12-24 | |
| 3 | 2026-12-05 | Long episodes at 18-19 min (Thai cave, Andes) vs 8-12 min from ep6 | Average view percentage and watch hours per video | 2027-01-02 | |
| 4 | 2026-12-03 | Visual style test, same 27 s scene: stick figures vs painted frames | Council verdict, then eps 6+ vs eps 4-5 on average view % and CTR | 2027-01-02 | Council chose painted; adopted from ep6 |
| 5 | 2026-12-03 | ElevenLabs narration (Steven) vs Kokoro | Average view % of ep6+ vs eps 4-5; re-voiced Shorts vs originals | 2027-01-02 | Adopted from ep6 |

## Baselines
- 2026-12-03, Studio Content tab, last 28 days: 43 thumbnail impressions, 13.9% CTR (~6 clicks; too few impressions to judge CTR). Reach, not packaging, is the bottleneck. Watch impressions per week: target > 1,000/week by mid-December; under 200/week on 15 Dec means the Shorts hook format changes.
- 2026-12-05 (check-in). Analytics API, 28 Nov-2 Dec (latest data available): 11 views, 5 watch minutes, 0 subs. Traffic: channel page 7, subscriber 2, search 1, other 1; no browse, suggested or Shorts feed yet. Live counts 19:00 UTC 5 Dec: short-ep01-note 61 views two hours after going public (first public Short; the Shorts feed is testing it), ep04 2 views, eps 1-3 at 6/12/1.
- 2026-12-08 (check-in). Studio (owner, 7 Dec): short-ep04-found 937 views in 48 h, 908 from the Shorts feed, 24.0% stayed to watch vs 76.0% swiped, 10 likes, +3 subs; channel 1,033 views in 48 h. Analytics API still only through ~5 Dec. Action: new Shorts opening (98d0302, a210ccc) and 18 scheduled Shorts replaced in date order; 4 done by 8 Dec (ep04 plan/lastday, ep03 lostfound/search). Read: stay rate of the 9 Dec Short on 11 Dec vs 24%.
- 2026-12-10 (owner, Studio). short-ep04-plan with the new opening ("He Expected the First Two to Drown", WWAL5n7okrY, 9 Dec): 9 views, 12 in 48 h, 9 from the Shorts feed, 8.3% stayed vs 91.7% swiped (1 of 12), 0 likes, 0 subs, retention "not enough data". Read: inconclusive. The feed tested it on about 9 people and stopped, so the stay rate is noise; the comparison with Found Alive's 25.3% (1,200 views) can't be made at this size. Possible confound: same story as Found Alive, published 3 days later. Next read: the stay rates of the replaced Shorts from 11-15 Dec taken together, plus Found Alive vs the rest on feed reach.
- 2026-12-11 (check-in). Replacements finished: all 18 scheduled Shorts now carry the new opening (last two, ep08 coldopen/capsize, on 11 Dec 05:10 UTC), no skips or errors. Analytics API, 4-11 Dec (data through 8 Dec): 1,469 views; Shorts feed 1,394, search 41 (first real search traffic), channel 21. Found Alive 1,217 views at 53.9% average viewed, +3 subs; every other video under 115. Daily: 108 / 924 / 98 / 335 views on 5-8 Dec. No owner action needed; next read at the 15 Dec checkpoint.
- 2026-12-14 (owner, Studio Shorts list). New-opening Shorts, live views: Saved by Birds After 76 Days (13 Dec, hook "WHY WERE BIRDS CIRCLING THERE?") 850 in under a day; The Last Day of the Thai Cave Rescue (11 Dec) 218; 33 Men, Food for Two Days (12 Dec) 170; Lost in the Amazon at 13 (10 Dec) 33; 0 comments on all. Read: 3 of the last 4 passed 150, against 1 of 6 before the new opening. Question and danger hooks lead; the Amazon story (a fact-list hook) and the 9 Dec plan hook trail. Still to get: Birds' stay rate.
- 2026-12-14 (owner, Studio). Saved by Birds After 76 Days: 39.4% stayed vs 60.6% swiped, 1.8 watch hours, 6 likes, 0 subs. First clean read of the new opening at scale: +14 points on Found Alive's 25.3% (old opening, similar reach). Question hook, voice from frame 0, push-in. Subscribers still don't follow from Shorts.
- 2026-12-15 (owner). Related video set on the first 20 Shorts (eps 1-4, 6, 7). Andes and tugboat Shorts wait until their episodes are public (16 and 19 Dec); reminder set for 20 Dec. Read from here: views of the long episodes from Shorts (traffic source SHORTS / related video) before vs after 15 Dec.

- 2026-12-15 (owner, Studio top content, last 28 days). Found Alive 1.2K, Saved by Birds 1.0K, Thai cave Last Day 225, 33 Men 173, 12 Boys 122: all five top items are Shorts; no long episode reaches 122 views in 28 days. Realtime 1,135 views in 48 h, mostly one spike (Birds). Read: the new opening lifts Shorts reach, but nothing yet flows to the long episodes, which carry the watch hours. Experiment 6 (Related video, decide 29 Dec) is the test of that link.
| # | Started | Change | Metric | Decide by | Result |
|---|---|---|---|---|---|
| 6 | 2026-12-15 | Related video links from Shorts to episodes | Related-video clicks / Short views (Studio), 14 days | 2026-12-29 | <1%: Shorts stay mainly a reach tool; >=2%: add a second daily Short |
| 7 | ep09 | Survival dashboard + one decision point in long-form | Average view % and 30 s retention vs eps 6-8 | 14 days after ep09 | keep if >= +5 points |
| 8 | next Shorts batch | Dashboard overlaid on Shorts, 3 pairs vs matched non-dashboard Shorts | Stayed-to-watch %, related-video clicks; each Short >= 500 views | after 3 pairs | keep if stayed % >= +3 points across pairs |
| 9 | ep09 | Thumbnail: count plus one word ("N DAYS ALONE") vs current, Studio Test & Compare | Watch-time share (Test & Compare winner) | Test & Compare result | adopt if it wins on ep09 and ep10 |
| 10 | Shorts | One Short ending on a real A/B choice, "answer in comments" | Comments per 1,000 views | 1,000 views | 0 comments = drop |
| 11 | eps 9-10 | YouTube auto-dubbing on (free; Studio setting, owner) after 1-2M-view Hindi survival retellings (docs/intel/2026-12-15b.md) | Share of views from dubbed audio tracks at 28 days | 2027-02-01 | keep if >= 10% |
| 12 | ep11 | Evidence-question title (a document or object + a question) vs the eps 6-9 title style | Impression CTR at 14 days | 14 days after ep11 | adopt if >= +20% CTR |
| 13 | next 6 Shorts | Custom Shorts thumbnail (dashboard frame) | Views from search + channel page | 2027-01-15 | keep if >= +25% |
| 14 | 3 chapters of an episode | 2.5D parallax (Depth-Anything-V2-Small on CPU + numpy warp) on painted plates | Retention drop-off per minute in those chapters vs the rest | 2027-01-31 | adopt if >= 15% less drop-off |
| 15 | Shorts | "On this day" anniversary Shorts (Stolpa 29 Dec, Mawson 8 Jan, T-36 17 Jan) | Views at 48 h vs the median Short | 2027-01-20 | adopt if 2 of 3 beat the median |
