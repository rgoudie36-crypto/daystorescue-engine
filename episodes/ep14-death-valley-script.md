# Episode 14 — "Why Did 2 Families Stay in Death Valley?" (working title)

Status: DRAFT 17 Dec 2026 for the orchestrator's review. Painted documentary style with evidence frames
(docs/style-painted.md, "Evidence frames") and the strict survival dashboard. Target publish 2027-01-06T17:00Z
(docs/decisions.md, 16 Dec 2026; publish/queue.yaml cadence: ep11 28 Dec, ep12 31 Dec, ep13 3 Jan, every three days).
Word count and timings at the foot of this header.
Logline: Death Valley, winter 1849-50. A party of gold-rush emigrants who took a short cut is stuck at a spring on the
valley floor, living on their oxen. Two young men, William Lewis Manly and John Rogers, walk out to find food and
promise to be back in fifteen days. The fifteen days run out. Most of the camp walks; two families, the Bennetts and
the Arcanes, wait. The two men walk back in after twenty-six days, and on 7 March 1850 everyone who waited reaches a
ranch in California alive.

Why this story (decision of 16 Dec 2026, docs/decisions.md; screen in docs/intel/story-bank.md, "Episode 14 screen"):
- A new setting (desert) after snow, raft and jungle; survivors; a public-domain primary source (Manly, 1894).
- A clean, documented decision point: the deadline passes; wait at the wagons, or walk out. Both choices had
  survivors (the Wades walked and lived; the Bennetts and Arcanes waited and lived), and one man who walked died
  (Culverwell). That is the honest A/B.
- 6 Jan falls inside the real wait (Manly and Rogers were on the road), so the episode lands in its own anniversary.
- Sources: William Lewis Manly, *Death Valley in '49* (San Jose: Pacific Tree and Vine Co., 1894; Project Gutenberg
  #12236) [MAN]; National Park Service pages [NPS1][NPS2][NPSW][NPSB]; the Timbisha Shoshone Homeland Act [USC];
  others as listed under Sources.
  Sourcing rule for this episode: Manly is the only eyewitness narrative we read, written 44 years after. Where he
  stands alone, the narration attributes him ("Manly wrote", "by Manly's count", "as Manly tells it") or the line
  is plainly his story of his own trip. Every date the record does not pin down is voiced as "about" or "the sources
  disagree", and the panel carries `about: true`. Wikipedia [WIKI][WIKILC] is background and never the only source
  for a narrated fact.

Title candidates (run through `.claude/skills/yt-package/title.py`, 2026-12-17; output in "Notes"):
- KEEP: "Why Did 2 Families Stay in Death Valley?" + thumbnail "73 DAYS · 1849" (40 chars, 100/100, inside the
  40-character mobile cut, exactly at it). The question is the decision point, answered at ~5:51. "1849" on the
  thumbnail and "1849", "'49ers" and "Lost '49ers" in the description and tags separate it from the 1996 "Death Valley
  Germans" case, which fills English search for "Death Valley".
- "2 Families Stayed in Death Valley. Why?" + "73 DAYS · 1849" (39 chars, 100/100). Fallback if the mobile feed
  clips the kept title's question mark.
- "Why Did 2 Men Walk Back to Death Valley?" + "73 DAYS · 1849" (40 chars, 100/100). Leans on Manly and Rogers; second,
  because its answer is the end, not the middle.
Thumbnail: "73 DAYS · 1849" (count plus the year, three words; the 73 in yellow; repeats no title word). 73 equals the
panel's final counter (DAY 73 · 7 MAR 1850) and the narration ("Day seventy-three", "That was day seventy-three").
Image: a wide desert valley floor at low sun, white salt flat, dark bare mountains behind; in the middle distance,
small, from behind, a slow line of oxen packed with cloth, one ox carrying two children in side pockets, two men
on foot ahead. No faces, no text on the image, no wagons with markings.

Story: In the fall of 1849 a wagon train bound for the gold fields left the Old Spanish Trail in what is now Utah for
an untested short cut west; most of the wagons turned back, and more than twenty went on [NPS1][NPS2]. On Christmas
Eve the first of them reached Travertine Springs at the mouth of Furnace Creek, in the valley later called Death Valley
[NPS1][NPS2]. The Bennett and Arcane families, with Manly, crossed the valley, failed to get their wagons over the
Panamint Range, and fell back to a spring, the place now called the Bennett-Arcane Long Camp [NPS1][MAN][WIKILC].
Manly and Rogers walked out for help, agreed to return in fifteen days, and came back after twenty-six [MAN][NPS1].
Most of the camp had left; the two families walked out with them in the fore part of February and reached the
Rancho San Francisco (Manly: San Francisquito) on 7 March 1850 [MAN][NPS1].

Names: William Lewis Manly (Manly; "Manley" on the 1949 marker [WIKILC]); John Rogers (John Haney Rogers); Asabel
("Asa") and Sarah Bennett, children George, Melissa and Martha [MAN][NPSB]; J. B. Arcane, his wife, son Charles [MAN].
The NPS spells the family "Arcan" (and Mrs. Arcan as Abigail); Manly writes "Arcane". The narration says Arcane and
does not give Mrs. Arcane's first name. Harry (Henry) and Mary Wade [NPSW][MAN]. Capt. Culverwell (no first name in our
sources). Rev. James W. Brier [NPS2] ("J.W. Brier" in [MAN]). The Earhart brothers [MAN] (not named beyond that).
The Timbisha Shoshone [USC][NPS3]: named once as the people whose homeland this is; not cast as a threat.

Day counting: Day 0 = Monday 24 Dec 1849, Christmas Eve, first wagons at Travertine Springs [NPS1][NPS2], said in
narration only; the panel starts at DAY 1, Tuesday 25 Dec (`day1: 1849-12-25`), as episodes 9-13 did. Then about
DAY 13 = 6 Jan 1850 (Manly and Rogers leave; `about: true`), about DAY 28 = 21 Jan (the fifteen days are up;
`about: true`), about DAY 39 = 1 Feb (they walk back in; `about: true`), DAY 42 = Mon 4 Feb (the Jayhawkers reach the
rancho [MAN][WIKI]), DAY 73 = Thu 7 Mar 1850 (the families reach the ranch [MAN]) [CALC]. The clock stops at DAY 73 ·
7 MAR 1850 as briefed: the sources do not force a different end. Manly himself names 7 March as the end ([MAN], ch.
XI: "It was now the 7th day of March 1850 ... for four long months we had wandered") and the families camp that day
"about a hundred yards from the house we have so long striven to reach".
Why the middle dates are "about": Manly's own dates don't fit together. He puts the arrival at the first ranch on
"either one of the very last of December 1849 or the first of January 1850" (ch. X), which would mean leaving camp
within days of Christmas; but he also says the return was "pretty near February first" after "twenty six days on
the road" (ch. X), which puts the departure near 6 January. The panel follows the second reading (it agrees with
the NPS "nearly a month" [NPS1] and with the families leaving in "the fore part of February" [MAN]); chapters 4, 6
and 13 say the sources disagree. The Santa Clarita Valley history page dates the ranch arrival 1 January (search
summary only; page refused our fetch) and a compiled Wikipedia mirror says they set out "at the start of 1850": both
lines are background, not sources.

Editorial lines (brief of 17 Dec 2026):
- Culverwell's death is said plainly (ch 8), once with what Manly records of where he lay (alone, on the sand, the
  canteen empty), never described or shown. Ch 9 says how (he could not keep up and turned back). Manly's sentence
  about his body is not used. The other dead of the detour are a number, once (ch 13).
