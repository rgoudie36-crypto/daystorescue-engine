# Hits vs misses: faceless true-story Shorts, 23 Dec 2026

Research only. Tags: **[Certain]** = I saw the data; **[Likely]** = inferred from it; **[Guessing]** = judgement.
Everything here is correlation. YouTube does not publish other channels' stayed-to-watch, so no claim about *why* a
Short was shown more widely can be better than [Likely].

## Answer in short

1. **Nothing in the opening line, title, first picture, pace or ending reliably separates hits from misses inside the
   same channel.** 84 hit/ordinary pairs, 30 channels. Hits and misses mostly use the same template.
2. **Which channel posted it matters far more than which story it tells.** Channel accounts for about 65% of the
   variation in views (log scale); the story for about 4%. We cannot see what the channel effect is made of.
3. **About 1,000-1,600 views is a common stopping point, not a breakout.** 26% of small-channel Shorts end there, and only
   15% of those that reach 900 go past 2,000. Found Alive (1,230) and Birds (1,007) are in that group.
4. **Our spread is normal in shape but in the bottom quarter for level.**
5. **Two things about ours stand out from the field:** 12 of 18 start mid-story, and the recent ones are painted rather than
   bright cartoon. Neither is proven to cost views. Both are cheap to test.

## Data and method

- 16 Shorts searches ("true survival story" and similar, uploaded this month) gave 453 Shorts. I looked up a random 170,
  which gave the channel pool. Two known channels were added (Clean Getaway, GlobeStories Prime).
- Shorts lists for 153 channels including ours; median 22 subscribers, three quarters under 58. After dropping off-topic
  channels and Shorts under 2 days old: 3,858 Shorts from 137 channels.
- "Full-history small channels" = first Short within 60 days, at least 85% of uploads retrieved, at most 1,000 subscribers:
  58 channels, 1,640 Shorts.
- **Pairs:** a hit is at least 5x its channel's median and at least 1,000 views. Each is paired with the nearest Short in
  the same channel at no more than 1.3x the median. Up to 4 per channel. Median ages 20.5 days (hits) and 19.2 (misses);
  median gap 1.6 days.
  - *Breakout pairs* (hit at 5,000+): 44 pairs, 17 channels.
  - *Reached-1,000 pairs* (hit at 1,000-5,000, miss mostly under 300): 40 pairs, 13 channels.
- Openings were hand-coded from transcripts in shuffled order without views shown. Not fully blind: I had already seen the
  biggest hits. 70 of 84 pairs had usable narration (32 breakout, 38 reached-1,000).
- p-values are sign tests, uncorrected. With about 25 features tested, one or two at p < 0.05 are expected by luck.
  Several pairs share a channel, so the true uncertainty is larger than the p-values suggest.

**Limits.** Channels were found through search, so ones that search does not surface are missing. Some view counts come
rounded. Only one snapshot of most Shorts. Broad search terms let in some general-history channels.

### Channels used for pairs

| Group | Channels (subscribers) |
|---|---|
| Breakout pairs, survival or rescue | SHADOWED_LEGACY (322), Alive Somehow (205), What Really Happened (1,520), Survival Files (60), On The Verge Story (912), Strangeography (311), Lives Against the Odds (92), It Really Happened Films (423), First-Hand History (89), OddsTold (58), 1 MORE (113) |
| Breakout pairs, wider true stories | The Clunkworks (7,220), Clean Getaway (4,100), GlobeStories Prime (773), Lucid Films (6,100), RoganTapes (342), Dreamscape of History (898) |
| Reached-1,000 pairs, small or weak | survivedanimated (249), Thin Air (33), KenXP (79), Barely Survived It (6), Survival Chronicles (9), Castaway Minds (19), Thin Margin (19), Bizarre History Files (27), Stories That Hit (56), Persistent Tales (6), But True. (25), Cosmystic (17), The Curiosity Ledger (41) |

This is 30 channels rather than the 10-15 asked for, because the lookups were cheap and the extra pairs help.

## 1. What separates hits from misses in the same channel

Values are share of hits / share of misses, or medians. [Certain for the counts]

