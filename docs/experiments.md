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