- Manly's slurs and his fear of attack are never quoted, paraphrased or shown (he uses a slur for Native people
  in ch. X, at the moment he fires the signal shot; the narration keeps the shot and drops his reason). The
  Timbisha Shoshone are named once as the people whose homeland the valley is and remains (ch 2), with two things
  Manly records that show people who lived there and knew the land: a clay bowl set into a rock face to catch
  seeping water, and squashes they grew, which the emigrants took and Manly said they had no right to (ch 2). Ch 13
  closes the loop with the 2000 Homeland Act. Manly's fears that the camp had been attacked, his word for them there, and
  the claim that oxen had been shot are CUT (fact check).
- No feelings beyond what is on record. Manly's words, Bennett's and Sarah Bennett's are attributed.
- "Sources disagree" is voiced where the record splits: when Manly and Rogers set out (ch 4), the New Year's Day
  arrival (ch 6), the length of the trip (ch 7: 26 days by Manly, "nearly a month" by the NPS), who said "Good bye
  Death Valley" (ch 11), and in ch 13 the three dates the record doesn't settle.
- The 4 Feb Jayhawker reunion: VERIFIED in the primary text. Manly (ch. XIII, "Story of the Jayhawkers") gives the
  ranch arrival as "the fourth day of February, 1850", and his appendix "The Jayhawkers" says "February 4th is the
  day of the annual meeting". Wikipedia [WIKI] adds the 1872-1918 run of reunions (citing the Online Archive of
  California's Jayhawker Party collection; not read). The narration says "for decades" and does not give the years.
  Johnson, *Escape from Death Valley* (1987) not read.
- Experiment 16: episode 14 is in the ASK arm (pattern ep10, ep12 ask; ep11, ep13 no-ask; docs/experiments.md).
  As in eps 10 and 12: one reason-based subscribe line at the first chapter break, after "The clock starts" (end of
  ch 1, ~1:24), and the NEXT CLOCK end plate with `ask: true` and "subscribe" in its one line. No other ask.
- Narration word count (lines starting `> `, citation tags removed): 1,983 words; about 13:13 at 150 wpm, 13:20 with
  the 7 s decision pause. The cold open runs about 32 s and states the stakes (two men out, fifteen days, nobody
  comes, two families stay) by 0:25. The decision question is at ~5:18; the reveal at ~5:51.
- Chapters (for the description; `chapter:` on the first shot of each section when the YAML is built): 0:00 Cold
  open · 0:32 The cut-off · 1:29 Christmas · 2:26 The wall · 3:34 Fifteen days · 4:54 Stay or walk · 6:20 Over the
  mountains · 7:18 The way back · 8:01 Seven wagons, four · 8:46 What the waiting cost · 9:55 Old Crump · 10:47 Good
  bye · 11:20 The seventh of March · 12:02 Why they stayed. Times are at 150 wpm plus the pause; they move with the
  real voice.

---

## Saturation check (NOT RE-RUN in this draft)

The orchestrator's screen of 16 Dec passed it (14 searches; docs/intel/story-bank.md: 2 story videos over 100k,
National Park Diaries 261k and Wonderhussy 137k; no faceless version in 60 days over 4.8k, Segredos do Velho Oeste,
Portuguese). The 16 Dec rule says a pass is good for about a week: **re-run before voicing** (names plus 2-3 generic
English phrasings and Spanish, Portuguese and Russian, as the episode 13 re-check). Not run here: it is a paid
GetAnyAPI call and this draft spent nothing. Add "Lost 49ers", "Death Valley 1849 Manly Rogers", "Bennett Arcane",
"emigrants Death Valley Christmas 1849", "familias Valle de la Muerte 1849", "Vale da Morte 1849 famílias",
"Долина Смерти 1849 переселенцы".

---

## 0. Cold open (0:00–0:32)

> Death Valley, the winter of eighteen forty-nine. Two young men walk out of a camp in the desert to find help. [MAN][NPS1]
>
> They promise to be back in fifteen days. [MAN]
>
> Behind them, a camp of emigrants, four small children, and a few worn-out oxen. [MAN]
>
> Fifteen days pass. Nobody comes. [MAN][CALC]
>
> Most of the camp packs up and walks. Two families don't. [MAN][NPS1]
>
> This is the story of the people who stayed, and the ones who didn't, and what the desert did with each choice.

## 1. The cut-off — DAY 0 (0:32–1:29)

> Fall, eighteen forty-nine. A wagon train heading for the California gold fields is on the Old Spanish Trail, in what's now Utah. [NPS2][NPS1]
>
> Word goes round of a short cut, straight west. Most of the wagons take it. Most of those soon turn back. [NPS2][NPS1]
>
> Some don't. More than twenty wagons push on west. [NPS1]
>
> One of them is William Lewis Manly, twenty-nine, a hunter, walking ahead to scout. Forty-four years later he wrote the book this story leans on. [MAN]
>
> On Christmas Eve, the first wagons come down into a long, low valley, and find a spring at the mouth of a canyon. Today it's called Travertine Springs. [NPS1][NPS2]
>
> On this channel, that night is day zero. The clock starts.
>
> Every story on this channel is one clock, counted day by day from the record, so if that's the kind of story you came for, subscribe.

## 2. Christmas — DAY 1 (1:29–2:26)

> Day one. Christmas Day, eighteen forty-nine. [CALC]
>
> Manly, scouting ahead, walks into the camp of a preacher, the Reverend James Brier. He's giving his sons a lecture on the value of education. [MAN][NPS2]
>
> Manly wrote that it seemed very strange, with starvation staring everyone in the face. [MAN]
>
> Some of the emigrants are living on their oxen alone now, one ox at a time. [MAN][NPS2]
>
> And this valley isn't empty. It's the homeland of the Timbisha Shoshone, and it still is. [USC][NPS3]
>
> The night before, coming down a canyon, Manly found a clay bowl fixed to a rock face to catch water seeping down it. The people who lived here had put it there. He drank from it. [MAN]
>
> Earlier, the emigrants had found a pile of squashes, grown, Manly thought, right where they lay. They took them. Manly wrote that they had no right to that food. [MAN]

## 3. The wall — about DAYS 2–12 (2:26–3:34)

> The families Manly travels with cross the valley floor, south and west, toward the mountains on the other side. [MAN][NPS1]
>
> Asabel and Sarah Bennett, with three children. J. B. Arcane, his wife, and their son. [MAN]
>
> They drive their wagons up a canyon into the Panamint Range. Near the top, it closes into a wall of rock. [MAN][NPS1]
>
> They turn around. On the way down, one of Bennett's oxen lies down and can't get up. [MAN]
>
> Back at a spring on the valley floor, they hold a meeting. Manly wrote down their questions. How long can the oxen last? How long can the people? [MAN]
>
> Asa Bennett makes a proposal. Send two of the youngest, strongest men ahead on foot, to find a settlement and bring back food. Everyone else waits at the spring. [MAN]
>
> He thinks the trip won't take more than ten days. [MAN]
>
> Nobody volunteers. Bennett names Manly. He says he knows Manly well enough to know he'd come back if he lived. [MAN]
>
> The second man is John Rogers, a big, strong man from Tennessee. [MAN]

## 4. Fifteen days — about DAY 13 (3:34–4:54)

> They pack seven-eighths of an ox, dried, into two knapsacks. A couple of spoonfuls of rice. A little tea. [MAN]
>
> The camp collects all its money. Arcane gives about thirty dollars. Others add coins. [MAN]
>
> They agree on a deadline. Fifteen days. [MAN]
>
> When they leave, the Bennetts and Arcanes are the last to say goodbye. Sarah Bennett asks God to bring some food to her starving children. [MAN]
>
> When did they leave? Manly's book has them reaching the first ranch around New Year's Day, so late December. Count back twenty-six days from when he says they got back, near the first of February, and it's nearer the sixth of January. The sources disagree, and the panel says about. [MAN][WIKI][CALC]
>
> Who stays? The Bennetts and their three. The Arcanes and their son. The youngest children are about two. [MAN]
>
> Two Earhart brothers and a grown son. An old seafaring man, Captain Culverwell. Eleven adults in all. [MAN]
>
> And camped a little way off, keeping to themselves, Harry and Mary Wade and their children. [MAN][NPSW]
>
> The next morning, from the top of the range, Manly and Rogers look west. Range after range. Snow far to the north. [MAN]
>
> Manly wrote that they knew right then fifteen days would probably be impossible. [MAN]