| Feature | Breakout pairs (hit / miss) | Reached-1,000 pairs (hit / miss) | Reading |
|---|---|---|---|
| Opens on a situation, danger or paradox | 93% / 87% | 50% / 50% | No clear difference |
| Opens on a date or scene-setting | 0% / 6% | 26% / 28% | No clear difference |
| Starts mid-story | 6% / 6% | 13% / 13% | No difference |
| Opens with a question or "did you know" | 0% / 0% | 10% / 7% | No clear difference |
| Outcome given in the first ~32 words | 21% / 9% (6 vs 2 pairs, p=0.29) | 28% / 39% (5 vs 9) | No difference overall: 25% / 25% |
| Person named in the first ~12 words | 21% / 9% (5 vs 1, p=0.22) | 23% / 21% | No clear difference |
| Number in the first line | 34% / 31% | 57% / 65% | No clear difference |
| Words per minute | 175 / 178 | 152 / 152 | No difference |
| First sentence length, words | 14 / 15.5 | 11 / 10 | No difference |
| Length, seconds | **95 / 76** (longer in 22 of 31, p=0.03) | 59 / 57 (p=0.31) | Weak lean to longer in breakouts; see below |
| Number in the title | 56% / 37% (8 vs 2, p=0.11) | 65% / 57% | Weak lean, not established |
| Question, how, why or what title | 28% / 25% | 0% / 0% | No clear difference |
| "Survived / lived / alive" in the title | 15% / 15% | 34% / 15% (11 vs 4, p=0.12) | Weak lean, not established |
| Much-covered survival story | 28% / 12% (8 vs 3, p=0.23) | 34% / 31% | No clear difference |
| Ends on a question | 12% / 6% | 15% / 13% | No clear difference |
| Ends on a comment/follow prompt or question to viewer | 9% / 9% | 21% / 15% | No clear difference |
| Person visible in the first frame (all 84 pairs) | 77% / 70% | 45% / 45% | No clear difference |
| Headline text on the first frame (all 84 pairs) | 45% / 36% (5 vs 1) | 42% / 38% (2 vs 0) | Weak lean (7 vs 1 combined, p=0.07) |
| Black first frame (all 84 pairs) | 0% / 0% | 20% / 28% | No clear difference |
| Likes per 1,000 views | 17 / 22 | 17 / 24 | Misses slightly higher; likes do not predict reach |

Seamless loops: I did not measure these. From the last 14 words, almost all hits and misses end on the outcome or a closing line.

**Larger check without transcripts.** Within-channel comparisons over about 4,000 Shorts:
- Length vs views: average within-channel correlation **0.00** across 109 channels. [Certain] The lean to longer breakouts
  above does not show up as a general rule.
- Title number: -1.6 points of within-channel rank (100 channels). Question mark: 0. Emoji: -1. Hashtag: -3. All
  indistinguishable from zero. [Certain]
- Title starting He/She/They: +5 points (85 channels). "Survived/lived/alive": +6 points (73). Title of 40 characters or
  fewer: +4 points (88). Real but tiny, and partly topic mix. [Likely]

**The same story gets every possible result.** [Certain] The Joe Simpson rope story has 1.67M (Clunkworks), 21.7k (Survival
Files) and 2.9k (survivedanimated). The three first lines are all strong:
- Clunkworks: "Four days after Simon Yates cut the rope holding his friend, he heard a noise in the dark and thought it was a dog."
- Survival Files: "This man's partner just cut his rope. Four days later, he thanked him."
- survivedanimated: "His partner cut the rope and he survived."

Clunkworks tells it from the unexpected side (the man who cut the rope). One example, so [Guessing] that this matters.

### Famous vs obscure

Matched by title keywords, so approximate. Most stories sit within ten points of the middle of their channel's range.
Higher: the cut-rope story (0.72 average rank, 22 Shorts) and Vulović (0.70, 19). Lower: Alvarenga (0.40, 35) and Prosperi
(0.45, 41). Ours: Callahan 0.54 (27), Thai cave 0.51 (20), Ralston 0.50 (29), Oldham 0.49 (7), miners 0.46 (35). None of our
stories is a handicap or an advantage. [Likely]

### Between channels: one visual lead

Because the channel matters so much, I compared channels at 150 subscribers or fewer (94).
- No useful link with median views: length (-0.03), share of much-covered stories (0.02), share of number titles (-0.15).
- Emoji in titles tracks higher channel medians (0.45), but shows nothing within a channel, so it probably marks a type of
  creator, not a cause. [Likely]
- **Bright cartoon figures vs painted, photoreal, stock or text visuals.** I coded one typical Short per channel. In the
  middle 58 channels, coded without knowing views: cartoon median 368 views (27), others 198 (31), p about 0.15. The top
  and bottom 18, coded knowing which was which, showed 12 of 18 against 4 of 18. Overall 457 vs 122. The direction is
  consistent, but the blind part alone is not significant. **[Likely at best that a difference exists; Guessing that it
  causes anything.]**

