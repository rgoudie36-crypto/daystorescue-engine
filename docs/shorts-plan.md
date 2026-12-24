# Shorts and the 30-day plan (decided 2026-12-03, after two council reviews)

Why: analytics for 20-30 Nov show 8 views, none from the home feed, suggested videos or the Shorts feed.
YouTube has not shown the channel to anyone yet. Shorts are where it tests new channels on strangers.

## How to post a Short
1. Upload the vertical file. Title from the table (40 characters or fewer; no #shorts needed).
2. Audience: "No, it's not made for kids". Altered content: Yes for painted-style Shorts (realistic AI frames of a real event; the publisher sets it from `contains_synthetic_media`), No only for the old stick-figure Shorts.
3. **Related video**: set it to the full episode. This is the only link a Short can carry, and it is how
   Short viewers become episode viewers. So post a Short only once its episode is public.
4. Description (paste): "From our full day-by-day episode on @DayCountFiles. Every fact is sourced;
   the sources are in the full episode's description."
5. One Short a day.

## The Shorts (files in out/shorts/, built by scripts/shorts.py; scripts/shorts_batch.sh lists the cuts)
| File | Title | Related video |
|---|---|---|
| ep01-note.mp4 | The Note That Came Up on Day 17 | Chilean Miners episode |
| ep01-ration.mp4 | 33 Men, Food for Two Days | Chilean Miners episode |
| ep01-capsule.mp4 | 33 Men Pulled Up One by One | Chilean Miners episode |
| ep02-coldopen.mp4 | 76 Days Alone on a 6-Foot Raft | Steven Callahan episode |
| ep02-fish.mp4 | How He Ate for 76 Days on a Raft | Steven Callahan episode |
| ep02-birds.mp4 | Saved by Birds After 76 Days | Steven Callahan episode |
| ep03-lostfound.mp4 | Lost in the Amazon at 13 | Colombia episode |
| ep03-search.mp4 | Footprints, but No Children | Colombia episode |
| ep04-found.mp4 | Found Alive After 10 Days in a Cave | Thai cave episode |
| ep04-coldopen.mp4 | 12 Boys Trapped in a Flooding Cave | Thai cave episode |
| ep04-plan.mp4 | He Expected the First Two to Drown | Thai cave episode |
| ep04-lastday.mp4 | The Last Day of the Thai Cave Rescue | Thai cave episode |
| ep06-coldopen.mp4 | 6 Days Pinned in a Canyon, Nobody Knew | Aron Ralston episode |
| ep07-coldopen.mp4 | Alone 1,500 Miles From Land | Tami Oldham episode |
| ep06-son.mp4 | The Vision That Kept Him Alive on Day 5 | Aron Ralston episode |
| ep07-pole.mp4 | The 9-Foot Pole That Saved Her Life | Tami Oldham episode |
| ep06-tapes.mp4 | The Real Goodbye Tapes of 127 Hours | Aron Ralston episode |
| ep07-ships.mp4 | 2 Ships Sailed Right Past Her | Tami Oldham episode |
| ep06-utah.mp4 | The Only Clue Was 1 Word: Utah | Aron Ralston episode |
| ep07-sextant.mp4 | Finding Hawaii With a Watch in 1983 | Tami Oldham episode |
| ep08-coldopen.mp4 | Alive in an Air Pocket 30 Metres Down | Harrison Okene episode |
| ep05-crash.mp4 | How Flight 571 Came Down in the Andes | Andes episode |
| ep08-capsize.mp4 | Trapped When His Tugboat Capsized | Harrison Okene episode |
| ep05-radio.mp4 | They Heard Their Own Search Called Off | Andes episode |
| ep08-breath.mp4 | Hour 43: His Own Breath Became the Danger | Harrison Okene episode |
| ep05-avalanche.mp4 | An Avalanche Buried Their Plane on Day 17 | Andes episode |
| ep08-hand.mp4 | The Diver Reached for a Hand in the Wreck | Harrison Okene episode |
| ep05-river.mp4 | The Herdsman Who Found the Andes Survivors | Andes episode |
| ep08-after.mp4 | He Swore Never to Go Back to Sea | Harrison Okene episode |
| ep09-coldopen.mp4 | The Only One of 12 Who Got Away | Jan Baalsrud episode |
| ep09-avalanche.mp4 | Arctic Norway, 1943: An Avalanche Took His Food | Jan Baalsrud episode |
| ep09-choice.mp4 | Norway, 1943: Hide, or Ask Strangers for Help? | Jan Baalsrud episode |
| ep09-snow.mp4 | After 7 Days Under Snow, They Expected a Body | Jan Baalsrud episode |
| ep09-chain.mp4 | He Moved Alone for Only 9 of 63 Days | Jan Baalsrud episode |
| ep11-anniversary.mp4 | 29 Dec 1992: Snowbound in Nevada | Stolpa family episode |
| ep10-coldopen.mp4 | 4 Soldiers, a Barge, and No Fuel in 1960 | T-36 episode |
| ep11-coldopen.mp4 | 5 Nights in the Snow, Then a Long Walk | Stolpa family episode |
| ep10-ration.mp4 | One Pot of Soup a Day for 4 Men | T-36 episode |
| ep11-days.mp4 | New Year's 1993, Snowbound in a Pickup | Stolpa family episode |
| ep10-choice.mp4 | 1960: Would You Board the US Warship? | T-36 episode |
| ep11-advice.mp4 | The 4-Word Rule for Drivers in Snow | Stolpa family episode |
| ep10-missiles.mp4 | 4 Men Adrift in Waters Closed to Ships | T-36 episode |
| ep11-sled.mp4 | Day 5: A Garment Bag Became Their Sled | Stolpa family episode |
| ep10-carrier.mp4 | 1960: Rescued by a Sub-Hunting Carrier | T-36 episode |
| ep11-walk.mp4 | Day 6: He Walked Out Alone for Help | Stolpa family episode |

## The first-3-seconds check (adopted 23 Dec)
Look at the frames at 0, 0.5, 1, 2 and 3 s of every new cut, next to each other, before it is uploaded. For a
public Short, `https://i.ytimg.com/vi/<id>/frame0.jpg` is its live first frame. Pass all six:
1. Frame 0 is one clean picture: no dissolve, no black, no empty scene.
2. A stranger can tell what it shows, and that something is wrong, with the sound off.
3. The hook names a concrete danger, not a tease ("NO ENGINE. NO RADIO. NO MAST.", not "THE BOY HE HADN'T MET YET").
4. The first spoken words are the danger or the person in it, not "that afternoon" or "and sometime in".
5. The picture at 3 s differs clearly from the one at 0 s: a new shot, or a move that reveals something.
6. The first spoken line is as loud as the rest (`speech_level`), and nothing is spoken over a clipped word.

Point 6 is enforced by `level_line`. Point 1 is enforced in code (`clean_entry` in daystorescue/render.py). The idea of comparing these frames comes from
the MIT-licensed Ootto virality skill; its own numbers are for Instagram posts about AI tools, so they are not used.

## Calendar
| Date | Long video and one-time jobs | Short of the day |
|---|---|---|
| 3 Dec | Retitle eps 1-3; set "not made for kids" on all; create playlist "Survival, Day by Day" | ep01-note |
| 4 Dec | Thai cave goes public | ep04-found |
| 5 Dec | | ep04-coldopen |
| 6 Dec | | ep02-coldopen |
| 7 Dec | | ep04-plan |
| 8 Dec | | ep03-lostfound |
| 9 Dec | | ep04-lastday |
| 10 Dec | | ep01-ration |
| 11 Dec | | ep02-birds |
| 12 Dec | | ep03-search |
| 13 Dec | | ep01-capsule |
| 14 Dec | | ep02-fish |
| 16 Dec | Andes goes public (indexed before the 22-23 Dec anniversary) | Andes Shorts from here, the strongest on 22 Dec |
| 17-24 Dec | | Episode 6 and 7 Shorts, one a day, alternating (queued in publish/queue.yaml); ep06 Short titles never mention the arm or the cutting |
| 25 Dec-2 Jan | | Episode 8 and 5 Shorts, one a day, alternating (queued); Andes Shorts never mention what they ate |
| about 2 Jan | Episode 6, 8-12 minutes | its cold open |

On every long video: an end screen pointing to one specific next episode, and a pinned comment that asks
a question (for example, "Which day would have broken you?").

## Weekly (2 minutes, owner)
Screenshot YouTube Studio → Analytics → Reach: impressions and click-through rate are not in the API.
Views, watch time and traffic sources can be pulled through the YouTube connection.

## Checkpoints
| Date | Continue if | Change course if |
|---|---|---|
| 2 Jan | Shorts typically get 300+ views, or any Short reaches 1,000 | Shorts typically under 100 and still no home-feed or suggested traffic: Shorts only, no new long episodes |
| 1 Feb | 50+ subscribers and 3,000+ total views | |
| 3 Mar | 200+ subscribers, or a Short at 10,000 views | under 50 subscribers: park the channel (videos stay up, no agent time) |

Early tests: if no Short passes 500 views by about 15 Dec, the hooks are the problem; rewrite the first
second before cutting more. If under half of viewers keep watching a Short, change its opening.

## New opening (7 Dec)
short-ep04-found, our best Short (908 Shorts-feed views), kept only 24% of viewers past the swipe (healthy is
60-70%). Its first frame was a dark cave painting under a thin hook line and the voice took a beat to start.
From now on every Short opens with the hook big in the top third (white, heavy black outline, dark band), the
picture already on frame 0, the voice within about 0.05 s, a 100->108% push-in over 1.5 s and a lift of a
dark first frame for 2 s (scripts/shorts.py). The six Shorts scheduled 9-14 Dec (except ep02-coldopen on
8 Dec) are re-cut with sharper 3-6 word hooks and shorter clips (18-26 s) and swapped for the uploaded ones
through `replaces:` in publish/queue.yaml (docs/publisher.md). Watch their stayed-to-watch against 24%.

8 Dec, the owner approved rolling it out: the twelve Shorts already uploaded for 15-27 Dec are re-cut the
same way (new 3-6 word hooks, clips of 24-29 s that start on a line and end on a whole sentence) and
swapped one parent episode per run, in date order after the six above: ep01 and ep02 on 10-11 Dec,
ep06 12 Dec, ep07 13 Dec, ep08 14 Dec. Shorts not yet uploaded get the new opening when they are cut.
Two fixes to the opening at the same time: the "Full story" tag keeps at least 30 px of clear space
under a 3-line hook (the hook shrinks to fit), and captions moved down from the middle of the picture,
where they could cover a face, to its lower third, just above the player's title and channel name.
An optional "FULL VIDEO" end note is ready but off until Related video links work (docs/publisher.md).

## Survival dashboard and source line (9 Dec)

Owner approved: a signature look for the channel and research visible in every Short (also a defence against
YouTube's mass-produced content policy). Two optional fields on a Short's queue item, both off unless set:

- `dashboard:` the survival dashboard (docs/style-painted.md, "Survival dashboard"): a DAY or HOUR counter with the
  date, and up to three gauges. Its key times are seconds into the Short or words of the Short's own narration
  (looked up in its subtitles, so they follow a fresh render's timing). It sits top left of the picture, just
  under the gold line, clear of the captions (y about 1480), the end note and the bottom 420 px of player UI.
  Gauge values follow the episode rule: `{level, says: ...}` (sourced) or `{level, est: true}`; a Short whose
  parent is ep09 or later is held to it (bare numbers refused), as is any block with `strict: true`.
- `source:` one line, for example "Source: AP, 9 Apr 1943" (70 characters at most), shown small at the bottom
  left of the picture for the last 4 s; captions in those seconds move up to clear it, and it sits above the
  "FULL VIDEO" end note when that is on.

The four Andes Shorts carry both (facts from episodes/ep05-andes-script.md; DAY 1 = 13 Oct 1972):

| Short | Counter | Gauges | Source line |
|---|---|---|---|
| short-ep05-crash | DAY 1 · 13 OCT 1972 | none (the record gives nothing to measure) | Sources: History Hit; Los Andes (Mendoza) |
| short-ep05-radio | DAY 11 · 23 OCT 1972 | RATIONS empty (food on board gone within about a week) | Sources: Time, 8 Jan 1973; Irish Examiner, 2024 |
| short-ep05-avalanche | DAY 17 · 29 OCT 1972 | RATIONS empty; SHELTER 3 of 5, falling to 1 as the avalanche pours in | Sources: Viven (survivors' site); Irish Examiner, 2024 |
| short-ep05-river | DAY 69 · 20 DEC 1972, ticking to DAY 70 · 21 DEC at "The next morning" | none | Sources: Viven (survivors' site); Infobae, 2022 |

No Andes gauge ever refills RATIONS or mentions what they ate. New Shorts: add both when cutting, from the parent
script's day numbers and sources; a Short cut from an episode with a dashboard can copy its keys for the same lines.

## Subscribe pointer, experiment 17 (16 Dec)

Shorts bring most of our views and almost no subscribers (docs/intel/subscribers.md, S2). From 30 Dec, alternate
Shorts end on a subscribe pointer instead of the "FULL VIDEO" note: `end_pointer: true` on the queue item
(scripts/shorts.py `--end-pointer`; exclusive with `end_note: true`, and it wins over `shorts_end_note`). For the last
3 s the clock hands off to the Subscribe button: the DAY card's gold accent bar grows out of the card (on a Short with
no dashboard, the hook band's gold rule does) and runs down the left margin as a thin gold line, eases through one
soft elbow and closes a gold ring, clockwise like a hand completing a lap, round the player's channel avatar; the ring
then breathes very slowly. "MORE TRUE STORIES" fades in beside the line in the dashboard's panel style. Line and ring
are the episode end plate's leader line and ring at the same weight (3 px on its 1280 layout, 4 px here), so Shorts
and episodes share one mark. No arrowhead, bounce or glow (the owner turned down an arrow version on 16 Dec), and the
label is not an ask: no "subscribe", no urgency. A bezel of faint ticks round the ring exists as `POINTER_TICKS`
(variant B) but is off: at phone size it reads as a sunburst. The ring's centre is `POINTER_TARGET` in
scripts/shorts.py, an estimate of where phones put the avatar; the ring is a little wider than the avatar and open in
the middle so the player's own avatar shows through. Nothing draws in the right-hand action column (`ACTION_X`) or
over the title lines under the channel row. The source line moves right of the line's lane and, with the captions,
above the label, as they do for the note. QA stills: out/qa/exp17/ (not in git).

| Short | Date | How |
|---|---|---|
| short-ep05-avalanche | 30 Dec | re-cut, `replaces: cg7e_wli4kY` (the 16 Dec arrow cut, which replaced 31yrgqfXA-0) |
| short-ep05-river | 1 Jan | re-cut, `replaces: a_9ucj3lnF8` (the 16 Dec arrow cut, which replaced Hxk-qqWng6I) |
| short-ep09-coldopen | 3 Jan | re-cut, `replaces: FS5mfWG938s` (the run after ep05's) |
| short-ep09-snow | 6 Jan | first cut |
| short-ep09-chain | 7 Jan | re-cut 24 Dec: opens on the stretcher passing the German garrison, not on a count |
| short-ep11-anniversary | 29 Dec | first cut |
| short-ep11-coldopen | 9 Jan | first cut |
| short-ep11-days | 14 Jan | first cut |
| short-ep10-missiles | 23 Jan | first cut |
| short-ep10-carrier | 28 Jan | first cut |

short-ep09-choice (5 Jan) keeps the note: it is experiment 10's A/B Short, and a subscribe pointer over "Comment A
or B" would be a second ask over the one that experiment measures. From episodes 10 and 11 on the pointer goes on every other
Short in date order, the A/B Short (short-ep10-choice, 18 Jan) left out of the count, so each episode has Shorts
with and without it. After each swap, set the new Short's Related
video to its episode again in Studio. Read and decide by 31 Jan (docs/experiments.md, row 17).

## Episodes 10 and 11 (queued 16 Dec)

**Owner rule, 16 Dec: no two Shorts from the same episode within 4 days of each other.** Shorts from one episode
are at least 5 days apart; when there are not enough episodes to fill every day, the day stays empty rather than
the rule bending (tests/test_publish.py checks it for episode 10 on). Episodes 10 (public 25 Dec) and 11 (public
28 Dec) alternate from 8 Jan, each every 5 days, so 10-12, 15-17, 20-22 and 25-27 Jan have no Short.

| Date | Short | Hook | Dashboard | Ends on |
|---|---|---|---|---|
| 29 Dec | short-ep11-anniversary | 34 YEARS AGO TODAY | | pointer |
| 8 Jan | short-ep10-coldopen | A STORM CUT THEM LOOSE | | note |
| 9 Jan | short-ep11-coldopen | STAY IN THE VEHICLE. THEY LEFT. | | pointer |
| 13 Jan | short-ep10-ration | HOW LONG MUST IT LAST? | DAY 1 | note |
| 14 Jan | short-ep11-walk | IF HE STOPS, NOBODY FINDS THEM | | note; pilot of the Body heat look (`pictures: ep11_walk`, `accent: cream`) |
| 18 Jan | short-ep10-choice | A: THE SLING. B: THE BARGE. | | note (A/B) |
| 19 Jan | short-ep11-advice | IS STAYING PUT ALWAYS RIGHT? | | note |
| 23 Jan | short-ep10-missiles | WHO SEARCHES A MISSILE ZONE? | DAY 2 | pointer |
| 24 Jan | short-ep11-sled | WAIST-HIGH SNOW, LIGHT SHOES | DAY 5, cave | note |
| 28 Jan | short-ep10-carrier | AFTER 49 DAYS, AN AIRCRAFT | | pointer |
| 29 Jan | short-ep11-days | HOW LONG DO YOU WAIT? | DAY 1-5 | pointer |

- Experiment 15: short-ep11-anniversary publishes on 29 Dec, 34 years to the day after the Stolpas set out and
  the truck stuck. It shares the day with short-ep08-breath; two Shorts that day are allowed for this one test. It
  is cut from the opening chapters' 29 Dec lines, not the cold open, which is set on day five in January.
- Experiment 8: two Shorts per episode carry the dashboard, with keys and facts copied from the episode's own
  dashboard block for the same lines; dashboard and pointer are crossed (one of each per episode).
- Experiment 10: short-ep10-choice is the only A/B Short of the batch; episode 11's A/B scene stays in the episode.
- Hooks mix questions and statements; titles stay inside the 40-character mobile cut (title.py).
- Episode 10: no hook or title mentions the leather or the boots. Episode 11 is a living family: no Short shows or
  names the injuries, and nothing about Clayton's health beyond the record.

## Standing rules from the council
- New long episodes are 8-12 minutes until a retention curve exists.
- Visible human work (for the monetisation review): a structure that fits each story, sources on screen,
  no repeated shots. Fix repeated shots now, not later.
- No paid promotion, no bought views, no link-dropping.