## 5. Stay or walk — about DAY 28 (4:54–6:20)

> Back at the spring, here's where they are.
>
> No more wagon road. The canyon was a dead end. [MAN][NPS1]
>
> Oxen they eat one at a time, and every ox they eat is one less to carry them out. [MAN]
>
> Small children who can't walk out. [MAN][NPSB]
>
> Water here. A spring. [MAN][NPS1]
>
> And fifteen days come and go, and the desert to the west is empty. [MAN][CALC]
>
> If you were at that spring, what would you do?
>
> A: wait at the wagons for Manly and Rogers.
>
> B: pack the oxen, and walk out now.

*(Pause, 7 s, not narrated: the two options hold on screen; no music change.)*

> Comment A or B.
>
> Here's the logistics.
>
> Waiting means eating the oxen in place, and trusting two men you can't see. [MAN]
>
> Walking means a route nobody in camp has seen, with the water holes unknown. That's our reading.
>
> And here's what they did.
>
> Most of them walked. The Wades had already gone, soon after the two men left, to find their own way. [NPSW][MAN]
>
> Others left within a week. The last party left about two weeks before the two men got back. Culverwell went with them. [MAN]
>
> The Bennetts and the Arcanes stayed. [MAN][NPS1]
>
> Manly writes that one of those who left said the boys would be fools if they ever came back. [MAN]

## 6. Over the mountains — about DAYS 13–26 (6:20–7:18)

> Manly and Rogers are walking west. [MAN]
>
> They come down to a stream, and run to it, and it's as salty as brine. [MAN]
>
> They find the trail of another lost party, the Jayhawkers, and holes in the sand where those men dug for water and found none. [MAN]
>
> Manly writes that a thin sheet of ice on some rocks saved their lives. [MAN]
>
> Manly's knee gives out, and they have to walk slowly. He later called it a blessing. At full speed, he wrote, they'd have gone on to the coast and lost more time. [MAN]
>
> And then, over a last ridge, green grass and cattle. Hundreds of them. [MAN]
>
> Manly shoots a yearling steer, and they eat. [MAN]
>
> Manly thought it was New Year's Day. He also wrote that the calendar was the least of his troubles. His other dates make New Year's hard to fit. The sources disagree. [MAN][WIKI][CALC]

## 7. The way back — about DAYS 26–39 (7:18–8:01)

> They head back with three horses and a one-eyed mule, carrying flour, beans, and dried meat. [NPS1][MAN]
>
> On the way back, one horse is ridden to death. The other two have to be left behind. [NPS1][MAN]
>
> The little mule climbs the rocks, Manly wrote, like a cat. [MAN]
>
> The deadline has long gone. Manly had worked out it would take twenty-four days or more. [MAN]
>
> His fear, in his words, was that the camp might take a notion to move on, and that would be fatal. [MAN]
>
> In all, they're on the road twenty-six days, by Manly's count. The Park Service calls it nearly a month, and more than three hundred miles. [MAN][NPS1]

## 8. Seven wagons, four — about DAY 39 (8:01–8:46)

> About day thirty-nine. Somewhere near the first of February. [MAN][CALC]
>
> A few miles from camp, they find Captain Culverwell, dead. Alone, on the sand, his canteen empty. [MAN]
>
> The Park Service counts one death during the long wait. [NPS1][WIKILC]
>
> They left seven wagons. Now they can see four, with the covers off. No oxen. No movement. [MAN]
>
> A hundred yards out, Manly fires one shot. [MAN]
>
> A man comes out from under a wagon, looks around, and throws his arms up. [MAN]
>
> "The boys have come," he shouts. "The boys have come." [MAN]
>
> The Bennetts and Arcane run out to meet them. [MAN]
>
> Bennett's first words, as Manly tells it: he knew they'd found some place, because they had a mule. [MAN]

## 9. What the waiting cost (8:46–9:55)

> The camp had about given up on them a week before, and had started getting ready to move on. [MAN]
>
> They'd cut up the wagon covers to make packs for the oxen. They'd emptied feather beds for the cloth. [MAN]
>
> After hearing what the route was like, Bennett said he was sure none of them would have lived if they'd tried it alone. That's his view, in Manly's book. [MAN]
>
> Little Martha Bennett had been so sick that her parents expected to lose her. She came through. [MAN]
>
> And the people who walked out? Culverwell turned back, and died on the way. [MAN]
>
> The Wades went south, found the tracks of an earlier wagon train, and got to Los Angeles. They were the only party to bring their wagon and their oxen out of Death Valley. [NPSW][DVNHA]
>
> Choice B worked for the Wades. For Culverwell, it didn't. What happened to every other party that walked, our sources don't follow. Choice A cost the Bennetts and Arcanes a month of waiting, and they lived. That's our reading of the record.

## 10. Old Crump (9:55–10:47)

> Now they all have to walk. Manly tells them it's about two hundred and fifty miles to anywhere they can live. No wagons can make it. [MAN]
>
> Bennett has an old, steady ox called Old Crump. [MAN][NPSB]
>
> They take two hickory shirts, sew up the necks, and sew them together at the tails. Two pockets, one on each side of the ox. [MAN][NPSB]
>
> The two youngest ride in the pockets. George and Melissa sit on top and hold on to a strap. [MAN]
>
> Sarah Bennett and Mrs. Arcane ride oxen too. [MAN]
>
> Sarah Bennett asks Manly if he's left anything out. She can see it will be nearly a month before she sets foot on good ground again. [MAN][NPSB]
>
> Fore part of February, by Manly's account. Rogers leads. Arcane follows with Old Crump and the children. [MAN]

## 11. Good bye — about DAY 42 (10:47–11:20)

> Up on the ridge of the Panamints, they look back at the valley. [MAN]
>
> Manly wrote that they took off their hats and said, "Good bye Death Valley." [MAN][NPS1]
>
> The Park Service tells it as "someone is said to have." Either way, that's where the name comes from. [NPS1][MAN]
>
> Day forty-two. The fourth of February. On the other side of the mountains, the Jayhawkers walk into a ranch, and are fed. [MAN][WIKI][CALC]
>
> For decades after, the survivors met every year on the fourth of February. [MAN][WIKI]

## 12. The seventh of March — DAY 73 (11:20–12:02)

> Then the Mojave. Twenty-three more days, in the Park Service's count. [NPS1]
>
> The women walk with a staff in their hands. Old Crump still carries the children. [MAN]
>
> Day seventy-three. The seventh of March, eighteen fifty. [MAN][CALC]
>
> They come down a green valley, to a ranch house on the Rancho San Francisco. [MAN][NPS1]
>
> Every one of the Bennetts and Arcanes who waited at that spring walks in alive. [MAN][NPS1][NPSB]
>
> The people at the ranch feed them, and won't take payment. Manly wrote that none of them ever forgot it. [MAN]
>
> Manly wrote that he would always remember two dates. The fourth of November, when they left the trail. And the seventh of March. [MAN]

## 13. Why they stayed (12:02–13:20)

> Here's what the record agrees on. [MAN][NPS1]
>
> A short cut that cost four months. At least thirteen people dead on the whole detour. [MAN][NPS2]
>
> And at the spring where two families waited, one death, a man who left and came back. [NPS1][MAN]
>
> Here's what it doesn't settle: the day the two men left, the day they reached the ranch, the day they walked back in. Manly wrote it forty-four years later, and his dates don't all fit. [MAN][CALC]
>
> So why did two families stay?
>
> Here's our reading.
>
> They had water. They had small children who couldn't walk out. And Bennett had picked a man he was sure would come back if he lived. [MAN][NPSB]
>
> Waiting wasn't safe. Martha nearly died, and they were a week from leaving themselves. [MAN]
>
> Walking wasn't certain death either. The Wades walked, and lived. [NPSW]
>
> And the valley that got its name that winter was never empty. In two thousand, Congress recognized it as part of the Timbisha Shoshone homeland. [USC]
>
> But two men walked back into Death Valley, past the deadline, past a dead man, to a camp most people had already left. [MAN]
>
> Sarah Bennett's words to them are on screen. [MAN]
>
> That was day seventy-three.

