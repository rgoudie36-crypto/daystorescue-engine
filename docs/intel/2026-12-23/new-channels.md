# New faceless survival channels: what separates breakouts from flops (23 Dec 2026)

Research only. Data: GetAnyAPI YouTube search, channel, channel-videos, channel-Shorts, video and transcript lookups,
23 Dec 2026, about 10:00-10:30 UTC. Views are current totals. "≥10k", "≥1k" etc. mean views today.
Tags: [Certain] = I saw the data; [Likely] = the data point this way; [Guessing] = judgement.
Everything here is observational. Nothing below proves cause.

## Short answer

1. **Most new channels fail, and those that break out do it early.** 42 of 326 (13%, 95% range 10-17%) have any
   long video ≥10k. 34 of those 42 had it by upload 9. [Certain, for this sample]
2. **Our story rule does not separate winners from losers.** Stories it passes and stories it rejects reach 10k
   equally often (3.2% vs 3.1%). It would have rejected 25 of the 41 hits over 100k. [Certain for counts]
3. **The two halves of the rule point opposite ways.** "Many videos over 100k" (a worn-out classic) goes with fewer
   views. "Someone had a recent hit with it" does not hurt, and looks slightly good when the story is not a classic. [Likely]
4. **Famous stories are the worst choice for a new channel, and they are what we have made.** 8 of our 9 public episodes
   score 4-5 out of 5 for fame. Channels that opened mostly with little-known stories broke out about 5x as often (36% vs 7%). [Likely]
5. **Many things we believed matter show no difference** between a hit and an ordinary upload on the same channel: opening
   style, title twist, concrete object in the title, length, "How/Why" titles. [Certain that no difference was seen; small effects possible]

## 1. The cohort

**How it was built**
- 68 searches (24 famous story names, 24 obscure story names, 20 generic phrases such as "lost at sea true story"), each
  run for "this month" and "this year", sorted by relevance, 2-3 pages. Result: 4,195 videos from about 3,360 channels.
- Pulled the full long-video list for all 501 channels with two or more matching long videos, plus a random 350 of the 2,564 with one.
- Kept channels whose first visible upload was under about 9 months ago, with ≥5 long videos, in English, and with ≥60% of
  titles being narrated true survival or disaster stories (titles judged by a language model that did not see views).
- Result: **329 channels, 5,582 long videos**. Three are left out of the base rates: ours, Final Coordinates (all 63 videos
  over 10k from upload 1) and It's A Miracle (looks like re-uploaded TV).

This is larger than the 20-30 asked for, because calls were cheap. A closer look (Shorts, subscribers, descriptions) covered
the 42 breakouts and 40 random non-breakouts. Thumbnails and openings were compared in 63 pairs from 43 channels.

**Bias that remains**
- Search favours videos with views. Channels found through two or more videos broke out 15% of the time (39/267); channels
  found through only one, 5% (3/59). **The true rate is probably below 13%.** [Likely]
- Dead or deleted channels, and any whose videos search never shows, are missing. All of this pushes the rate up.
- The sample is young: median age about 30 days. Some "never" channels have simply not had time.
- A rebranded old channel with deleted videos looks new here.
- "Faceless" was checked from thumbnails, transcripts and descriptions for the closer-look group only. I watched no videos.
- List dates are rounded ("3 weeks ago"). Exact dates were fetched only for breakouts.
- Story names and fame scores (1-5) come from a language model reading titles, blind to views. Expect some errors.

## 2. Base rates

| Channel age | Channels | Any video ≥10k | Any video ≥100k |
|---|---|---|---|
| under 25 days | 133 | 3 (2%) | 0 |
| 25-45 days | 123 | 18 (15%) | 7 (6%) |
| 45-100 days | 45 | 14 (31%) | 8 (18%) |
| over 100 days | 25 | 7 (28%) | 4 (16%) |
| **All** | **326** | **42 (13%)** | **19 (6%)** |

- **Never broke out: 284 of 326 (87%).** Median best video of all channels: 266 views. Median first upload: 30 views.
- By your definition (≥10x the median of at least 3 earlier uploads, and ≥10k): 30 channels, median upload 6-7. That
  definition misses channels that hit on uploads 1-3, so the tables use "first video ≥10k". [Certain]