## 2. How long Shorts keep gaining, and how skewed views are

**Gaining views.** [Certain for the measurement] I pulled the same lists twice, about 16 minutes apart (about 1,100 Shorts
with exact counts). That is a short window and public counts update in steps, so treat the rates as rough.

| Age | Shorts | Any change in 16 min | Growth, as a daily rate |
|---|---|---|---|
| under 1 day | 71 | 42% | 75% |
| 1-2 days | 52 | 19% | 25% |
| 2-4 days | 110 | 6% | 2.5% |
| 4-7 days | 147 | 8% | 3.5% |
| 7-14 days | 273 | 1% | 0.7% |
| over 14 days | 444 | 1% | under 1% |

So an ordinary Short is close to finished after about 2 days. Ours agree: Birds had 850 in under a day and has 1,007 now;
Found Alive had 937 at 48 hours and has 1,230 now.

Breakouts can keep going. Compared with our 15 Dec intel notes: the Clunkworks rope Short went from 324k to 1.67M in 8 days
(now 14 days old), SHADOWED_LEGACY from 138.5k to 172.7k, and Clean Getaway's Kabul Short from 2.34M to 2.64M. Two others
were flat (the ship-rudder Short at 2.18M, GlobeStories' Koepcke at 277k). [Certain, 5 Shorts]

**Skew.** Shorts at least 2 days old. [Certain for this sample]

| Views | Full-history small channels (1,482 Shorts) | Channels with a Short this high in their first 18 (29 channels with 18+) | Ours |
|---|---|---|---|
| 1,000+ | 30%, about 1 in 3 | 24 of 29 | 2 of 18 |
| 2,000+ | 4.7%, about 1 in 21 | 8 of 29 | 0 |
| 5,000+ | 2.6%, about 1 in 38 | 4 of 29 | 0 |
| 10,000+ | 1.7%, about 1 in 59 | 2 of 29 | 0 |
| 100,000+ | 0.07%, 1 in about 1,500 | not measured | 0 |

- The averages hide clustering: a few channels supply most of the high results. In the 95 channels with 50 or fewer
  subscribers, 18.5% reach 1,000 and only 5 of 2,682 (0.2%) reach 10,000. That group is biased low, because a channel that
  breaks out stops having 50 subscribers.
- **100,000 is not a planning target.** The estimate rests on a single Short.

**Is ours normal?** Shape, yes; level, low. Our median is 101. Among 47 comparable channels with 10+ Shorts, the quartiles
are 99, 359 and 1,039, and 12 of 47 are at or below ours. Two of 18 over 1,000 has a 33% chance if our true rate matched the
50-or-fewer-subscriber group (18.5%), but about 6% at the 30% full-history rate. So: unlucky or somewhat weak, and 18 Shorts cannot tell which. [Likely]

**Upload number and pace.** [Likely] Median views do not climb steadily with experience: 223 for uploads 1-5, 433 for 11-20,
137 past 41 (different channels in each band). Channels at up to 1.3 a day and at 1.3-2.5 a day have similar typical medians
(474 and 458); above 2.5 a day it is 64. Overall link with pace is weak (-0.20, 49 channels).

## 3. What viewers react to

465 top comments on 37 hits. [Certain for the quotes; Likely for the themes, which I grouped by reading]
- **Judging a choice.** The most-liked comment of all, on the rope Short, has 6,900 likes: "Those who have never been faced
  with an impossible choice have no right to judge." On Kabul: "Honestly, I agree with their actions" (2,900).
- **"I would never do that"**, especially caves: "stay out of caves, especially underwater!" (2,400).
- **Relief and admiration**: "Thank goodness the family didn't give up. I like a happy ending." (1,900).
- **Jokes about the odd detail**: "same day delivery" on the man in the crate (1,400).
- **Checking facts and naming gaps.** Dive times called fake; several viewers noting that a rescuer died in Thailand.
- "AI" complaints are present but few and lightly liked in this set.

I did not read comments on misses (most have none), so this describes hits. It does not show that these reactions cause them.

## 4. Our 18 Shorts on the same features

| Feature | Ours | Field | Does the evidence say it matters? |
|---|---|---|---|
| **Starts mid-story** | **12 of 18** | 16 of 144 coded Shorts (11%) | Our clearest difference. Unproven: hits and misses do it equally, and our own mid-story Shorts have the *higher* median |
| Length | 19-33 s | middle half 42-66 s | No general effect. All of ours are at the short end |
| Pace | 124-197 wpm, painted ones faster | about 150-175 | No difference |
| Person named early | 2 of 18 | 15-22% | No |
| Outcome given early | 2 of 18 | 25% | No |
| Title | 40 characters or fewer, number in most | 45-49 characters typical | Tiny effect at best |
| Headline on frame 0 | 18 of 18 | about 40% | Weak lean in our favour; keep |
| First picture | Picture in a box between dark bands | Mostly full-screen, by eye | Not tested |
| Style | First 12 cartoon, last 6 painted | Mixed | The visual lead above |
| Comments | 0 on all 18 | Misses also have a median of 0 | Normal at this size |

Examples of our mid-story openings: "and one piece of luck." (Pole), "and sometime in the dark, he sees something" (Vision),
"That afternoon, at the 24 hour mark, he turns on his video camera" (Tapes), "Now the problem isn't rock, it's math."
(33 Men). A stranger cannot tell who or where from the words alone; the headline has to carry it.

**This does not explain our own results.** Pole starts mid-story and has our best stayed-to-watch (54.6%). So do Birds (39.4%)
and Found Alive (25.3%, most viewed). Canyon is self-contained and got 31.3%. The five Shorts coded self-contained have a
median of 38 views; the 12 mid-story ones about 100. The reason to test is that we are unusual, not that it is known to hurt.

**Style.** Our cartoon Shorts of 10-16 Dec had a median of 172 and the painted ones 62 at the 22 Dec check. That matches the
direction of the visual lead, but story, voice, opening and AI label changed at the same time, as experiments.md already notes.

## 5. Changes worth testing (3)

Production is paused until about 5 Jan. Run these one after another, not together, and keep them off Shorts already in
experiments 8, 10 and 17. All are small samples: a pass means "keep going", not proof.

| # | Change | Metric | Pass / fail |
|---|---|---|---|
| **T1. Cartoon vs painted** | 12 Shorts, alternating the two existing styles; same voice, headline layout and opening rule. The AI label will differ between arms and cannot be separated from style | Views at day 7 | **Pass:** cartoon median at least 2x painted, and at least 4 of 6 cartoon Shorts beat the painted median. **Fail:** otherwise; stay painted |
| **T2. Self-contained first sentence** | 12 Shorts, alternating. Test arm: the first sentence says who is in danger and where, with no "that afternoon" or "and". Control: the cut as it would be today | Stayed-to-watch, pooled by arm (Studio) | **Pass:** at least 8 points higher, with 400+ feed impressions per arm. **Fail:** under 3 points. Between: extend by 6 |
| **T3. One complete story, 75-120 s, built on a contested choice** | 6 Shorts told start to finish, one a week in place of a clip | Views at day 7 | **Pass:** 3 of 6 reach 1,000 (about 2% likely at our current 2-in-18 rate). **Fail:** 0 or 1. Two: extend by 6 |

T1 has the most direct bearing on the pictures now being made. T3 rests on the weakest evidence: the lean to longer
breakouts and the comment themes. T2 partly overlaps the danger-first re-cuts of 19 Dec, so count those in the test arm.

## 6. What this contradicts in our current approach

1. **"Any Short reaches 1,000" is too easy a checkpoint** (2 Jan row in shorts-plan.md). 24 of 29 comparable channels did it
   within 18 Shorts. A Short past 2,000 (8 of 29) says more. The other half of that row, a typical 300+, is close to the
   comparison median of 359 and is a fair bar. We are at about 100.
2. **Found Alive and Birds should not be used as models.** They stopped where a quarter of small-channel Shorts stop.
3. **"Open on a concrete danger" is sound hygiene, not a known growth lever.** Misses do it as often as hits.
4. **Fine-tuning titles for Shorts is low value.** Every title effect found is about 6 points of rank or less.
5. **Avoiding crowded stories does not look necessary for Shorts.** Story explains about 4% of the variation. This says
   nothing about long episodes.
6. **A second daily Short (experiment 6's reward) has no support here.** Pace shows no benefit.

It supports: the headline on frame 0, reading results at 48 hours, one Short a day as reasonable, and the 23 Dec note that a
good stayed-to-watch alone does not bring reach.

## Spend

**$0.43** of the $1.50 cap, from the charges returned by GetAnyAPI. No YouTube Data API calls. No videos downloaded; only
public thumbnail images. Nothing in any repo was changed.