## End plate (NEXT CLOCK; experiment 16 ASK arm)

*(After the last story line, never over it. DAY counter stops at DAY 73 · 7 MAR 1850 and turns gold, "CLOCK
STOPPED"; frame dims; 20 s hold. `ask: true`: the narrated line names the next date and asks once. The end-screen
Subscribe element sits on the ring at the end of the leader line.)*

Episode 15 is not chosen yet: `title`, `when` and `teaser` are placeholders for the orchestrator, and the `line` names
only the date until it is. Header date checked against publish/queue.yaml: episodes publish every three days (ep11 28
Dec, ep12 31 Dec, ep13 3 Jan, ep14 6 Jan), so episode 15 is 9 Jan and "NEXT CLOCK · 9 JAN" stands. When episode 15
is picked, keep the title under about 15 characters at 52 px (`card_layout` does not wrap it) and rewrite the line in
the episode 12 form ("The next clock starts in <place>, in <month, year>. If you want to be there for day one,
subscribe."). Checked with `daystorescue.endplate.check` on 2026-12-17: no problems (`ask: true`, "subscribe" in the
line).

```yaml
endplate:
  plate: ep14/END_endplate_desert   # see the shot list when it is built
  hold: 20
  ask: true                         # experiment 16: ep14 is the ask arm
  header: "NEXT CLOCK · 9 JAN"
  title: "EP15 TITLE"               # placeholder until the orchestrator picks episode 15
  when: "EP15 DATE · PLACE"         # placeholder
  teaser: "EP15 TEASER"             # placeholder, at most 60 characters
  line: "The next clock starts on the ninth of January. If you want to be there for day one, subscribe."
```

---

## Sources

Read 2026-12-17. Manly's text from Project Gutenberg (plain-text file, free); other pages through the session's
fetch and search tools (free; the fetch tool paraphrases unless asked for exact text, so **every quote on a card is
re-read against the source before render**: for Manly, the Gutenberg text or the Library of Congress / Berkeley scan
of the 1894 edition).

[MAN] William Lewis Manly, *Death Valley in '49* (San Jose: Pacific Tree and Vine Co., 1894; public domain),
Project Gutenberg #12236, https://www.gutenberg.org/ebooks/12236. Chapters used: IX (the cut-off; the squashes,
"we had no title to this produce"), X ("A Long, Narrow Valley": the clay bowl; Christmas Day and Rev. Brier; the
canyon and the turn-back; Bennett's proposal, "not more than ten days"; the packs, the money, the farewell; who stayed;
the summit view and "fifteen days which had been agreed upon"; the salt stream; the ice; the lame knee; the cattle and
"either one of the very last of December 1849 or the first of January 1850"; "twenty four or thirty days at best";
the horses and the mule; Culverwell; the shot; "The boys have come"; Bennett's mule line; "twenty six days on the
road"; "If those boys ever get out ..."; the people who left, the last "some two weeks before"; "pretty near February
first"; Martha; Old Crump and the shirts; "fore part of February 1850"), XI ("Good bye Death Valley!"; the ranch
people's hospitality and refused payment; "the 7th day of March 1850 ... four long months"; the camp "a hundred yards
from the house"), XIII (the Jayhawkers at the San Francisquito ranch "on the fourth day of February, 1850"; their
annual meeting on 4 Feb), and the appendix "The Jayhawkers" ("February 4th is the day of the annual meeting").
Written in 1893-94 from memory, 44 years after; his dates are loose and he says so. His text uses slurs for Native
people; none is repeated.
[NPS1] National Park Service, Death Valley NP, "The Lost '49ers",
https://www.nps.gov/deva/learn/historyculture/the-lost-49ers.htm (last updated 1 Oct 2021): Christmas Eve 1849 at
Travertine Springs; more than 20 wagons continued; Bennett-Arcan party across the salt flats, failed at Warm Springs
Canyon, sent Manly and Rogers; "nearly a month", "more than 300 miles to Mission San Fernando"; three horses and a
one-eyed mule, one horse ridden to death, two abandoned; "Two families with children had patiently remained";
"Only one man had perished during their long wait"; "someone is said to have proclaimed" "Goodbye, Death Valley";
23 more days across the Mojave to Ranch San Francisco; about four months in all.
[NPS2] National Park Service, "Christmas on the Emigrant Trails: Christmas 1849 at Death Valley, California",
https://www.nps.gov/articles/000/christmas-on-the-emigrant-trails-christmas-1849-at-death-valley-california.htm:
the Briers (Rev. James W. Brier, Juliet, three sons); about 80 of about 100 wagons leave the Old Spanish Trail near
Enterprise, Utah, most turn back; the springs now called Travertine Spring at the mouth of Furnace Creek Canyon; the
education lecture Manly heard; living on oxen; "at least 13 emigrants" died on the detour; about four months.
[NPSW] National Park Service, "Mary Wade", https://www.nps.gov/people/mary-wade.htm: the Wades left after watching
Manly and Rogers go; followed the Amargosa to Salt Spring and Bitter Spring; found the tracks of Hunt's train to Cajon
Pass and reached Los Angeles; "the only party to escape Death Valley with both their oxen and their wagon".
[NPSB] National Park Service, "Sarah Dilley Bennett", https://www.nps.gov/people/sarah-dilley-bennett.htm: the
children's thirst; "another month to go"; the hickory-shirt carriers on Old Crump; Rancho San Francisquito.
[NPS3] Pauline Esteves (Timbisha Shoshone Tribal Chairperson, retired), preface to the Draft Secretarial Report to
Congress, on nps.gov: https://www.nps.gov/deva/learn/management/esteves_preface.htm ("This is our Homeland." "Our
people have always lived here.").
[USC] Timbisha Shoshone Homeland Act, Pub. L. 106-423, 1 Nov 2000, 114 Stat. 1875 (note to 16 U.S.C. 410aaa), sec. 2
findings: "The Tribe's ancestral homeland includes the area that now comprises Death Valley National Park"; the
Tribe has lived near Furnace Creek since 1936.
[WIKI] Wikipedia, "Death Valley '49ers" (background only): 26 days (citing Chalfant, *The Story of Inyo*, 1922);
Jayhawkers at Rancho San Francisco 4 Feb 1850 and reunions 1872-1918 (citing the Online Archive of California); one
death in the Bennett-Arcane party during the wait.
[WIKILC] Wikipedia, "Bennett-Arcane Long Camp" (background only): camp set up December 1849; one death during the
month of waiting; marker of 1949 ("Manley").
[DVNHA] Death Valley Natural History Association, "Lost '49ers", https://dvnha.org/?p=904: the Wades "the only ones
to find their way out of Death Valley with their wagons intact". Secondary, and the same page dates the gold
discovery to 1849 (it was 1848), so it is only ever a second outlet beside [NPSW].
[CALC] Our arithmetic: 24 Dec 1849 = Monday = DAY 0; 25 Dec = DAY 1; 6 Jan 1850 = DAY 13 (1 Feb minus 26 days);
21 Jan = DAY 28 (DAY 13 + 15); 1 Feb = DAY 39; 4 Feb = Monday = DAY 42; 7 Mar 1850 = Thursday = DAY 73 (checked
with `daystorescue.dashboard.date_for`); Manly aged 29 in late 1849 (73 on 6 April 1893); 1894 - 1850 = 44 years.
Narration lines with no tag are the narrator's framing or are flagged in the line as our reading, and make no
claim of fact.