- **Upload number of the first ≥10k video** (42 channels): 12 on upload 1, 19 by upload 3, 25 by 5, 34 by 9, 41 by 15. Median 4.
- **Channel age at that moment**: median 9 days; 32 of 42 within 3 weeks; 34 within 30 days.
- **It often does not repeat.** 18 of the 42 have exactly one video ≥10k. For the 39 with at least 5 later uploads, 21 had
  none of the next 5 reach 10k.

**Where that puts us** (9 episodes, best 23 views):
- Of 58 channels with 20+ uploads and nothing ≥1k in their first 9, 10 later passed 1k and **2 (3%) later passed 10k**
  (JustTheJay at upload 16, Aliana Santiago at upload 13). [Certain]
- Of 36 channels with 10+ uploads whose first 9 are all under 50 views today, **none** has reached even 1k. The 95% range still
  allows up to 10%, and the median follow-up is only 9 more uploads. [Certain for the count]
- Caution: a later hit usually lifts older videos too, which would move a channel out of these groups. So the true odds are
  somewhat better than these figures. [Likely]

## 3. Breakouts against non-breakouts (channel level)

Channels at least 25 days old with 8+ uploads: 165, of which 35 (21%) broke out. Measured on the **first 5 uploads**, so that
channels copying their own hit do not distort it.

| First 5 uploads | Broke out |
|---|---|
| Under 30% famous stories (fame 4-5) | 29/81 (36%) |
| 30% or more famous stories | 6/83 (7%) |
| Median length under 18 min | 19/117 (16%) |
| Median length 18 min or more | 16/47 (34%) |
| **18+ min and under 30% famous** | **16/32 (50%)** |
| 18+ min and 30%+ famous | 0/15 |
| Under 18 min and under 30% famous | 13/49 (27%) |
| Under 18 min and 30%+ famous (closest to us) | 6/68 (9%) |
| Person or event named in under 30% of titles | 25/80 (31%) |
| Named in 70% or more of titles | 2/43 (5%) |

- In a combined model only "names the person or event in the title" stood out clearly (z = -2.7). Fame (z = -1.6) and
  length (z = 0.9) overlap with it, so their separate effects are not proven. [Likely]
- **Focus**: breakouts opened with a tighter mix of settings (60% of the first 5 in one setting vs 47%; 37 vs 130 channels, before exclusions). Island, polar and
  open-sea stories were more common (50% vs 38%, weak). [Likely]
- **Cadence**: no advantage to posting more. Under 2 a week 32% (9/28); 2-4 a week 24%; 4-7 a week 21%; 7+ a week 20%. (This
  four and the next line use the 165-channel group before exclusions, 167 in all.) [Certain for counts]
- Median upload rate 3.3 a week for breakouts, 4.0 for the rest.
- **Shorts**: 23 of 42 breakouts have no Shorts at all, against 12 of 40 non-breakouts. Shorts are not needed for a long-form
  breakout. This does not show that they hurt. [Certain for counts]
- AI disclosure in the channel description: 1 of 42 vs 2 of 40. No difference.

### Closer look: 30 of the channels (random picks from each group)