Not read: LeRoy and Jean Johnson, *Escape from Death Valley* (1987) and their annotated Manly (2001); Richard
Lingenfelter, *Death Valley and the Amargosa* (1988); Juliet Brier's account (*San Francisco Call*, 25 Dec 1898);
Louis Nusbaumer's journal; Chalfant (1922); the OAC Jayhawker collection; the Santa Clarita Valley history page on
the Del Valle ranch (it refused our fetch). Johnson is the first thing to read if the orchestrator wants the
departure and return dates pinned down.

## Evidence plan (episode 9 rule: ~1 `card:` per chapter, real `map:` where geography matters)

Field names as in docs/style-painted.md. Quotes are from the Gutenberg text of [MAN] unless noted; **re-check each
against the 1894 scan before render.** All under 25 words.

| Ch | Line (approx.) | source | date | title | quote | kind | ref |
|---|---|---|---|---|---|---|---|
| 1 | "Today it's called Travertine Springs." | National Park Service | 2021 | The Lost '49ers | — (no quote: "CHRISTMAS EVE 1849 · TRAVERTINE SPRINGS" label) | Park history | nps.gov |
| 2 | "it seemed very strange" | William Lewis Manly | 1894 | Death Valley in '49 | "It seemed very strange to me to hear a solemn discourse on the benefits of early education" | Memoir | ch. X |
| 2b | "they had no right to that food" | William Lewis Manly | 1894 | Death Valley in '49 | "I did not approve of this for we had no title to this produce" | Memoir | ch. IX |
| 3 | "he'd come back if he lived" | William Lewis Manly | 1894 | Death Valley in '49 | "he knew one man well enough to know that he would come back if he lived" | Memoir (Bennett, as reported) | ch. X |
| 4 | "fifteen days would probably be impossible" | William Lewis Manly | 1894 | Death Valley in '49 | "to go over all these mountains and return within the limits of fifteen days ... would probably be impossible" | Memoir | ch. X |
| 4b | "The sources disagree" | (two readings of one source) | 1894 | — | — (two-row card: "LAST OF DEC OR 1 JAN" (reached the ranch) / "NEAR 1 FEB, 26 DAYS ON THE ROAD" (back at camp)) | Dates compared | [MAN] ch. X |
| 5 | "the boys would be fools if they ever came back" | William Lewis Manly | 1894 | Death Valley in '49 | "If those boys ever get out of this cussed hole, they are d----d fools if they ever come back" | Memoir (as reported) | ch. X |
| 6 | "the calendar was the least of his troubles" | William Lewis Manly | 1894 | Death Valley in '49 | "the accuracy of the calendar was among the least of our troubles" | Memoir | ch. X |
| 7 | "twenty-six days" | (two sources) | 1894 / 2021 | — | — (two-row card: "26 DAYS" [MAN] / "NEARLY A MONTH · 300+ MI" [NPS1]) | Reports compared | — |
| 8 | "The boys have come." | William Lewis Manly | 1894 | Death Valley in '49 | "The boys have come. The boys have come!" | Memoir | ch. X |
| 9 | "the only party to bring their wagon and their oxen out" | National Park Service | — | Mary Wade | "The Wades were the only party to escape Death Valley with both their oxen and their wagon." | Park biography | nps.gov |
| 11 | "Good bye Death Valley" | William Lewis Manly | 1894 | Death Valley in '49 | "Good bye Death Valley!" | Memoir | ch. XI |
| 11b | "the fourth of February" | William Lewis Manly | 1894 | Death Valley in '49 | "February 4th is the day of the annual meeting" | Memoir (appendix) | "The Jayhawkers" |
| 12 | "two dates" | William Lewis Manly | 1894 | Death Valley in '49 | "It was now the 7th day of March 1850, and this date ... will always remain an important one in memory." | Memoir | ch. XI |
| 13 | "Sarah Bennett's words to them are on screen." | William Lewis Manly | 1894 | Death Valley in '49 | "Good boys! O, you have saved us all! God bless you forever! Such boys should never die!" | Memoir (Sarah Bennett, as reported) | ch. X |
| 13b | "Congress recognized it" | U.S. Congress | 2000 | Timbisha Shoshone Homeland Act | "The Tribe's ancestral homeland includes the area that now comprises Death Valley National Park" | Statute (findings) | Pub. L. 106-423, sec. 2 |

Card notes: card 5 keeps Manly's printed dashes ("d----d"); if the orchestrator prefers, cut to "If those boys ever
get out of this cussed hole". No card quotes anything about Culverwell's body or about Native people from Manly.

Maps (`beat: map`; Natural Earth; no text top-left). Every point is approximate and labelled ABOUT where the place is
not a modern town; **[Verify] coordinates against a gazetteer before render.** No route lines are drawn for the
emigrants: the sources describe the routes in words, and historians argue over them.

1. Ch 1, "in what's now Utah" through "Travertine Springs" — where.
   ```yaml
   map:
     center: [36.3, -116.0]
     zoom_km: 900
     pins:
     - {at: [37.57, -113.72], label: "Enterprise, Utah", sub: "near the turn-off", kind: place}
     - {at: [36.45, -116.85], label: "Travertine Springs", sub: "24 Dec 1849"}
     - {at: [34.38, -118.53], label: "ABOUT HERE", sub: "Rancho San Francisco"}
   ```
2. Ch 7, "more than three hundred miles" — the round trip.
   ```yaml
   map:
     center: [35.3, -117.7]
     zoom_km: 450
     pins:
     - {at: [36.10, -116.85], label: "ABOUT HERE", sub: "the long camp"}
     - {at: [34.27, -118.46], label: "Mission San Fernando", kind: place}
     distance: "300+ MI ROUND TRIP (NPS)"
   ```
   The long camp's position is disputed (the 1949 marker [WIKILC] vs other sites); the pin is ABOUT and sits on the
   valley floor below the Panamints.

## Dashboard plan (survival dashboard, strict schema: docs/style-painted.md, "Survival dashboard")

Counter DAY with `day1: 1849-12-25` (DAY 1 = Tuesday 25 Dec; DAY 0, Christmas Eve, is said in narration only and
the panel is hidden through chapter 1). Three gauges: FOOD, WATER, HELP. No gauge for people or oxen counts (no
source gives a count of oxen by day). No source gives a quantity that maps to a level, so every level is
`{level, says, est: true}` except HELP's zero and its full mark, which are what the record says ("none"; "the boys
have come"). HELP is the decision point's gauge: it rises a little when the two men leave, drops when the fifteen
days pass, and fills at "The boys have come". Keys that rest on Manly's disputed dates carry `about: true`.

| Ch | At (narration) | Counter | FOOD | WATER | HELP | Source for the change |
|---|---|---|---|---|---|---|
| 0-1 | (cold open, ch 1) | hidden | - | - | - | `hide: true` |
| 2 | "Day one. Christmas Day" | DAY 1 · 25 DEC 1849 | `{0.3, "oxen, one at a time", est}` | `{0.6, "springs", est}` | `{0, "none"}` | [MAN][NPS2][NPS1] |
| 4 | "The camp collects all its money" | about DAY 13 · 6 JAN 1850 | `{0.2, "oxen only", est}` | (holds) | `{0.2, "two men walking west", est}` | [MAN][CALC] |
| 5 | "And fifteen days come and go" | about DAY 28 · 21 JAN 1850 | (holds) | (holds) | `{0.1, "deadline passed", est}` | [MAN][CALC] |
| 8 | "About day thirty-nine." | about DAY 39 · 1 FEB 1850 | (holds) | (holds) | (holds) | [MAN][CALC] |
| 8 | "The boys have come" | (holds) | `{0.5, "flour, beans, dried meat", est}` | (holds) | `{1, "the boys have come"}` | [MAN] |
| 11 | "Day forty-two. The fourth of February" | DAY 42 · 4 FEB 1850 | (holds) | `{0.3, "water holes, far apart", est}` | (holds) | [MAN][WIKI] |
| 12 | "Day seventy-three. The seventh of March" | DAY 73 · 7 MAR 1850 | `{0.9, "fed at the ranch", est}` | `{1, "a green valley", est}` | (holds) | [MAN] |
| 13 | "Here's what the record agrees on" | hidden | - | - | - | `hide: true`: the counter stops at DAY 73; the end plate brings it back gold |

Every `says` is under 40 characters (longest: "flour, beans, dried meat", 24). The block below was checked with
`daystorescue.dashboard.check(spec, strict=True)` on 2026-12-17: no problems; dates from `date_for` match the table.

```yaml
dashboard:
  strict: true
  counter: DAY
  day1: 1849-12-25
  gauges: [FOOD, WATER, HELP]
  keys:
  - {at: 0, hide: true, fact: "Cold open and chapter 1; DAY 0 is Monday 24 Dec 1849, first wagons at Travertine Springs [NPS1][NPS2]"}
  - at: "Day one. Christmas Day"
    day: 1
    levels:
      FOOD: {level: 0.3, says: "oxen, one at a time", est: true}
      WATER: {level: 0.6, says: "springs", est: true}
      HELP: {level: 0, says: "none"}
    fact: "25 Dec [CALC]; living on oxen [MAN][NPS2]; Travertine Springs [NPS1][NPS2]"
  - at: "The camp collects all its money"
    day: 13
    about: true
    levels:
      FOOD: {level: 0.2, says: "oxen only", est: true}
      HELP: {level: 0.2, says: "two men walking west", est: true}
    fact: "Manly and Rogers leave; date disputed: late Dec by Manly's New Year arrival, ~6 Jan by his return 'near February first' minus 26 days [MAN][CALC]: about"
  - at: "And fifteen days come and go"
    day: 28
    about: true
    levels:
      HELP: {level: 0.1, says: "deadline passed", est: true}
    fact: "Day 13 + 15 [CALC] on the about-date of departure; 15-day agreement [MAN]: about"
  - at: "About day thirty-nine."
    day: 39
    about: true
    fact: "Return 'pretty near February first' [MAN]; 26 days on the road [MAN]: about"
  - at: "The boys have come"
    levels:
      FOOD: {level: 0.5, says: "flour, beans, dried meat", est: true}
      HELP: {level: 1, says: "the boys have come"}
    fact: "Mule load of flour, beans, dried meat [MAN]; 'The boys have come' [MAN]"
  - at: "Day forty-two. The fourth of February"
    day: 42
    levels:
      WATER: {level: 0.3, says: "water holes, far apart", est: true}
    fact: "4 Feb 1850 [CALC]; Jayhawkers reach the rancho 4 Feb [MAN][WIKI]; families left camp 'fore part of February' [MAN]; long distances between water holes [MAN]"
  - at: "Day seventy-three. The seventh of March"
    day: 73
    levels:
      FOOD: {level: 0.9, says: "fed at the ranch", est: true}
      WATER: {level: 1, says: "a green valley", est: true}
    fact: "7 Mar 1850 [MAN][CALC]; ranch hospitality [MAN]"
  - {at: "Here's what the record agrees on", hide: true, fact: "The counter stops at DAY 73; the end plate brings it back gold"}
```

## Fact check

Every number, date and name in the narration, with its sources. "Conflict" rows say what was chosen and why. Rows
marked CUT were researched and left out. "Thin" = rests on [MAN] alone; each is attributed in the line or is
Manly's account of his own trip, and is listed again in Notes.