| Channel | Long videos | Shorts | Age (days) | Median length | Median views | Best | First ≥10k: upload / day |
|---|---|---|---|---|---|---|---|
| Forgotten Coordinates | 51 | 0 | 201 | 11 m | 1.0k | 1.3M | 10 / 42 |
| Yoreed Unveiled | 10 | 0 | 81 | 14 m | 30k | 614k | 2 / 19 |
| Stokewell | 39 | 48+ | 42 | 18 m | 1.7k | 464k | 1 / 0 |
| Pauline J. Matis | 19 | 0 | 29 | 9 m | 2.9k | 384k | 1 / 0 |
| Extreme Survival Stories | 7 | 0 | 81 | 16 m | 29k | 348k | 1 / 0 |
| The Long Wait | 8 | 0 | 34 | 20 m | 5.9k | 142k | 1 / 0 |
| Imagine If... | 41 | 11 | 158 | 8 m | 1.2k | 116k | 9 / 23 |
| Grim Depths | 8 | 0 | 53 | 18 m | 379 | 66k | 4 / 21 |
| Time Untold | 11 | 12 | 58 | 20 m | 447 | 56k | 5 / 33 |
| Feral Endure | 9 | 0 | 176 | 19 m | 296 | 47k | 6 / 163 |
| Horizon Seven | 10 | 10 | 72 | 13 m | 1.3k | 41k | 3 / 4 |
| Adrift & Alone | 30 | 0 | 33 | 22 m | 1.3k | 31k | 14 / 14 |
| Cape Meridian | 5 | 0 | 76 | 19 m | 9.3k | 22k | 1 / 0 |
| Survival Record | 9 | 0 | 61 | 14 m | 51 | 14k | 3 / 18 |
| Lethal Past | 58 | 0 | 270 | 34 m | 197 | 6.3k | never |
| The Erased Explorers | 16 | 0 | 120 | 66 m | 438 | 6.4k | never |
| The Drowned Log | 18 | 0 | 60 | 30 m | 373 | 2.7k | never |
| Continental Curiosity | 18 | 48+ | 244 | 8 m | 136 | 1.2k | never |
| Vic.3DStory | 26 | 48+ | 30 | 9 m | 99 | 1.0k | never |
| The Failure File | 38 | 48+ | 30 | 13 m | 11 | 716 | never |
| Worst Place To Be | 13 | 21 | 30 | 10 m | 29 | 483 | never |
| Wow_Ranking | 47 | 18 | 30 | 10 m | 21 | 425 | never |
| Audio Mantra | 67 | 0 | 61 | 27 m | 29 | 295 | never |
| Edge of Alive | 16 | 0 | 61 | 13 m | 12 | 286 | never |
| Hidden America Docs | 8 | 0 | 30 | 23 m | 69 | 269 | never |
| TENAVO | 11 | 10 | 28 | 8 m | 9 | 199 | never |
| Against The Odds | 46 | 48+ | 31 | 31 m | 7 | 106 | never |
| They Should Be Dead | 11 | 11 | 31 | 13 m | 25 | 71 | never |
| West of the Wire | 17 | 9 | 30 | 14 m | 16 | 62 | never |
| Storyvault-NOW | 19 | 15 | 30 | 21 m | 0 | 4 | never |

All were found through story-name or generic searches. "48+" = one full page. Ages of "never" channels are rounded.

## 4. Same channel: hit against ordinary upload

A hit = ≥10k and ≥10x the median of the channel's other videos (102 hits, 43 channels).

**Showed a difference**

| Feature | Result | Tag |
|---|---|---|
| **Duration count on the thumbnail** ("15 YEARS", "133 DAYS") | On 31 of 62 hits vs 19 of 62 ordinary uploads. Where only one had it, the hit had it 16 times to 4 | [Likely]. I coded which side was which blind, but recognised some hits |
| "Alone" in the title | Ranks higher within its channel (t = 4.7, 222 channels) | [Likely], small |
| Years or months in the title; island setting | Higher (t = 3.3 and 3.8). 35% of hits are island stories vs 19% of the rest | [Likely] |
| "True Survival Story" in the title | Higher (t = 3.0) | [Likely], small |
| Desert stories; urban or industrial disasters | Lower (t = -4.5 and -5.8) | [Likely] |
| Fame 5 stories; question-mark titles | Slightly lower (both t = -2.3) | [Guessing]: over 30 features tested, so one or two will look like this by chance |

**No clear difference (things we believed mattered)**

| Feature | Hit vs ordinary |
|---|---|
| Date in the first 30 s | 38 vs 39 of 63 |
| Danger stated early | 51 vs 49 |
| Teaser of the ending | 23 vs 24 |
| Question to the viewer | 5 vs 4 |
| Person or ship named in the opening | 29 vs 29 |
| Opens on a concrete scene | 54 vs 47 (11 to 4 where they differ; not significant) |
| Length | 18.3 vs 18.4 min |
| Concrete odd object in the title ("walrus skin") | 57% of hits vs 60% of the rest |
| Second-beat twist in the title | 45% vs 48% |
| Name in the title | 18% vs 18% |
| Close-up face on the thumbnail | 13 vs 20 of 62 (leans against faces; not significant) |