| Claim in narration | Source | Notes |
|---|---|---|
| Winter 1849; two young men walk out of a desert camp for help | [MAN] ch. X; [NPS1] | |
| Promise to be back in fifteen days | [MAN] "fifteen days which had been agreed upon between us"; "no way of getting back in fifteen days as we had agreed upon" | Bennett's own estimate was "not more than ten days" [MAN]; voiced in ch 3. Thin (Manly only), but it is the premise; NPS says "some expected a speedy return" [NPS1]. |
| Four small children in camp | [MAN] Bennett's George, Melissa, Martha + Arcane's Charles; "youngest ... not more than two years old" | The Wade children are not counted in "four" (camped apart). |
| Fifteen days pass, nobody comes; most leave, two families stay | [MAN]; [NPS1] "Two families with children had patiently remained" | |
| Fall 1849, a train bound for the gold fields on the Old Spanish Trail in present-day Utah | [NPS2] near Enterprise, Utah; [NPS1] | **Conflict, not voiced:** [NPS2] dates the turn-off 9 Oct 1849; Manly dates his own departure from the trail 4 Nov 1849 [MAN]. Narration says "Fall" and later quotes Manly's 4 November as his date. |
| A short cut west; most wagons take it; most of those turn back | [NPS2] about 80 of ~100 wagons, most soon turn back; [NPS1] 107 wagons started | |
| More than twenty wagons push on | [NPS1] "more than 20 continued past the canyon" | |
| Manly, 29, a hunter, scouting; wrote the book 44 years later | [MAN] (73 on 6 Apr 1893 -> born 1820; Bennett knew him "as a hunter for many years"); [CALC] | |
| Christmas Eve, first wagons at a spring at a canyon mouth, now Travertine Springs | [NPS1] "On Christmas Eve 1849 some arrived at Travertine Springs"; [NPS2] Travertine Spring at the mouth of Furnace Creek Canyon | [NPS2] has the Briers arriving at about 3 a.m. Christmas morning: consistent with "first wagons" on the Eve. |
| Day one, Christmas Day; Manly finds Rev. James Brier lecturing his sons on education | [MAN] "this was Christmas day ... Rev. J.W. Brier ... delivering a lecture to his boys on education"; [NPS2] | **Conflict, not voiced:** two sons [MAN] vs three [NPS2]; narration says "his sons". |
| "Seemed very strange", starvation staring them in the face | [MAN] | Card 2. |
| Some living on oxen alone | [MAN] "some had been reduced to the last alternative of subsisting on the oxen alone"; [NPS2] the Briers' ox | |
| Valley the homeland of the Timbisha Shoshone, and still is | [USC] sec. 2(1)-(2); [NPS3] | |
| Clay bowl on a rock face catching seeping water; Manly drank | [MAN] ch. X ("Here the Indians had made a clay bowl ...") | Thin; it is Manly's own night. Narration says "the people who lived here", not Manly's word. Same paragraph's fear of attack CUT. |
| Squashes found and taken; Manly: no right to them | [MAN] ch. IX "a pile of squashes probably raised upon the place"; "we had no title to this produce" | Thin; attributed. His warning about revenge in the same passage CUT (respect line). |
| Families cross the valley floor toward the Panamints | [MAN]; [NPS1] "struggled across the salt flats" | |
| Bennetts with three children; Arcane, wife, son | [MAN] | |
| Up a canyon into the Panamints; it closes in a rock wall; turn back | [MAN] "a wall of high, steep rock"; [NPS1] Warm Springs Canyon, "unable to do so" | Canyon name not narrated (NPS names it; Manly doesn't). |
| One of Bennett's oxen lies down and can't get up | [MAN] | Thin. (It was killed and shared; Arcane's ox also failed and recovered: not narrated.) |
| Meeting at the spring; questions of how long oxen and people can last | [MAN] | Thin. |
| Bennett's proposal: two young men on foot, rest wait at the spring; "not more than ten days" | [MAN] | Thin; attributed ("He thinks"). |
| Nobody volunteers; Bennett names Manly, "would come back if he lived"; Rogers, big, strong, from Tennessee | [MAN] | Thin; card 3. |
| Seven-eighths of an ox in two knapsacks; spoonfuls of rice; tea | [MAN] | Thin (his own pack). |
| Money: Arcane about $30, others add | [MAN] | Thin. |
| Deadline fifteen days | [MAN] | See row 2. |
| Bennetts and Arcanes last to say goodbye; Sarah asks God to bring food to her starving children | [MAN] | Thin; attributed by context. |
| When they left: late Dec (Manly's New Year arrival) vs ~6 Jan (26 days back from "near February first") | [MAN] ch. X both passages; [WIKI]; [CALC] | **Conflict, voiced in ch 4, 6, 13.** Panel `about: true`. |
| Who stayed: Bennetts and 3; Arcanes and son; youngest about two; two Earhart brothers and a grown son; Culverwell, old seafaring man; eleven adults | [MAN] "eleven grown people in all" | Thin; it is the only roll. "And some others I cannot recall" [MAN]: narration says "Eleven adults in all" as he counts them. |
| Wades camped apart with their children | [MAN] "a Mr. Wade, his wife and three children who did not mingle"; [NPSW] | Child count not narrated (3 [MAN]; [NPSW] wording unclear). |
| Summit view west: range after range, snow north; fifteen days probably impossible | [MAN] | Card 4. |
| Decision setting: canyon a dead end; oxen eaten one at a time; children can't walk; a spring | [MAN]; [NPS1]; [NPSB] | "every ox they eat is one less to carry them out": our framing of [MAN]'s "we can live as long as the oxen do". |
| Wades left soon after the two men | [NPSW] "After watching Manly and Rogers leave ... the Wades decided to try to relocate the Old Spanish Trail"; [MAN] | |
| Others within a week; last party about two weeks before the return; Culverwell with them | [MAN] "Some did not stay more than a week"; "the last some two weeks before"; "Capt. Culverwell went with the last party" | Thin (as told to Manly by the camp). |
| Bennetts and Arcanes stayed | [MAN]; [NPS1] | |
| "Fools if they ever came back" | [MAN] (one of those who left, as reported by the camp) | Card 5. |
| Salt stream "as salt as brine" | [MAN] | Thin. |
| Jayhawkers' trail; holes dug for water, none found | [MAN] | Thin. |
| Ice on rocks saved their lives | [MAN] "the little sheets of ice which saved our lives" | Thin; attributed. |
| Knee gives out; slower; "a blessing"; otherwise on to the coast | [MAN] | Thin; attributed. |
| Over a ridge, grass and hundreds of cattle | [MAN] "many hundreds if not thousands" | |
| Manly shoots a yearling steer and they eat | [MAN] | Thin (his own trip). |
| New Year's Day; calendar least of troubles; hard to fit; sources disagree | [MAN]; [WIKI]; [CALC] | **Conflict, voiced.** |
| Back with three horses and a one-eyed mule; flour, beans, dried meat | [NPS1] horses, one-eyed mule; [MAN] flour, beans, dried meat | |
| One horse ridden to death; two left behind | [NPS1]; [MAN] "loss of the horses in returning" | |
| Mule "like a cat" | [MAN] "clambered over the rocks like a cat" | |
| Manly reckoned 24 days or more; feared the camp would "take a notion to move on, which would be fatal" | [MAN] "twenty four or thirty days at best" | Thin; attributed. |
| 26 days on the road (Manly); nearly a month, 300+ miles (NPS) | [MAN]; [NPS1]; [WIKI] 26 days (Chalfant 1922) | Both voiced. Other distances: "more than 250 miles" [WIKILC], not voiced. |
| About day 39, near 1 Feb | [MAN] "pretty near February first"; [CALC] | about. |
| Culverwell found dead a few miles from camp; alone, canteen empty | [MAN] "seven or eight miles along the road"; "Here is Capt. Culverwell, dead"; canteen "empty" | Said once, plainly; Manly's description of the body CUT. "A few miles": Manly's 7-8 miles were along the road from their last camp, not necessarily from the wagons; framed loosely. |
| NPS counts one death during the wait | [NPS1] "Only one man had perished during their long wait"; [WIKILC] | That this one man is Culverwell is our inference from [MAN]; the narration places the lines side by side and does not assert it until ch 13 ("a man who left and came back"), which rests on [MAN] + [NPS1]. |
| Seven wagons left, four seen, covers off, no oxen | [MAN] | Thin. |
| A hundred yards out, one shot; man from under a wagon; "The boys have come" | [MAN] | Thin, but it is the book's central scene. Manly's stated reason for the shot is CUT (slur). |
| Bennetts and Arcane run out | [MAN] "Mr. Bennett and wife and Mr. Arcane" | |
| Bennett: "I know you have found some place, for you have a mule" | [MAN] | Thin; attributed. |
| Camp had about given up a week before | [MAN] "They said they had about given up our coming back a week before" | Thin. |
| Wagon covers cut into harness/packs; feather beds emptied | [MAN] | Thin. |
| Bennett: none of them would have lived alone | [MAN] | Attributed as Bennett's view. |
| Martha very sick, expected to die; recovered | [MAN] | Thin. |
| Culverwell could not keep up, turned back, died | [MAN] | |
| Wades south, found an earlier train's tracks, reached Los Angeles; only party out with wagon and oxen | [NPSW]; [DVNHA] | Two outlets. "South": [NPSW] Amargosa, Salt Spring, Bitter Spring, Cajon Pass. Earlier train = Hunt's [NPSW]. |
| Analysis: B worked for the Wades, not Culverwell; other walkers not followed by our sources; A cost a month and they lived | our reading of [MAN][NPSW][NPS1] | Labelled. |
| About 250 miles to anywhere they could live; no wagons | [MAN] "it must be 250 miles yet"; "You will have to walk" | |
| Old Crump; two hickory shirts sewn into pockets | [MAN]; [NPSB] | |
| Two youngest in pockets; George and Melissa on top with a strap | [MAN] | |
| Sarah Bennett and Mrs. Arcane ride oxen | [MAN] (Mrs. Arcane on "Old Brigham") | |
| Sarah asks if anything left out; nearly a month to good ground | [MAN] "nearly or quite a month before they could reach a fertile spot"; [NPSB] "another month to go" | |
| Fore part of February; Rogers leads, Arcane with Old Crump | [MAN] | |
| On the Panamint ridge; hats off; "Good bye Death Valley" | [MAN] ch. XI; [NPS1] "someone is said to have proclaimed" | **Conflict voiced** (who said it). The name's origin is said as Manly's and the NPS's account. |
| Day 42, 4 Feb: Jayhawkers reach a ranch and are fed; reunions every 4 Feb for decades | [MAN] ch. XIII "This was on the fourth day of February, 1850"; appendix "February 4th is the day of the annual meeting"; [WIKI] 1872-1918 | **Verified** in the primary text; Manly relays the Jayhawkers' account. Years not narrated. [NPS2]: the Briers (Jayhawker-adjacent) reached a rancho 12 Feb: not voiced. |
| Mojave: 23 more days (NPS) | [NPS1] | |
| Women with staffs; Old Crump still carries the children | [MAN] ch. XI | |
| Day 73, 7 Mar 1850 | [MAN] "It was now the 7th day of March 1850"; [CALC] | |
| Down a green valley to a ranch house on the Rancho San Francisco | [MAN] "a hundred yards from the house"; San Francisquito; [NPS1] "Ranch San Francisco" | The Del Valle family name (story bank) not narrated: [Verify] (page refused fetch). |
| Every Bennett and Arcane who waited walked in alive | [MAN]; [NPS1]; [NPSB] (Sarah lived to 1857; children named later) | |
| Ranch people fed them, refused payment; never forgot it | [MAN] ch. XI "they shook their heads and utterly refused ... none of us ever forgot it" | Thin; attributed. |
| Manly's two dates: 4 Nov and 7 Mar | [MAN] ch. XI | Card 12. |
| A short cut that cost four months | [MAN] "four long months"; [NPS1][NPS2] about four months | |
| At least thirteen dead on the whole detour | [NPS2] "at least 13 emigrants"; [MAN] "seeing thirteen of our comrades lie down never to rise again" | |
| One death at the spring, a man who left and came back | [NPS1] + [MAN] | Inference, see above. |
| Three dates not settled; Manly wrote 44 years later | [MAN]; [CALC] | |
| Our reading: water, children who couldn't walk, Bennett's trust in Manly | [MAN]; [NPSB] | Labelled. |
| Martha nearly died; a week from leaving | [MAN] | |
| Wades walked and lived | [NPSW] | |
| 2000: Congress recognized the area as part of the Timbisha Shoshone homeland | [USC] Pub. L. 106-423 sec. 2(1) | Card 13b. |
| Sarah Bennett: "Good boys! O, you have saved us all! ..." | [MAN] | Card 13. |
| Native people shot the emigrants' oxen; Manly's fears of attack; his slurs | [MAN] | CUT: Manly's framing, one source, and off the respect line. |
| Fish's body and other deaths on Manly's walk; Doty's camp; "the discouraged ones who gave us their names" | [MAN] | CUT: more deaths, one source, not needed. |
| Telescope Peak, "11,000 feet" | [MAN] | CUT: not needed (and the modern height is 11,049 ft). |
| The Briers' and Jayhawkers' own crossings; Juliet Brier | [NPS2] | CUT except the Christmas scene and the 4 Feb date. |

## Shorts candidates (by line; each 20-40 s, vertical, the dashboard visible; parent ep14, so strict)

Dates in the gap after 10 Feb 2027. publish/queue.yaml holds Shorts to 28 Jan (ep10 and ep11 on 13-14, 18-19, 23-24
and 28-29 Jan); ep12's planned Shorts take 10-12, 15-17, 20-22 and 25-27 Jan and ep13's 30 Jan - 10 Feb (their
scripts). Every other day from 11 Feb leaves the alternate days for episode 15. Timestamps are the 150 wpm estimates
above; re-cut from the real voice. Titles to run through title.py before posting.

1. **short-ep14-choice** (the A/B): ch 5 from "Back at the spring, here's where they are." through "B: pack the oxen,
   and walk out now." End on "Comment A or B." (~4:54-5:30). Hook: "The fifteen days are up. Wait, or walk?" Title:
   "Death Valley, 1849: Wait or Walk Out?" Post 11 Feb. (Experiment 17: an A/B Short ends on "Comment A or B", so it
   keeps the note, not the pointer.)
2. **short-ep14-boys** (the return): ch 8 from "They left seven wagons." through "The boys have come." (~8:15-8:35).
   Hook: "Four wagons, no oxen, no movement. One shot." Post 13 Feb.
3. **short-ep14-crump** (Old Crump): ch 10 from "Bennett has an old, steady ox called Old Crump." through "hold on to a
   strap." (~10:05-10:30). Hook: "Two hickory shirts, one ox, four kids." Post 15 Feb.
4. **short-ep14-deadline** (the promise): ch 4 "They agree on a deadline. Fifteen days." plus ch 4's last two lines
   ("The next morning, from the top of the range ..." through "would probably be impossible.") (~3:50-4:54, cut to
   ~30 s). Hook: "They promised fifteen days. On day one, they knew." Post 17 Feb.
5. **short-ep14-dates** (sources disagree): ch 6 "Manly thought it was New Year's Day." through "The sources disagree."
   with the ch 4 two-row card (~7:05-7:18 plus card). Hook: "He wrote the book. His dates don't fit." Post 19 Feb.
6. **short-ep14-goodbye** (the name): ch 11 from "Up on the ridge of the Panamints" through "that's where the name comes
   from." (~10:47-11:05). Hook: "How Death Valley got its name, from the man who was there." Post 21 Feb. Spare if a
   slot is taken.

## Notes

- **Rewrite before voicing (full-script audit, 24 Dec 2026; brand/voice.md check 3):** six "Here's..." signposts, the
  same three as episodes 10-13; "Manly wrote/writes" and similar about 15 times (use a map, card or on-screen quote
  for some, keep the source tags); the date dispute interrupts the story in sections 4 and 6 (tell it once, near the
  end); the cold open's last line only announces the story (end on "Two families don't."); section 13 repeats what
  sections 9 and 12 already told. Facts and sources do not change.

- Spend for this file: $0. No Composio, no GetAnyAPI, no paid scrapes, no ElevenLabs, no image calls. Manly from
  Project Gutenberg (free); NPS, govinfo and Wikipedia via the session's fetch and search tools (no cost). The
  saturation re-check is still to run before voicing (see above).
- Decision point (once): ch 5, the fifteen days are up: wait at the wagons, or walk out. Presented with both
  outcomes on the record: the Wades walked and lived (they had left early, right after the two men, which ch 5 says),
  Culverwell walked with the last party and died, the Bennetts and Arcanes waited and lived. It sits in ch 5, not
  ch 4, because chapter 4 has to establish who stayed before the choice means anything; the question lands at ~5:18.
  Honest complication voiced: most people's departures were before or around the deadline, not on it, and the
  deadline's own date rests on Manly's disputed chronology.
- Original analysis (each labelled as ours): walking means unknown water holes (ch 5); B worked for the Wades and not
  for Culverwell, and our sources don't follow the other walkers (ch 9); the four-part reading of why they stayed,
  including "waiting wasn't safe" and "walking wasn't certain death" (ch 13); the date dispute worked out from
  Manly's own numbers (ch 4, 6, 13).
- Thin lines resting on Manly alone (each attributed or his own trip; the orchestrator may cut any): the ox lying
  down; the meeting's questions; Bennett's ten days and his choice of Manly; the packs and the money; the farewell;
  the roll of who stayed; the salt stream; the dug holes; the ice; the knee; the steer; 24 days or more and the fear
  of the camp moving; the seven wagons and four; the shot and "The boys have come"; the mule line; the week before;
  the cut covers and feather beds; Bennett's "none would have lived"; Martha's illness; the ranch's refused payment.
  Johnson's annotated edition (2001) is the place to check them.
- Respect line: the Timbisha Shoshone are named once as the people whose homeland it is and remains, with two
  things from Manly that show people who lived there and knew the land (the clay bowl; the squashes the emigrants
  took). No line or card frames them as dangerous. Manly's slurs, his fears of attack and his reason for the signal
  shot are never used. Image prompts: no painted likeness of any Native person; if shown at all, wide and far off.
- Name clash: "Death Valley Germans" (1996) dominates English search; the thumbnail carries 1849, the description
  should open with "Death Valley, 1849-50: the Lost '49ers" and the tags carry "Lost 49ers", "Death Valley 1849",
  "William Lewis Manly", "Bennett Arcane".
- Checks run 2026-12-17: `daystorescue.dashboard.check(spec, strict=True)` on the dashboard block: no problems;
  `daystorescue.endplate.check` on the end plate block: no problems (`ask: true`, "subscribe" in the line).
- Packaging (title.py output, 2026-12-17, thumbnail "73 DAYS · 1849" unless noted):

      "Why Did 2 Families Stay in Death Valley?"    40 chars  100/100
        ok  40 characters, inside the 60-character desktop cut
        ok  carries a concrete figure (2)
        ok  open question in the title
        ok  thumbnail and title carry different words
      "2 Families Stayed in Death Valley. Why?"     39 chars  100/100  (same four ok lines)
      "Why Did 2 Men Walk Back to Death Valley?"    40 chars  100/100  (same four ok lines)
      Also run: the kept title with "1849 · DAY 73" 100/100; "Death Valley 1849: Stay or Walk Out?" 36 chars 98/100
      (thumbnail repeats 1849); "Why Did 2 Families Stay? Death Valley 1849" 42 chars 80/100 (outside the mobile
      cut; repeats 1849); "Why Walk Back Into Death Valley?" 32 chars 98/100 (no number); "Wait 15 Days in Death
      Valley, or Walk?" 38 chars 98/100 (thumbnail repeats "days").