Within a channel, thumbnails are nearly always one template: painted or photo-real figure, 2-4 words in yellow and white. The
hit and the ordinary upload look alike. The template is not the difference. [Certain for the pairs viewed]

## 5. Same story, different channels

50 stories told by 8+ new channels where the best version passed 1k; top fifth vs bottom half of versions.

| Story | New-channel videos | Median views | Best |
|---|---|---|---|
| Lone woman of San Nicolas Island | 37 | 123 | 2.3M (True Survival Stories, upload 17); also 163k, 61k... and 36 |
| 'Ata castaways | 62 | 187 | 1.3M (Forgotten Coordinates, upload 27, 11 min); 122k; 56k... and 20 |
| Russian sailors / Arctic winter hut stories | 56 | 256 | 672k (JustTheJay); 528k (Worth Knowing Files, upload 2); 130k... and 9 |
| Elephant Island and Endurance | 122 | 23 | 464k (Stokewell, upload 2); 445k; 256k... and 7 |
| Tami Oldham (our ep 7) | 29 | 23 | 128k (The Long Wait, upload 5); 44k; ... ours 23 |

- **An almost identical title can get 528k, 130k, 2.2k or 15 views.** "4 Men Were Left on an Arctic Island for 6 Years: True
  Survival Story" was used by Worth Knowing Files, VATLAS, Adrift & Alone and Lantern Hound. [Certain]
- The clearest difference is the channel: the better versions came from channels whose *other* videos also do better (50 of 50
  stories). Once that is controlled for, neither length nor naming the person explains anything further (1,921 videos). [Likely]
- Longer versions won in 45 of 50 stories (18 vs 12 min), and unnamed titles in 37 of 46. Both fade in the control above,
  so they may mark a better-made channel rather than cause views.
- Better versions were also uploaded about 2 weeks earlier (48 of 50). Part of that is only more time to collect views.
- Channel size does not explain it: The Long Wait has 1,160 subscribers now, Survival Record 13.

## 6. The story rule, tested

Rule: reject if more than 5 story videos over 100k, **or** any faceless/non-English version over 10k in the 60 days before.
Applied as of each upload date, using today's view counts, English searches only, and any other channel's video as competition
(I did not separate faceless ones). So this is close to our rule, not identical: stricter on who counts, looser on languages.

**All videos where the story was identified and checked (3,229; 321 channels)**

| Group | Videos | Median views | ≥1k | ≥10k |
|---|---|---|---|---|
| Rule passes | 739 | 18 | 7.3% | 24 (3.2%) |
| Rule rejects | 2,490 | 19 | 7.1% | 78 (3.1%) |
| – classic only (>5 over 100k) | 305 | 18 | 4.3% | 8 (2.6%) |
| – classic and recent hit | 1,401 | 15 | 5.4% | 33 (2.4%) |
| – **recent hit only, not a classic** | 784 | 31 | 11.4% | 37 (4.7%) |

Uploads at least 14 days old tell the same story: pass 3.9%, reject 4.2%, recent-hit-only 6.8% (34/502).

**Hits with the story confirmed**: 97 of 102. Rule rejects 53, passes 44. Over 100k: rejects 25 of 41. First ≥10k video of a
channel: rejects 22 of 35. In 56 same-channel pairs, it rejects 33 hits and 37 ordinary uploads. **No clear difference.** [Certain for counts]

**By fame** (uploads 14+ days old, story identified)

| Fame | Videos | Median views | ≥1k | ≥10k |
|---|---|---|---|---|
| 1-2, little known | 521 | 83 | 18.6% | 34 (6.5%) |
| 3, known to survival fans | 1,053 | 32 | 8.0% | 33 (3.1%) |
| 4 | 644 | 24 | 6.8% | 19 (3.0%) |
| 5, film or household name | 580 | 16 | 4.3% | 10 (1.7%) |

**Answer: famous stories do worse for small new channels. Recently covered stories do not do worse.** Within one channel the
fame effect is small, so part of it is which channels choose famous stories. [Likely]

**Our own stories, as told by other new channels** (median views; share ≥10k)

| Story | Videos | Median | ≥10k |
|---|---|---|---|
| Chilean miners | 67 | 9 | 0 |
| Callahan | 66 | 38 | 1 |
| Colombia children | 11 | 12 | 0 |
| Thai cave | 52 | 14 | 1 |
| Ralston | 53 | 12 | 0 |
| Oldham | 28 | 23 | 2 |
| Andes 1972 | 81 | 10 | 1 |
| Okene | 97 | 11 | 2 |
| Baalsrud | 25 | 7 | 0 |

Total 480 videos, 7 over 10k (1.5%). Our 2-23 views per episode are **normal for these stories on a new channel**. They are not
evidence that our episodes are worse than others. [Certain for counts]

## 7. What the evidence contradicts in our approach

1. **The recent-video half of the story rule.** It rejects proven demand and buys nothing measurable. The classic half (>5
   videos over 100k) is mildly supported. The 17 and 21 Dec runs suspected this; there is now a denominator.
2. **Choosing famous stories** (eps 1-8). This was the weakest group in the cohort.
3. **Experiment 2: adding searchable event names to titles.** Channels that name the person or event in most early titles broke
   out 5% of the time, vs 31% for those that rarely do. Naming may help search and still go with little browse reach. Read tomorrow's
   decision (24 Dec) with that in mind. Within one channel, naming made no difference, so this is not proof.
4. **Heavy tuning of cold opens and title twists.** No difference found in 63 pairs. Keep them good; do not expect reach from them.
   This covers long videos only, not Shorts openings.
5. **Shorts as the route to long-form reach.** More than half of breakouts had none.

Supported: experiment 9 (day count on the thumbnail), 18-20 min length (weakly), and the realistic painted look (common in both groups).

## 8. Three changes worth testing

With numbers this small, each test can only catch a large effect. The 28-day mark is used because most breakouts show early.

**T1. Replace the story rule for the next 4 episodes.** Reject only if more than 5 story videos over 100k, or the story has a film or
is a household name. A recent hit by another channel is allowed, and noted as a plus. Prefer island, polar or open-sea stories, all
4 in one setting.
- Metric: views per episode 28 days after publishing.
- Pass: at least 1 of 4 reaches 1,000 views **and** the median is 50 or more. Fail: none reaches 200. In between: 4 more.
- Expectation: 14.9% of such videos by new channels passed 1k, so about 48% chance that at least one of four does, if we are typical.

**T2. Situation titles with no name, plus the duration count on the thumbnail.** Form: who, condition, duration, place, for example
"4 Men Were Left on an Arctic Island for 6 Years". Do not copy a rival's wording. Apply to eps 1-3 once experiment 2 is decided
(24 Dec), and fold the thumbnail part into experiment 9.
- Metric: browse plus suggested impressions on eps 1-3, 28 days after vs 28 days before (Studio).
- Pass: at least 2x and at least 200 impressions, without losing more than 30% of search views. Fail: under 200 impressions; restore the names.

**T3. A long-form checkpoint at episode 18.** Because later breakouts are rare once the first 9 uploads are quiet, decide in advance.
- Metric: best 28-day views of any long episode up to episode 18, counting only episodes made under T1 and T2 from now on.
- Pass: any episode ≥1,000 views; continue. Fail: none; stop long-form in this form and take the choice (Shorts only, a new
  channel, or park) to the owner.
- This is a stopping rule, not a claim that the channel is penalised. I found no evidence either way on that.

## 9. Limits and spend

- Not studied: click-through, retention, impressions and traffic source (private to each channel). The largest differences may be there.
- Why near-identical videos get 528k and 15 views is not explained by anything visible from outside. It may be luck, video
  quality or early viewer response. [Guessing]
- Transcripts were captions, first 30 s; labels by a language model with no hand check beyond spot reading.
- Spend: **about $0.75** of the $1.50 cap, about 2,900 calls, as billed. No YOUTUBE_* calls. No repo touched, nothing posted.
