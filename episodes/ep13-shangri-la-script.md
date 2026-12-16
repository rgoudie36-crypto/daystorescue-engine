# Episode 13 — "Why Did 3 Survivors Leave the Wreck?" (working title)

Status: FINAL 16 Dec 2026 (saturation re-checked before voicing and passed; see "Saturation check"). Painted documentary style with evidence
frames (docs/style-painted.md, "Evidence frames") and the strict survival dashboard. Target publish
2027-01-03T17:00Z (docs/decisions.md, 16 Dec 2026). Word count and timings at the foot of this header.
Logline: Dutch New Guinea, May 1945. A sightseeing flight over a hidden valley hits a mountain. Three of the
twenty-four aboard live. On the first day they must choose: stay with the wreck, where any search will start, or
climb down the mountain to a clearing one of them glimpsed from the broken tail. They go down. Forty-six days later,
with help from the people of the valley and from paratroopers who jumped in blind, a glider sitting on the valley
floor is hooked into the air by a plane that never lands.

Why this story (decision of 16 Dec 2026, docs/decisions.md):
- It passed the orchestrator's saturation check on 16 Dec, and the production re-check before voicing the same day
  (see "Saturation check" below).
- It has a clean, documented decision on day one: stay at the wreck, or go down to the clearing McCollom saw from
  the tail [HAS][MUS][WATM]. That is the decision point.
- The three who began the ordeal all lived. Third plane-crash premise after ep03 and ep05: the episode leans on what
  those two didn't have, the people who lived in the valley and the glider snatch (chapters 7, 10 and 11 are about
  a third of the runtime).
- Sources: Margaret Hastings's own account, "Shangri-La Diary", written with Inez Robb and serialized by INS in
  July-August 1945 (read in the Detroit Evening Times, Library of Congress Chronicling America) [HAS]; Associated
  Press dispatches by Ralph Morton and others, June-July 1945, in the Washington Evening Star and the Wilmington
  Morning Star [AP1]-[AP10]; two United Press stories of 1-3 July 1945 [UP1][UP2]; a Bradley Field base paper [BRAD];
  the Detroit Evening Times on the tow-plane crew [GELL]; the National Museum of the Pacific War [MUS]; Pacific
  Wrecks [PW]; HistoryNet [HN]; others as listed under Sources.
  Sourcing rule for this episode: every [AP*] tag is the Associated Press and together they count as ONE outlet;
  [UP1] and [UP2] are one outlet. Hastings's account [HAS] is a primary source but one person's memory written two
  months later: where it stands alone, the narration attributes it ("Hastings writes", "by Hastings's count") and
  the line is listed under "Thin lines" in the Notes. Every other narrated fact rests on at least two outlets,
  apart from [CALC] lines, lines framed as our reading, the attributed present-day guidance [AIM], and figures voiced
  as one side of a stated disagreement.

Title candidates (run through `.claude/skills/yt-package/title.py`, 2026-12-16; output in "Notes"):
- KEEP: "Why Did 3 Survivors Leave the Wreck?" + thumbnail "46 DAYS LOST" (36 chars, 100/100, inside the mobile
  cut). The object is the wreck; the question is the decision point, answered at ~4:35. "Shangri-La", "1945" and
  "glider" go in the description and tags.
- "Why Send a Glider for 3 Crash Survivors?" + "46 DAYS LOST" (40 chars, 100/100). Leans on the glider, the part
  that separates this from ep03 and ep05. Second, because its answer comes at the end, not the middle.
- "How Did a Glider Get 3 Survivors Out?" + "46 DAYS LOST" (37 chars, 100/100). Fallback.
Thumbnail: "46 DAYS LOST" (count plus one word, experiment 9 style, the 46 in yellow; repeats no title word). Changed
from 47 at production (16 Dec) so the thumbnail agrees with the panel's final counter (DAY 46 · 28 JUN 1945) and with
the narration ("Forty-six days later", "That was day forty-six"). 47 is the count most sources give (13 May to 28
June counted inclusive [HAS][UP1][MUS]); chapter 12 explains the difference. Image: a glider seen from above and behind, lifting off a green valley floor
at the end of a taut line toward a transport plane climbing away, mountain walls on both sides, low cloud. No
markings, no stars or numbers on either aircraft, no people's faces; small figures at the field edge, from behind,
not identifiable.

Story: On Sunday 13 May 1945 a C-47 left the base at Sentani, near Hollandia, with 24 aboard for a flight over a
remote valley the servicemen called Shangri-La; it struck a mountainside [HAS][PW][MUS][UP2]. Three survived: WAC
Cpl. Margaret Hastings, Lt. John S. McCollom and Sgt. Kenneth Decker [HAS][AP10][MUS]. They climbed down to a
clearing, were seen from the air, were fed and helped by the people of the valley, and were reached by two Filipino-
American Army medics and then by a team under C. Earl Walter Jr. [HAS][MUS][AP1]. They walked down to the main
valley in mid-June, and on Thursday 28 June a glider landed on the valley floor and was snatched off it by a C-47
[HAS][UP1][GELL][PW][MUS].

Names: Margaret Hastings, John McCollom and Kenneth Decker as every source gives them (one AP story gives
McCollom's middle initial as "B." [AP1][AP9]; the July AP story [AP10] and the museum have "S."; not narrated). The
medics: S/Sgt. Benjamin (Ben, "Doc") Bulatao and Cpl. Camilo Ramirez [HAS][MUS][AP8] ("Rammy" in [HAS]). The team
leader is C. Earl Walter Jr. [MUS][BU]; most 1945 reports spell him "Walters" and call him a captain (Cecil E.
Walters in [HAS]) [AP2][AP9][UP2]; the museum calls him a lieutenant [MUS]. The narration says "Earl Walter" and
voices the spelling. The tow pilot, Maj. William J. Samuels [UP1][AP6]. "Pete" is the survivors' nickname for the
older man who first shook McCollom's hand [HAS][AP10]; his own name is not in any source we read, and the narration
says so. The glider pilot's name is not narrated (OCR "Lt. Henry F. Paver" in [HAS]; "Lt. Henry Palmer" in [HN]:
[Verify]). The people of the valley: present-day accounts place the crash in the area of the Yali and Dani peoples
[WIKI][HN]; which group met the survivors at the clearing is not settled by our sources, and the narration says so
rather than choosing.

Day counting: the counter shows days since the crash. Sunday 13 May 1945 is DAY 0, said in narration only; the panel
starts at DAY 1, Monday 14 May (`day1: 1945-05-14`), as episodes 9-12 did. Then DAY 2 = Tue 15 May (they go down),
DAY 3 = Wed 16 May (the clearing; seen; the valley men come), DAY 4 = Thu 17 May (radio drop), DAY 6 = Sat 19 May
(medics, per [HAS]), DAY 7 = Sun 20 May (Walter's team jumps), DAY 12 = Fri 25 May (Walter arrives), DAY 33 = Fri 15
June (they leave the clearing), DAY 36 = Mon 18 June (in the valley camp, per [UP2]; `about: true`), DAY 46 = Thu
28 June (the glider) [CALC]. Keys that rest on one dated source, or on a date the sources split over, carry
`about: true` (DAY 6, DAY 36). "Forty-seven days" [HAS][UP1][MUS] is 13 May to 28 June counted inclusive; [AP7]'s
"46 days" is the panel's count; [AP8] says "48-day stay". Chapter 12 explains.

Editorial lines (brief of 16 Dec 2026):
- Twenty-one deaths are said once, plainly, in chapter 2, with the count; the dead are not described, named or
  shown, and no later line restates the number (the burial party, the crosses and the 1959 group burial are CUT
  from narration for that reason; fact check).
- Burns are said once (ch 2). Gangrene is said once (ch 7), in Hastings's word. Never shown: no legs, wounds,
  dressings or the wound-cleaning in ch 8, which is told, not painted.
- The people of the valley are shown with respect: never as cannibals, savages or a threat; no painted likeness of
  any identifiable real person (wide frames, small figures, from behind or far off; no faces; no close-ups of
  dress or bodies). They are given agency where the sources say so: they came to the clearing, offered food, sold
  pigs and goods for shells on their own terms, refused what they didn't want, carried packs and saw the
  survivors off. Hastings's 1945 text and the wire copy use slurs and cannibal jokes; none is quoted, paraphrased or
  hinted at; chapter 7 says plainly that we won't repeat those words. Cann's 1945 claims of fighting in the valley
  ([AP8]) are not used.
- No recognisable face of any real person in any image prompt (survivors, medics, aircrew, valley people). No text,
  insignia, tail numbers or logos in images.
- No feelings beyond what is on record. Hastings's own words appear only as attributed quotes, mostly on cards.
- "Sources disagree" is voiced where the record splits: where they were when first seen (ch 4/6), the medics' date
  (ch 8), Walter's name and drop distance (ch 9), the trek distance and arrival date (ch 10), which two men rode out
  with the survivors (ch 11), and in chapter 12 the total days, the day they were seen, the number aboard and the
  "first outsiders" claim.
- Experiment 16: episode 13 is in the NO-ASK arm. No subscribe line anywhere in the narration. The end plate has
  `ask: false`; the card names episode 14, Death Valley (chosen 16 Dec).
- Narration word count (lines starting `> `, citation tags removed): 2,003 words; about 13:21 at 150 wpm, 13:28 with
  the 7 s decision pause. The cold open runs about 48 s and states the stakes (the crash, three alive, the choice,
  the glider) by 0:30. The decision question is at ~3:38; the reveal at ~4:35.
- Chapters (for the description; `chapter:` on the first shot of each section when the YAML is built): 0:00 Cold
  open · 0:48 A Sunday flight · 1:47 The tail · 2:41 The ridge · 3:01 Stay or go · 5:00 The stream · 5:26 Seen ·
  6:00 The people of the valley · 7:46 Two medics · 8:23 Forty-five miles · 8:58 Down to the valley · 10:13 The
  hook · 11:42 Forty-six days, or forty-seven. Times are at 150 wpm plus the pause; they move with the real voice.

---

## Saturation check (2026-12-16, production re-check before voicing; GetAnyAPI YouTube search via Composio)

Method as the episode 12 re-check: the names in English, generic English phrasings that avoid the names, and the same
idea in Spanish, Portuguese and Russian. Rule (decisions of 15 Dec): FAIL if more than 5 story videos over 100k, OR
any faceless version uploaded in the last 60 days with over 10k views, non-English included. Counts are a lower bound
(about 20 results per query). Searches (16, of which 14 returned results; two were sent in a call that timed out
and were re-sent): "Gremlin Special", "Shangri-La New Guinea 1945", "Margaret Hastings", "Lost in Shangri-La glider
rescue"; generic English "WW2 plane crash survivors hidden valley jungle rescued by glider", "1945 plane crash 3
survivors jungle tribe rescue", "plane crashed into a lost valley only 3 survived"; Spanish "Shangri-La Nueva Guinea
1945 accidente avión sobrevivientes planeador", "accidente de avión 1945 valle oculto Nueva Guinea tres
sobrevivientes"; Portuguese "Shangri-La Nova Guiné 1945 queda de avião sobreviventes planador", "acidente de avião
1945 vale escondido Nova Guiné três sobreviventes"; Russian "Шангри-Ла 1945 Новая Гвинея планер" (no results),
"Шангри-Ла 1945 Новая Гвинея", "крушение самолета Новая Гвинея 1945 трое выживших". No YOUTUBE_* tools used.

| | Result |
|---|---|
| Story videos over 100k | **1**: The History Guy, "1945 New Guinea Rescue", 420k, 9 y (presenter-led, English). Nothing else about the story reaches 100k in any language searched |
| Other story-related videos over 5k (any age) | Mitchell Zuckoff talk on "Lost in Shangri-La" 65k, 15 y; PeriscopeFilm, "Rescue from Shangri-La" (the 1945 Army film) 36.7k, 7 y; Basgin 8.3k, 4 y; Shadows of War 7.0k, 1 y; a Boston University talk 6.7k; Nuclear Vault 5.2k; travelfilmarchive 5.0k (archival) |
| Faceless versions, last 60 days | **About 15, all under 500**: АТЛАС ИСТОРИИ НА НОЧЬ 468 (1 mo, Russian channel, English title), obscura ledger 317 (1 mo), Da non credere 246 (2 wk), Pilgrim's Chronicles 229 (1 mo), Road to WW2 181 (3 wk), LO QUE LA SELVA SE LLEVÓ 145 (1 mo, Spanish), Lost Coordinates 106 (2 mo), How They Live 41 (1 mo, shown in Spanish and Russian search), Against The Ending 40 (3 wk), Beyond Human Limits 40 (2 wk), several more under 20 |
| Non-English | Spanish: one faceless story video in 60 days (145 views). Portuguese: no story video found under either phrasing. Russian: one Russian channel (468, English title) plus English uploads under translated titles |
| Closest threat | None inside the window over 500 views |

Verdict: **passes.** Story videos over 100k: 1, under the limit of 5. No faceless version in 60 days reached 10k in
any of the four languages; the largest is 468. Risk to note: about ten small faceless uploads in the last two months,
so the story is being found; none uses our decision point (stay with the wreck or go) in its title.

---

## 0. Cold open (0:00–0:48)

> Sunday, the thirteenth of May, nineteen forty-five. A transport plane flies into a hidden valley in the mountains of Dutch New Guinea, and doesn't fly out. [HAS][AP1][PW]
>
> Three of the people aboard are alive. [HAS][AP1][MUS]
>
> There's no airstrip in that valley. Nothing that comes in by air can land there. [AP2][HAS][UP1]
>
> Before anyone even knows they're alive, the three of them have to choose. Stay with the wreck, or walk away from it. [HAS][MUS]
>
> Forty-six days later, they leave the valley in a glider, pulled off the ground by a plane that never touches it. [HAS][UP1][HN][CALC]
>
> This is the story of that first choice, of the people of the valley who met them, and of how you get three people out of a place nothing can land.

## 1. A Sunday flight — DAY 0 (0:48–1:47)

> May, nineteen forty-five. Hollandia, on the north coast of Dutch New Guinea, is a big American base. [AP1][UP1][PW]
>
> South of it, behind the mountains, pilots have been flying over a long valley. Farmed, green, full of people. The servicemen call it Shangri-La. [HAS][MUS][HN]
>
> On Sunday afternoon, the thirteenth of May, a C-47 transport takes off from the base with twenty-four people aboard. Eight of them are women of the Women's Army Corps. [HAS][MUS][PW]
>
> On paper it's a training flight. To the people aboard, it's a chance to see the valley. [PW][HAS][AP3]
>
> Margaret Hastings is a corporal in the WAC. She keeps a diary. [HAS][BU]
>
> John McCollom is a lieutenant. Kenneth Decker is a sergeant. [HAS][AP1][AP10]
>
> About an hour out, the plane is over the valley, flying low, with mountains on both sides. [HAS][MUS]
>
> And it flies into the side of a mountain. [HAS][AP1][BRAD]
>
> On this channel, that afternoon is day zero. The clock starts.

## 2. The tail — DAY 0 (1:47–2:41)

> The plane burns. The tail breaks away from it, and that's the way out. Hastings and McCollom climb out through the back. [HAS][AP1]
>
> McCollom goes back and pulls two more women from the wreck. Decker comes around the plane with a head wound. [HAS][PW][HN]
>
> Five people came out of that plane alive. Within a day, there were three. [HAS][PW][AP7]
>
> Twenty-one of the twenty-four people aboard died. We'll say that once. [HAS][MUS][NZH]
>
> The three who are left: Hastings and Decker are burned, and Decker's right arm is badly hurt. McCollom is almost unhurt. [HAS][HN][UP2]
>
> From the tail they salvage what they can. Two yellow tarps. First-aid kits. A signal mirror. A little hard candy. [HAS][MUS]
>
> And, by Hastings's count, seventeen small cans of water, about a cup each. [HAS]
>
> That's everything three people have, high on a mountain in the middle of New Guinea. [HAS][AP1]

## 3. The ridge — DAY 1 (2:41–3:01)

> Day one. Monday, the fourteenth of May. [CALC]
>
> They're high on a mountainside, in thick jungle, well above the valley floor. [AP1][BRAD][HAS]
>
> Hastings writes that around midday a plane passes over. McCollom flashes the signal mirror at it. Nobody sees. [HAS]
>
> Until somebody sees them, nobody knows that anyone lived. That's our reading.

## 4. Stay or go — DAYS 1–2 (3:01–5:00)

> Here's where they are.
>
> A burned wreck, on a steep, forested mountainside. [AP1][HAS][BRAD]
>
> Two of them badly hurt. [HAS][HN]
>
> A few cups of water and some candy. [HAS][MUS]
>
> Search planes they can hear, and can't signal. [HAS]
>
> And one more thing. From the tail, McCollom saw an open space down the mountain. A clearing. [HAS][MUS][WATM]
>
> Here's what today's guidance for downed fliers says, and it's present-day advice, not nineteen forty-five's. When you make your signals, stand in the open. [AIM]
>
> And it warns that an injured survivor's chances drop fast in the first twenty-four hours. [AIM]
>
> So. If you were McCollom, that Monday on the mountain, what would you do?
>
> A: stay with the wreck, where any search will start.
>
> B: go down the mountain, to the clearing, to be seen.

*(Pause, 7 s, not narrated: the two options hold on screen; no music change.)*

> Comment A or B.
>
> Here's the logistics.
>
> The wreck is the biggest thing on that mountain, and it's where the plane was lost. A searcher starts there. That's our reading.
>
> But it's lying in jungle, on a steep slope, and on Monday the one plane that passed didn't see the mirror. [HAS]
>
> Going down means two badly hurt people climbing down a mountain with a few cups of water. [HAS][HN]
>
> And the clearing is a glimpse, from the tail. Nobody knows how far it is, or what's in it. That's our reading.
>
> Here's what they did.
>
> They rested on Monday. On Tuesday morning, they went down. [HAS][MUS][WATM]
>
> Hastings's own words for why are on screen. [HAS]
>
> One thing to hold on to. An AP report that June says that when they were first seen, they were alive near the burned fuselage. Hastings's account puts them at the clearing. The sources disagree, and the answer to the choice depends on it. [AP1][HAS]

## 5. The stream — DAYS 2–3 (5:00–5:26)

> Day two. Tuesday, the fifteenth. [CALC]
>
> The way down is a stream, under the trees. They wade it, and climb down waterfalls. [HAS][MUS]
>
> They hear the search planes. Each time, McCollom works the mirror. Hastings knew it was hopeless. Her line is on screen. [HAS]
>
> That's the price of choice B. For two days, they're harder to see than they were at the wreck. That's our reading.

## 6. Seen — DAY 3 (5:26–6:00)

> Day three. Wednesday, the sixteenth. [CALC]
>
> Late in the morning, after hours in the water, they come out into the open: a clearing on a knoll, in ground somebody farms. [HAS][MUS]
>
> Around noon, a plane comes over, and circles. [HAS][AP1]
>
> Within five minutes, the pilot cuts his motors, and dips his wings. [HAS]
>
> They've been seen. [HAS][AP1]
>
> That's what choice B bought, if Hastings has it right. Two days down the mountain, and they're seen at noon on the day they reach the open. That's our reading of her account.

## 7. The people of the valley — DAYS 3–5 (6:00–7:46)

> That same afternoon, they hear voices. Men from the valley are coming up to the clearing. [HAS][MUS]
>
> The survivors and the valley men have no language in common. [HAS]
>
> McCollom tells the other two to stand up, and smile. He holds out what they have: the hard candy, and his jackknife. [HAS]
>
> One of the older men steps forward, and puts out his hand to shake. [HAS][AP10]
>
> The survivors call him Pete. His own name isn't in any source we read. [HAS][AP10]
>
> Who were they? Accounts today place the crash in the lands of the Yali and Dani peoples. Which of them met the survivors at that clearing, our sources don't settle. [WIKI][HN]
>
> In nineteen forty-five, the newspapers used words for them we won't repeat. Hastings, writing that summer, said one of those words hardly applied. Her line is on screen. [HAS]
>
> Here's what the record shows them doing. They bring the survivors food. A pig. Sweet potatoes. [HAS][AP1][HN]
>
> Hastings writes that they took the survivors' gifts home, and brought them back the next morning. They didn't keep them. [HAS]
>
> This is their land. The survivors are the guests. That's our reading.
>
> Day four. Thursday, the seventeenth. A plane drops supplies, and a radio. [HAS][PW]
>
> McCollom reports the crash, and the names. A doctor overhead asks how they are. [HAS][AP1]
>
> Hastings told McCollom what to say: tell them we're fine. Over the radio, she told them she was fine and enjoying it all. [HAS][AP1]
>
> She wasn't. Her legs and Decker's had gone gangrenous. Her word. We'll say that once. [HAS]
>
> An officer who reached them later said that without medical help, two of the three would have died. [AP9][HAS]

## 8. Two medics — DAYS 4–7 (7:46–8:23)

> Food comes down by parachute now. [HAS][AP1][MUS]
>
> Then two medics jump: Staff Sergeant Ben Bulatao, called Doc, and Corporal Camilo Ramirez. Filipino-American soldiers, and volunteers. [HAS][MUS][AP8]
>
> They land down the valley, and reach the clearing within a couple of hours. [HAS][AP1]
>
> When? Hastings dates it to Saturday, the nineteenth. A UP report says the eighteenth. Two later histories say the twenty-sixth. The sources disagree. [HAS][UP2][HN][WIKI]
>
> Then Doc Bulatao spends hours cleaning their wounds. Hastings writes that he did it without anything to dull the pain. [HAS]
>
> Look at the dashboard. For the first time, there's care on the mountain.

## 9. Forty-five miles — DAYS 7–12 (8:23–8:58)

> Day seven. Sunday, the twentieth. A second team jumps. [HAS][BRAD][CALC]
>
> It's led by Earl Walter, an Army officer. Most 1945 papers call him Captain Walters. His name was Walter. [AP2][AP9][MUS][BU]
>
> With him, eight Filipino-American paratroopers. Every one a volunteer. [HAS][MUS][HUGHES]
>
> The Army thinks it's dropping them about ten miles from the survivors. [HAS][BRAD]
>
> It's more like forty-five. [HAS][MUS][WATM]
>
> Five days later, on Friday the twenty-fifth, day twelve, Walter walks into the clearing with five of his men. [HAS][BRAD][CALC]
>
> The other three stay on the valley floor, and start clearing ground for a strip. [HAS][AP1][UP1]

## 10. Down to the valley — DAYS 13–36 (8:58–10:13)

> Now the problem.
>
> The survivors are on a mountainside. The open ground is on the valley floor, a long walk below. [AP1][AP3]
>
> And that floor is ringed by mountains, and it's swampy. [AP2][AP7]
>
> The Army talks about a helicopter. A glider on skis. In the end, it's a glider on wheels, and a tow plane that never lands. [HAS][AP2][AP5]
>
> First, Doc keeps Hastings and Decker at the clearing until they can walk. About three weeks. [HAS]
>
> Day thirty-three. Friday, the fifteenth of June. They set out. [HAS][AP5][CALC]
>
> Pete and his men follow them down the trail, weeping. Hastings's words, on screen. [HAS][AP8]
>
> How far was it? About ten miles, said one AP report. Fifteen, said another. Hastings wrote forty-five miles of mountains and trail. The sources disagree. [AP3][AP6][HAS]
>
> By the eighteenth of June, in a UP account, they're at the camp on the valley floor. Day thirty-six. [UP2][CALC]
>
> The people of the big valley trade with them. The Army has dropped cowrie shells to trade with. [MUS][HN][HAS]
>
> The valley people take the shells. Army food, and Army goods, they turn down. [MUS][HAS]
>
> By Hastings's count, fifteen shells bought a pig. [HAS]
>
> They set the terms. That's our reading.

## 11. The hook — DAY 46 (10:13–11:42)

> Here's how a glider snatch works.
>
> The glider sits on the ground. Its tow rope is looped up between two poles. [HN][PW]
>
> A C-47 comes in low, trailing a hook on a long steel cable from a winch. The hook catches the loop, and the glider is pulled into the air. [HN][UP1]
>
> Practice runs go on at the coast for days. [AP5][HAS]
>
> Day forty-six. Thursday, the twenty-eighth of June. [CALC][HAS][GELL]
>
> In the morning, a glider is towed in and lands on the valley floor. [HAS][PW]
>
> The tow plane is a C-47 nicknamed Leaking Louise. Major William Samuels is flying. [UP1][GELL][PW]
>
> The first load: Hastings, McCollom, Decker, and two of the Filipino-American soldiers. Which two, the accounts disagree. [HAS][PW][AP7]
>
> Samuels circles about twenty minutes. Then he comes down through the pass, at a hundred and thirty-seven miles an hour, twenty feet off the ground. [UP1][GELL][AP7]
>
> The hook catches. [UP1][HN]
>
> The glider comes off the valley floor. The tow line drags through the treetops. [HAS][GELL]
>
> On the way out, fabric tears off the glider. [UP1][HAS]
>
> Behind them, the people of the valley watch them go. The AP's reporter wrote that they wept. [AP8][HAS]
>
> About an hour and a half later, or an hour and twenty minutes by one history, they're on the ground at Hollandia. [HAS][HN]
>
> Two more lifts bring out the rest. The last, on the first of July, is Walter and three of his men. [AP9][UP2]

## 12. Forty-six days, or forty-seven (11:42–13:28)

> Every source gives the shape of it. Crashed on the thirteenth of May. Out on the twenty-eighth of June. [HAS][UP1][PW][MUS]
>
> Most of them call it forty-seven days. Count both ends on the calendar, and forty-seven is what you get. [HAS][UP1][MUS][CALC]
>
> One AP report says forty-six, which is our count, and the panel's. Another says forty-eight. [AP7][AP8][CALC]
>
> The day they were seen splits three ways: the fifteenth, the sixteenth, the seventeenth. [UP2][AP1][HAS][PW]
>
> Even the number aboard. Twenty-four, in Hastings's account and the crash records. Twenty-three, in AP reports that summer. [HAS][PW][AP1][AP10]
>
> And the papers called them the first outsiders the valley people had ever seen. They weren't. An American expedition had been into the valley seven years before. [UP2][WIKI][HN]
>
> So why did three people, with some candy and a signal mirror, come out of forty-six days of that?
>
> Here's our reading.
>
> The choice first. They left the wreck for the open, and on Hastings's account, they were seen there within an hour. [HAS]
>
> Then the people of the valley. They came to the clearing, they brought food, and they took nothing that wasn't theirs. [HAS][AP1][MUS]
>
> Then two medics, and a team that jumped forty-five miles from where anyone meant them to land, and walked in anyway. [HAS][MUS]
>
> And last, a glider, and a plane that came down to twenty feet and kept on flying. [UP1][AP7]
>
> Hastings wrote that the greatest miracle, after surviving the crash, was that the people of the valley were good and gentle. Her line closes this. [HAS]
>
> Three people walked down a mountain to be seen. Forty-six days later, they flew out without a plane ever touching the ground. [HAS][UP1][CALC]
>
> That was day forty-six.

## End plate (NEXT CLOCK; experiment 16 NO-ASK arm)

*(After the last story line, never over it. DAY counter stops at DAY 46 · 28 JUN 1945 and turns gold, "CLOCK
STOPPED"; frame dims; 20 s hold. `ask: false`: the narrated line names the next date only and says nothing else. No
subscribe line; the end-screen Subscribe element and leader line stay, as on every episode.)*

Episode 14 is Death Valley, the Lost '49ers (chosen 16 Dec by the orchestrator, docs/decisions.md); it publishes
6 Jan. "Death Valley" measures under the ~15-character title limit at 52 px.

```yaml
endplate:
  plate: ep13/180_endplate_valley   # see the shot list
  hold: 20
  ask: false                        # experiment 16: ep13 is the no-ask arm
  header: "NEXT CLOCK · 6 JAN"
  title: "Death Valley"             # ep14: the Lost '49ers (docs/decisions.md, 2026-12-16)
  when: "24 DEC 1849 · DEATH VALLEY"
  teaser: "Two men walk out. Everyone else waits."
  line: "The next clock starts in Death Valley, on Christmas Eve, eighteen forty-nine."   # no subscribe ask
```

---

## Sources

Read 2026-12-16. Library of Congress pages fetched as OCR text with the free loc.gov JSON API; other pages through
the session's fetch tool (free). OCR is noisy: **every quote on a card must be re-read against the page image
before render.**

[HAS] Cpl. Margaret Hastings, as told to Inez Robb (International News Service), "Shangri-La Diary", serialized in
the Detroit Evening Times (LoC sn88063294), 24 July - 13 August 1945, chapters I-XVIII:
https://www.loc.gov/resource/sn88063294/1945-MM-DD/ed-1/?sp=N with chapter I 24 Jul sp 1/11; II 25 Jul sp 11; III 26
Jul sp 1/13; IV 27 Jul sp 15/24; V 28 Jul sp 13; synopsis 29 Jul sp 5; VI 30 Jul sp 2; VII 31 Jul sp 11; VIII 1 Aug
sp 11; IX 2 Aug sp 11; X 3 Aug sp 13; XI 4 Aug sp 13; XII 6 Aug sp 12; XIII 7 Aug sp 12; XIV 8 Aug sp 11; XV 9 Aug sp 12;
XVI 10 Aug sp 13; XVII 11 Aug sp 12; XVIII 13 Aug sp 4. Written two months after; the text uses racist terms of its
time, which are not repeated.
[AP1] Ralph Morton, Associated Press, Washington Evening Star, 8 June 1945, p. 3 (LoC sn83045462 1945-06-08 sp 3).
[AP2] Associated Press, Evening Star, 9 June 1945, p. 4 (Leahy as adviser; "swampy" strip; ski-glider idea; "Capt.
Walters").
[AP3] Associated Press, Wilmington Morning Star (LoC sn78002169), 10 June 1945 p. 1 (photo caption) and 11 June
p. 5 (10-mile trek; "Army sightseers").
[AP4] Associated Press, Wilmington Morning Star, 14 June 1945, p. 8 (trek to begin; sweet-potato gardens).
[AP5] Associated Press, Evening Star, 18 June 1945, p. 2 (practice snatches at Hollandia; trip down to begin 15 June).
[AP6] Associated Press, Evening Star, 19 June 1945, p. 4 (Maj. William J. Samuels; "15-mile trip from the mountain
saddle").
[AP7] Associated Press, Evening Star, 30 June 1945, p. 5 (second lift; "46 days ago"; snatch at 20 feet; who is
still to come).
[AP8] Associated Press, Evening Star, 1 July 1945, p. 28 (dated Hollandia 28 June; the valley people wept; Cpl.
Ramirez: they carried his packs down the 10-mile trail; "48-day stay").
[AP9] Associated Press, Evening Star, 3 July 1945, p. 1 (last lift, Walters and three men; "would have died" without
medical attention).
[AP10] Associated Press, Evening Star, 10 July 1945, p. 10 (Hamilton Field; Hastings on "Pete" and the handshake;
"of 23 persons").
[UP1] United Press, Wilmington Morning Star, 2 July 1945, p. 1 (Manila; Maj. Samuels: 7:30 a.m. take-off, 20 minutes
circling, 137 mph at 20 feet, 1,000-foot cable, fabric torn, 150 miles; "47 days").
[UP2] Don Caswell, United Press, Waterbury Democrat 3 July 1945 p. 9 (LoC sn82014085) and Wilmington Morning Star 4
July p. 2 (24 aboard; plane located 15 May; medics 18 May; valley camp 18 June; last lift 1 July).
[BRAD] The Bradley Beam (Bradley Field, Conn., base newspaper; LoC sn92051525), 16 June 1945, p. 1 (crash at 1500
"halfway up a 13,000-ft mountain"; team dropped 20 May about 10 miles away; reached survivors five days later).
[GELL] Detroit Evening Times, 10 August 1945, p. 3 (Sgt. Donald Gellash, flight engineer of "Leakin' Louise", 374th
Troop Carrier Group; through the pass at 137 mph; cable dragged through trees).
[MUS] Margaret Dudley, National Museum of the Pacific War, "Rescue from Shangri-La", 31 Jan 2024 (calls the
filmmaker "Alex McCann": an error; Alexander Cann in [AP7]).
[PW] Pacific Wrecks, C-47A 42-23952 and CG-4A pages (MACR 14697; crew and passenger list; dates; Leaking Louise;
Col. Ray T. Elsmore). One page uses a slur as the glider's nickname: never shown or said.
[HN] Richard F. Selcer, HistoryNet, 5 Feb 2022 (snatch rig; Dani food; seashells; Archbold 1938; medics 26 May;
1 h 20 min flight).
[WIKI] Wikipedia, "1945 New Guinea Gremlin Special rescue" (background only: Yali and Dani; Archbold expedition;
medics 26 May; never a sole source for a narrated fact).
[WATM] Friedrich Seiltgen, We Are The Mighty, 18 Mar 2026 (secondary; spotted 16 May; 45 miles; small clearing).
[HUGHES] Les Hughes, "The Philippine Airborne", corregidor.org, 1994 (Walter + 8; three glider pick-ups; "42 days in
the valley").
[BU] Susan Seligson, "Lost in Shangri-La", Bostonia, Summer 2011 (Hastings's shorthand diary; Walter misspelled).
[NZH] New Zealand Herald, 19 July 2011, Q&A with Mitchell Zuckoff ("Twenty-one people had been killed").
[AIM] FAA, Aeronautical Information Manual, chapter 6, section 2 (read 2026-12-16): "Stand in the open when you make
the signals"; quotes the National SAR Plan: "The life expectancy of an injured survivor decreases as much as 80
percent during the first 24 hours". Present-day guidance, said as such. No "stay with the aircraft" rule was found
in it; the narration does not claim one.
[CALC] Our arithmetic: weekdays from the calendar (13 May 1945 = Sunday = DAY 0; 14 May = DAY 1; 15 = 2; 16 = 3;
17 = 4; 19 = 6; 20 = 7; 25 May = Friday = 12; 15 June = Friday = 33; 18 June = Monday = 36; 28 June = Thursday = 46;
1 July = Sunday = 49); 47 = 13 May - 28 June counted inclusive; "within five days" = 20 to 25 May. Narration lines
with no tag are the narrator's framing or are flagged in the line as our reading, and make no claim of fact.

Not read: Walter's journal (quoted in Zuckoff's book); the Army film "Rescue from Shangri-La" (1945) by Alexander
Cann (a copy is linked from [WIKI]; not viewed); Mitchell Zuckoff, "Lost in Shangri-La" (2011); Hastings's Reader's
Digest piece (Nov 1945); the MACR itself; Pacific Wrecks' sources. These are the first things to read if the
orchestrator wants the thin lines below confirmed.

## Evidence plan (episode 9 rule: ~1 `card:` per chapter, real `map:` where geography matters)

Field names as in docs/style-painted.md. Quotes are from the LoC OCR text, cleaned of OCR errors only; **re-check
each against the page image before render.** All under 25 words.

| Ch | Line (approx.) | source | date | title | quote | kind | ref |
|---|---|---|---|---|---|---|---|
| 0 | "There's no airstrip in that valley." | Associated Press | 9 Jun 1945 | (dispatch, Hollandia) | — (no quote: "NO AIRSTRIP · STRIP UNDER WAY ON SWAMPY FLOOR" label; re-read [AP2] for a short line) | Wire report | Evening Star, p. 4 |
| 1 | "a chance to see the valley." | Associated Press | 11 Jun 1945 | (dispatch) | — (no quote: "SIGHTSEERS" label; the crash records' "navigational training" beside it [PW]) | Wire report / crash record | Wilmington Morning Star p. 5; MACR 14697 via Pacific Wrecks |
| 2 | "by Hastings's count, seventeen small cans of water" | Margaret Hastings | Jul 1945 | Shangri-La Diary | "17 small cans of water, holding about a cup each" | Survivor's account (INS) | Detroit Evening Times, ch. V |
| 4 | "Hastings's own words for why are on screen." | Margaret Hastings | Jul 1945 | Shangri-La Diary | "McCollom, from the tail of the plane, had sighted a clearing or small valley, down the mountain side." | Survivor's account | ch. V, 28 Jul |
| 4b | "When you make your signals, stand in the open." | Federal Aviation Administration | read 2026 | Aeronautical Information Manual, 6-2 | "Stand in the open when you make the signals." | Present-day guidance | faa.gov |
| 4c | "alive near the burned fuselage" | Associated Press | 8 Jun 1945 | (Ralph Morton dispatch) | "seen alive near the burned fuselage" | Wire report | Evening Star, p. 3 |
| 5 | "Her line is on screen." | Margaret Hastings | Jul 1945 | Shangri-La Diary | "they would never see us in the stream, roofed over by jungle." | Survivor's account | ch. VI, 30 Jul |
| 6 | "dips his wings" | Margaret Hastings | Jul 1945 | Shangri-La Diary | "within five minutes the pilot cut the motors. Then he dipped the wings." | Survivor's account | ch. VII, 31 Jul |
| 7 | "said one of those words hardly applied" | Margaret Hastings | Aug 1945 | Shangri-La Diary | "We could never understand each other's language. But we could always understand each other's hearts and intentions." | Survivor's account | ch. XV, 9 Aug |
| 7b | "tell them we're fine" | Margaret Hastings | Aug 1945 | Shangri-La Diary | "Tell 'em we're fine!" | Survivor's account | ch. IX, 2 Aug |
| 8 | "the twenty-sixth" | (three sources) | 1945-2022 | — | — (three-row card: 19 MAY [HAS] / 18 MAY [UP2] / 26 MAY [HN]) | Reports compared | — |
| 9 | "His name was Walter." | (two sources) | 1945 / 2011 | — | — (two-row card: "CAPT. WALTERS" [AP9, 3 Jul 1945] / "C. EARL WALTER JR." [BU]) | Reports compared | — |
| 10 | "weeping. Hastings's words" | Margaret Hastings | Aug 1945 | Shangri-La Diary | "As we left, Pete and his men followed us down the trail, weeping at our departure." | Survivor's account | ch. XV, 9 Aug |
| 10b | "How far was it?" | (three sources) | 1945 | — | — (three-row card: ~10 MI [AP3] / 15 MI [AP6] / 45 MI [HAS]) | Reports compared | — |
| 11 | "a hundred and thirty-seven miles an hour" | United Press | 2 Jul 1945 | (Manila dispatch) | "made our pass at 137 miles per hour, and at an altitude of 20 feet." | Wire report | Maj. William J. Samuels, Wilmington Morning Star p. 1 |
| 12 | "Her line closes this." | Margaret Hastings | Aug 1945 | Shangri-La Diary | "the natives were good and gentle people." | Survivor's account | ch. XV, 9 Aug |

Card notes: card 7 deliberately quotes her next two sentences, not the sentence with the 1945 word in it; card 12
keeps her word "natives" (period wording, not a slur; if the orchestrator prefers, cut to "good and gentle people").
No card shows a quote about injuries. A spare for ch 7, two outlets: "one of the older men ... stuck out his hand
to shake" ([AP10], Hastings at Hamilton Field; re-read the exact wording).

Maps (`beat: map`; Natural Earth; no text top-left). The crash site is a rough position: Pacific Wrecks gives about
4.08 S, 138.47 E, [Verify] against [WIKI]'s Pass Valley / Uwambo before render; labelled ABOUT. No trek route is
drawn: the sources give three distances and no route.

1. Ch 1, "Hollandia, on the north coast" — where.
   ```yaml
   map:
     center: [-3.4, 139.2]
     zoom_km: 450
     pins:
     - {at: [-2.57, 140.52], label: Hollandia, sub: "13 May 1945", kind: place}
     - {at: [-4.08, 138.47], label: "ABOUT HERE", sub: the crash}
     labels: [{at: [-4.0, 138.95], text: Baliem Valley, size: 16}, {at: [-3.0, 139.5], text: "ABOUT 150 MI", size: 14}]
   ```
   Hollandia's pin is the modern Jayapura town centre; Sentani airfield is about 30 km west. Baliem Valley label
   position: check against a gazetteer ([WIKI] puts the crash in Pass Valley, north of the Baliem: label "ABOUT").
2. Ch 9, "It's more like forty-five." — the drop, drawn as two rings, no pins for the team.
   ```yaml
   map:
     center: [-4.0, 138.6]
     zoom_km: 160
     pins:
     - {at: [-4.08, 138.47], label: "ABOUT HERE", sub: the clearing}
     labels: [{at: [-4.0, 138.62], text: "PLANNED: ~10 MI", size: 14}, {at: [-4.3, 138.95], text: "ACTUAL: ~45 MI", size: 14}]
     distance: "SOURCES: ~10 MI PLANNED, ~45 ACTUAL"
   ```
   Neither source gives the drop zone's position; the labels are rings of distance, not places.

## Dashboard plan (survival dashboard, strict schema: docs/style-painted.md, "Survival dashboard")

Counter DAY with `day1: 1945-05-14` (DAY 1 = Monday 14 May; DAY 0, the crash, is said in narration only and the
panel is hidden for it and for the deaths line). Three gauges: SUPPLIES, CARE, SEEN, the three the record follows. No
gauge for people, bodies or injuries (the deaths are said once and never drawn). No source gives a quantity that maps
to a level, so every level is `{level, says, est: true}`. SEEN is the decision point's gauge: it stays at zero on
the mountain and in the stream (the price of B), and fills at the clearing. SUPPLIES climbs with the drops. CARE goes
from none to two medics.

| Ch | At (narration) | Counter | SUPPLIES | CARE | SEEN | Source for the change |
|---|---|---|---|---|---|---|
| 0-2 | (cold open; DAY 0; the deaths line) | hidden | - | - | - | `hide: true` |
| 3 | "Day one. Monday" | DAY 1 · 14 MAY 1945 | `{level: 0.15, says: "candy, ~17 cups of water", est: true}` | `{level: 0.1, says: "first-aid kits only", est: true}` | `{level: 0, says: "mirror not seen"}` | Candy, water [HAS][MUS]; kits [HAS]; plane passes [HAS] |
| 5 | "Day two. Tuesday" | DAY 2 · 15 MAY 1945 | (holds) | (holds) | `{level: 0, says: "under the trees"}` | [HAS] |
| 6 | "Day three. Wednesday" | DAY 3 · 16 MAY 1945 | (holds) | (holds) | (holds) | [CALC] |
| 6 | "They've been seen." | DAY 3 | (holds) | (holds) | `{level: 1, says: "wings dipped"}` | [HAS][AP1] |
| 7 | "Day four. Thursday" | DAY 4 · 17 MAY 1945 | `{level: 0.6, says: "drop: supplies, a radio", est: true}` | (holds) | (holds) | [HAS][PW] |
| 8 | "Then two medics jump" | DAY 6 · 19 MAY 1945, `about: true` | `{level: 0.7, says: "daily drops", est: true}` | `{level: 0.8, says: "two medics", est: true}` | (holds) | [HAS][MUS][AP1]; date [HAS] vs [UP2] vs [HN] |
| 9 | "Day seven. Sunday" | DAY 7 · 20 MAY 1945 | (holds) | (holds) | (holds) | [HAS][BRAD] |
| 9 | "Walter walks into the clearing" | DAY 12 · 25 MAY 1945 | (holds) | (holds) | (holds) | [HAS][BRAD][CALC] |
| 10 | "Day thirty-three. Friday" | DAY 33 · 15 JUN 1945 | (holds) | (holds) | (holds) | [HAS][AP5] |
| 10 | "Day thirty-six." | DAY 36 · 18 JUN 1945, `about: true` | (holds) | (holds) | (holds) | [UP2]; [BRAD] has 1 June, [HAS] unclear |
| 11 | "Day forty-six. Thursday" | DAY 46 · 28 JUN 1945 | (holds) | (holds) | (holds) | [HAS][GELL][UP1] |
| 11 | "they're on the ground at Hollandia" | hidden | - | - | - | `hide: true`: the counter stops at DAY 46; the end plate brings it back gold |

Every `says` is under 40 characters (longest: "drop: supplies, a radio", 23). The block below was checked with
`daystorescue.dashboard.check(spec, strict=True)` on 2026-12-16: no problems.

```yaml
dashboard:
  strict: true
  counter: DAY
  day1: 1945-05-14
  gauges: [SUPPLIES, CARE, SEEN]
  keys:
  - {at: 0, hide: true, fact: "Cold open; DAY 0 is Sunday 13 May 1945, the crash [HAS][AP1][PW]"}
  - at: "Day one. Monday"
    day: 1
    levels:
      SUPPLIES: {level: 0.15, says: "candy, ~17 cups of water", est: true}
      CARE: {level: 0.1, says: "first-aid kits only", est: true}
      SEEN: {level: 0, says: "mirror not seen"}
    fact: "14 May [CALC]; hard candy [HAS][MUS]; 17 cans of water, a cup each [HAS]; first-aid kits [HAS]; plane passed, mirror not seen [HAS]"
  - at: "Day two. Tuesday"
    day: 2
    levels: {SEEN: {level: 0, says: "under the trees"}}
    fact: "15 May [CALC]; down the stream under jungle cover, planes could not see them [HAS]"
  - {at: "Day three. Wednesday", day: 3, fact: "16 May [CALC]; reach the clearing [HAS][MUS]"}
  - at: "They've been seen."
    levels: {SEEN: {level: 1, says: "wings dipped"}}
    fact: "Seen 16 May: plane cut motors and dipped wings [HAS]; spotted 16 May [AP1]; 15 May [UP2] and 17 May [PW] disagree"
  - at: "Day four. Thursday"
    day: 4
    levels: {SUPPLIES: {level: 0.6, says: "drop: supplies, a radio", est: true}}
    fact: "17 May [CALC]; first drop with a radio [HAS][PW]"
  - at: "Then two medics jump"
    day: 6
    about: true
    levels:
      SUPPLIES: {level: 0.7, says: "daily drops", est: true}
      CARE: {level: 0.8, says: "two medics", est: true}
    fact: "Medics Bulatao and Ramirez [HAS][MUS][AP8]; date 19 May [HAS], 18 May [UP2], 26 May [HN][WIKI]: about"
  - {at: "Day seven. Sunday", day: 7, fact: "20 May [CALC]; Walter's team jumps [HAS][BRAD]"}
  - {at: "Walter walks into the clearing", day: 12, fact: "25 May [CALC]; five days after the jump [HAS][BRAD]"}
  - {at: "Day thirty-three. Friday", day: 33, fact: "15 June [CALC]; set out [HAS]; trip to begin 15 June [AP5]"}
  - {at: "Day thirty-six.", day: 36, about: true, fact: "18 June at the valley camp [UP2]; 1 June [BRAD] does not fit [HAS][AP5]: about"}
  - {at: "Day forty-six. Thursday", day: 46, fact: "28 June [CALC]; glider snatch 28 June [HAS][GELL][PW]"}
  - {at: "they're on the ground at Hollandia", hide: true, fact: "Landed at Hollandia [HAS][UP1][HN]"}
```

## Fact check

Every number, date and name in the narration, with its sources. "Conflict" rows say what was chosen and why. Rows
marked CUT were researched and left out. "Thin" = rests on [HAS] alone, attributed in the line; listed again in Notes.

| Claim in narration | Source | Notes |
|---|---|---|
| Sunday 13 May 1945; transport into a hidden valley in Dutch New Guinea | [HAS][AP1][PW][MUS][BRAD] | |
| Three aboard alive | [HAS][AP1][MUS][UP1] | |
| No airstrip in the valley | [AP2] strip being built on swampy ground; [HAS] the strip cleared by the paratroopers; [UP1] airstrip cleared by Filipino paratroopers | "Nothing that comes in by air can land there" is the point of the glider; framed by [AP2][HAS]. |
| Before anyone knows they're alive, they choose | [HAS] decision Monday; seen Wednesday [HAS][AP1] | |
| Forty-six days later, a glider; plane never touches the ground | [HAS][UP1][HN]; [CALC] | |
| Hollandia, north coast, big American base | [AP1][UP1][PW] | Took off from Sentani airfield [HAS][PW]; not narrated. |
| Pilots flying over a long valley; farmed, full of people; "Shangri-La" | [HAS][MUS][HN] | |
| Sunday afternoon; C-47; 24 aboard; 8 WACs | [HAS] 8 WACs + 16 men; [MUS] 24 incl. 8 WACs; [PW] 5 crew + 19 passengers; [UP2] 24 | **Conflict, voiced in ch 12:** 23 in [AP1][AP10][BRAD]. Take-off time: 2:15 p.m. [HAS] vs 1:30 p.m. [PW]; not narrated. |
| On paper a training flight; to those aboard, a chance to see the valley | [PW] MACR "navigational training"; [HAS]; [AP3] "Army sightseers" | |
| Hastings a WAC corporal; kept a diary | [HAS][AP10]; [BU] diary in shorthand | |
| McCollom lieutenant; Decker sergeant | [HAS][AP1][AP10] | Ages (Hastings 30, McCollom 26, Decker 34 [AP10]; Decker's birthday [HAS]) CUT: not needed. |
| About an hour out, over the valley, flying low | [HAS] 55 minutes; [MUS] about an hour, downdraft | |
| Flies into a mountain | [HAS][AP1][BRAD] | Cause (downdraft [MUS], cloud) not narrated. |
| Plane burns | [AP1] "burning plane", "burned fuselage"; [HAS] fire | |
| Tail breaks away; Hastings and McCollom out through the back | [HAS] | **Thin.** [AP1] has the fire but not the tail. Kept (it is where McCollom saw the clearing); attributed implicitly by the next chapter's "From the tail". |
| McCollom pulls two women out; Decker with a head wound | [HAS] McCollom pulled out Hanna and Besley; [PW] both survived the impact; [HN] Decker head wound | Names of the dead not narrated. |
| Five came out alive; within a day, three | [HAS] one died the first night, one the next; [PW] died 14/15 May; [AP7] both within 24 hours | |
| Twenty-one of twenty-four died | [HAS] "21"; [MUS] "twenty-one"; [NZH] "Twenty-one people had been killed" | Said once. Conflicts not narrated as deaths: [AP] "20 other(s)" ([AP3][AP7]; [AP3]'s caption also says 21); [WIKI] 22. The number aboard (23 vs 24) is voiced in ch 12. |
| Hastings and Decker burned; Decker's right arm badly hurt; McCollom almost unhurt | [HAS]; [HN] Decker broken right arm and burns; [UP2] Hastings's burned ankles; [AP1] "slight burns and shock" | Burns said once. |
| Salvage: two yellow tarps, first-aid kits, signal mirror, hard candy | [HAS] all four; [MUS] hard candies | Tarps, kits, mirror **thin** ([HAS] only). |
| Seventeen small cans of water, a cup each | [HAS] "17 small cans of water, holding about a cup each" | **Thin**; attributed ("by Hastings's count"). [MUS] "little water". |
| High on a mountainside in jungle above the valley floor | [AP1] high on the mountain wall; [BRAD] halfway up a 13,000-ft mountain; [HAS] | BRAD's 13,000 ft not narrated. |
| Monday midday plane passes; mirror; not seen | [HAS] | **Thin**; attributed ("Hastings writes"). |
| From the tail McCollom saw a clearing | [HAS] "from the tail of the plane, had sighted a clearing or small valley"; [MUS] hiked to a clearing to be seen; [WATM] hoped to be spotted in a small clearing | |
| Present-day guidance: stand in the open; injured survivor's life expectancy falls fast in first 24 h | [AIM] verbatim (the second quoting the National SAR Plan) | Said as present-day guidance. No "stay with the aircraft" rule claimed. |
| A/B: stay with the wreck vs go down to the clearing | [HAS][MUS][WATM] | |
| Two badly hurt; a few cups of water | [HAS][HN] | |
| Rested Monday; went down Tuesday morning | [HAS] agreed to rest Monday, go Tuesday; [MUS] "spent several days hiking to a clearing"; [WATM] | [MUS] "several days" vs [HAS] two days: not voiced (the dates come from [HAS] alone; [AP1] dates the sighting 16 May, which fits). |
| AP: seen alive near the burned fuselage vs Hastings: at the clearing | [AP1] "seen alive near the burned fuselage"; [HAS] seen at the clearing | **Conflict, voiced in ch 4.** Our reading: [AP1] was written from the air crew's reports three weeks later; [HAS] was there. Not said in narration. |
| Way down a stream under trees; wading; waterfalls | [HAS] stream gully, waterfalls; [MUS] hiking | 12-ft waterfall down a vine: [HAS] only, CUT. |
| Planes heard; mirror; hopeless under the jungle | [HAS] | **Thin**, card quote attributed. |
| Wednesday, late morning, after hours in water, clearing on a knoll, farmed ground | [HAS] about 11 a.m. after five hours in water, terraced clearing on a knoll; [MUS] clearing | "Five hours" not narrated. |
| Around noon a plane circles; within five minutes cuts motors, dips wings | [HAS]; [AP1] spotted 16 May | Wings: **thin** ([HAS]), card quote. |
| Seen | [HAS][AP1] 16 May | **Conflict, voiced in ch 12:** [UP2] 15 May; [PW][WIKI] 17 May; [AP7] "four days after the crash". |
| Same afternoon, men from the valley come to the clearing | [HAS] about a hundred men; [MUS] natives approached at the clearing | "About a hundred": [HAS] only, not narrated. [AP10] "25 or 30". |
| No language in common | [HAS] "We could never understand each other's language" | **Thin**; card quote. |
| McCollom: stand and smile; holds out candy and jackknife | [HAS] | **Thin**; it is the scene. Attributed by context (ch 7 sits on her account; card 7b nearby). Flag. |
| An older man holds out his hand to shake; they call him Pete | [HAS]; [AP10] Hastings at Hamilton Field: "one of the older men—we named him Pete—... stuck out his hand to shake" | Both are Hastings's words, in two outlets. His own name: not in our sources. |
| Accounts today: Yali and Dani lands; which group, unsettled | [WIKI] Yali and Dani in the area, site in Yalimo; [HN] Dani | Said as unsettled. |
| 1945 papers used words we won't repeat; Hastings: one of them hardly applied | [HAS] "The term 'Savages' hardly applies to such kind, friendly and hospitable men"; [AP1][AP8] etc. use such words | The word itself is not said or shown; card 7 quotes the next two sentences. |
| They bring food: a pig, sweet potatoes | [HAS] pig, sweet potatoes, green bananas; [AP1] brought them a pig; [HN] Dani brought pork and sweet potatoes | Bananas: [HAS] only, CUT. [HAS] says the survivors waved the food off at first; not narrated. |
| Took gifts home and brought them back the next morning | [HAS] | **Thin**; attributed ("Hastings writes"). |
| Day four, Thursday 17 May: drop with a radio | [HAS] 9 a.m. first drop, radio contact; [PW] 17 May C-47 drop incl. radio | |
| McCollom reports the crash and names; a doctor overhead asks | [HAS]; [AP1] reports over the walkie-talkie | Doctor: [HAS] only (minor). |
| "Tell 'em we're fine"; over the radio "fine and enjoying it all" | [HAS] "Tell 'em we're fine!"; [AP1] "I am fine and enjoying it all" | Two different quotes, two outlets; both said as hers. |
| Legs gangrenous (her word), said once | [HAS] ch I and IX ("so gangrenous") | **Thin** for the word; [AP9] supports how serious ("would have died"). Said once; never shown. |
| Officer: without medical help two of the three would have died | [AP9] Walters said Hastings and Decker would have died; [HAS] | |
| Food by parachute daily | [HAS][AP1][MUS] | |
| Two medics: S/Sgt. Ben "Doc" Bulatao, Cpl. Camilo Ramirez; Filipino-American; volunteers | [HAS] names, nicknames, volunteered; [MUS] Bulatao, Ramirez; [AP8] Medical Corpl. Camilio Ramirez | Spelling "Camilo" [MUS] vs "Camilio" [AP8]: card uses no first name. |
| Landed down the valley; reached them within a couple of hours | [HAS] ~2 miles down, ~2 hours; [AP1] within 1.5 hours of jumping | |
| Medics' date: 19 May [HAS] / 18 May [UP2] / 26 May (later histories) | [HAS][UP2][HN][WIKI] | **Conflict, voiced in ch 8.** [PW] "four days after the crash" (17 May) also differs; not voiced. |
| Doc cleans wounds for hours, nothing to dull the pain | [HAS] 6 h Decker, 4 h Hastings, no anaesthetic | **Thin**; attributed; told, never shown. Hours not narrated. |
| Sunday 20 May second team jumps | [HAS] Sunday; [BRAD] 20 May | |
| Leader Earl Walter; papers say "Captain Walters"; his name was Walter | [AP2][AP9] Capt. Walters; [UP2] Walters; [HAS] "Capt. Cecil E. Walters"; [MUS] Lt. C. Earl Walter Jr.; [BU] misspelled "Walters" in most accounts | Rank (Lt. [MUS] vs Capt. [AP]) voiced only as "an Army officer". |
| Eight Filipino-American paratroopers, all volunteers | [HAS] 8 Filipino enlisted, all volunteered; [HUGHES] Walter + 8; [MUS] whole battalion volunteered | [AP3] "with 10 Filipinos" (counts the medics); [AP2] "8 paratroopers + 2 medical technicians". |
| Army thought ~10 miles; really ~45 | [HAS] army estimated 10, actually 45; [BRAD] about 10 miles; [MUS] about 45 miles away; [WATM] 45 | Two outlets each side. |
| Five days later, Fri 25 May, Walter arrives with five | [HAS] Friday 25 May with five (names given); [BRAD] five days later; [CALC] | [UP2] garbles (medics "reached wreck May 25"); [BRAD] "by June first had them back in the valley camp" conflicts with everyone else, not voiced (dashboard note). |
| Other three stay below, clear a strip | [HAS] Baylon, Velasco, Abrenica building the strip; [AP1] paratroopers building a strip below; [UP1] strip cleared by Filipino paratroopers | Names not narrated. |
| Open ground on the valley floor, a long walk below | [AP1] strip below the crash scene; [AP3] trek from the saddle to the valley floor | |
| Floor ringed by mountains, swampy | [AP2] "swampy"; [AP7] 10,000-ft peaks | Altitude (5,500 ft [HAS]) not narrated. |
| Helicopter, ski-glider, glider on wheels, tow plane never lands | [HAS] McCollom considered a helicopter; [AP2] ski-glider idea; [AP5] practice snatching | "Helicopter": the Army talking about it rests on [HAS] (McCollom asked); **thin**, minor; reword to "There's talk of a helicopter" if wanted. |
| Doc keeps them about three weeks until they can walk | [HAS] three weeks | **Thin**; fits [AP5]'s 15 June start. |
| Day 33, Fri 15 June, they set out | [HAS] Friday 15 June; [AP5] trip to begin 15 June | [AP4] "by Thursday" (14 June). |
| Pete and his men follow, weeping | [HAS] card quote; [AP8] Ramirez: those who carried his packs cried at goodbye | |
| Distance: ~10 mi (AP) / 15 (AP) / 45 (Hastings) | [AP3] 10-mile trek (also [AP8] "10-mile mountain trail"); [AP6] "15-mile trip"; [HAS] "over 45 miles of mountains and jungle trail" | **Conflict, voiced in ch 10.** |
| By 18 June at the valley camp (UP) | [UP2] 18 June | **Conflict, not voiced beyond "in a UP account":** [HAS] OCR reads "Tuesday, June 10" (impossible; likely 19); [BRAD] 1 June. Dashboard `about: true`. |
| Cowrie shells dropped to trade; accepted; Army food and goods refused | [MUS] accepted cowrie shells, refused food and items; [HN] seashells dropped for trade; [HAS] shells as currency; would not accept Army axes or food | |
| Fifteen shells bought a pig | [HAS] "Fifteen shells bought a pig. Five purchased a stone hatchet" | **Thin**; attributed. Hatchet price CUT. |
| Glider snatch: towrope looped on two poles; hook on steel cable from winch | [HN] 1,000-ft steel cable on a winch, tow rope on two poles; [PW] cable on two posts; [UP1] 1,000-foot cable | |
| Practice runs at the coast for days | [AP5] practice snatching at Hollandia; [HAS] tests | Test accidents (propellers cutting the rope; cable breaking twice, injuring two men): [HAS] only, CUT. Wakde as test site: [HAS] only, not narrated. |
| Thu 28 June, day 46 | [HAS][GELL] 28 June; [PW][CALC] | **Conflict, not voiced:** [AP7] dates the first lift "yesterday" from a 28 June dispatch (= 27 June?); the 1 July story [AP8] is datelined 28 June and says "today". Most say 28 June. |
| Glider lands in the morning | [HAS] about 9:30 a.m.; [PW] | |
| Tow plane C-47 "Leaking Louise"; Maj. William Samuels | [UP1] Samuels; [AP6] Samuels; [GELL] "Leakin' Louise"; [PW] "Leaking Louise" | |
| First load: the three + two Filipino-American soldiers; which two disputed | [HAS] Bulatao and Dungallo; [PW] Bulatao and Ramirez; [AP8] Ramirez came out on the second lift | **Conflict, voiced in ch 11.** |
| Circles ~20 min; through the pass at 137 mph, 20 ft | [UP1] 20 minutes, 137 mph, 20 ft; [GELL] 137 mph through the pass; [AP7] snatched at 20-foot altitude | [GELL] "from an altitude of 7,000 feet above sea level": not narrated. |
| The hook catches | [UP1][HN] | |
| Tow line drags through the treetops | [HAS]; [GELL] cable dragged through the trees | Glider grazing a tree, slowing to 105 mph, Samuels borrowing gloves, marker parachute tearing a hole: [HAS] only, CUT. |
| Fabric tears off the glider | [UP1] shed sections of fabric; [HAS] hole torn | |
| Valley people watch and weep (AP) | [AP8] "wept"; [HAS] weeping as they left | AP headline uses "warriors": not used. |
| ~1.5 h to Hollandia, or 1 h 20 | [HAS] ~90 minutes; [HN] 1 h 20 | Voiced. |
| Two more lifts; last on 1 July: Walter and three men | [AP9] Walters and the last three, 1 July; [UP2] last lift 1 July, Walters and three named; [HUGHES] three pick-ups | Passenger counts per lift CUT: [AP7] second lift 4 Filipinos + Cann; [AP8] "WAC corporal and seven others gone" after day one; totals don't reconcile with [HAS]'s "15 of us" (5+5+4 = 14). |
| Crashed 13 May, out 28 June | [HAS][UP1][PW][MUS] | |
| Most say 47 days; inclusive count | [HAS][UP1][MUS]; [CALC] | |
| One AP says 46, another 48 | [AP7] "46 days ago"; [AP8] "48-day stay" | [HUGHES] "42 days in the valley" (Walter's team): not voiced. |
| Seen: 15 / 16 / 17 May | [UP2] located 15 May; [AP1][HAS] 16 May; [PW][WIKI] 17 May | **Conflict, voiced in ch 12.** |
| 24 aboard (Hastings, crash records) vs 23 (AP) | [HAS][PW] 24; [AP1][AP10] 23; [BRAD] 23 | **Conflict, voiced in ch 12.** |
| "First outsiders" claim; expedition seven years before | [UP2] Walters believed no white man had been there; [WIKI] Archbold 1938 expedition sent teams into the valley; [HN] explorers seven years earlier | **Voiced in ch 12.** "American expedition": Archbold's was American-led [WIKI]; Dutch participation not narrated. |
| Analysis: seen within an hour of reaching the open | [HAS] ~11 a.m. arrival, ~noon plane | Our reading, labelled. |
| They never took a thing that wasn't freely theirs | [HAS] returned all gifts, never stole; [AP1] brought food; [MUS] refused Army goods | Our reading; [HAS] for "returned gifts". |
| Jumped 45 miles from the plan, walked in anyway | [HAS][MUS] | |
| Plane came down to 20 ft and kept flying | [UP1][AP7] | |
| Hastings: greatest miracle... good and gentle people | [HAS] | Card. |
| Burial party, 20 crosses and a Star of David; radio funeral; 1959 recovery and group burial at Jefferson Barracks | [HAS][AP1][MUS][PW] | CUT from narration by the editorial line (deaths said once). Could go in the description. |
| McCollom's twin brother Robert among the dead | [HAS] | CUT: a second death line, and one outlet. |
| Doc treating villagers' sores; Baylon treating villagers | [HAS] | CUT: [HAS] only. Good agency material if a second source turns up. |
| Finger-cutting mourning custom; "Queen" friendship; Cann's battle and killing claims | [HAS]; [AP8] | CUT: single source, and off the respect line. |
| Michael Leahy as RAAF adviser | [AP2] | CUT: one outlet, not needed. |
| Col. Ray T. Elsmore overhead in a B-25 | [PW][UP2] | Not needed; available for a card. |

## Shorts candidates (by line; each 20-40 s, vertical, the dashboard visible; parent ep13, so strict)

Dates for the gap 30 Jan - 10 Feb 2027 (ep12's Shorts hold 10-12, 15-17, 20-22 and 25-27 Jan). Timestamps are the
150 wpm estimates above; re-cut from the real voice.

1. **short-ep13-choice** (the A/B): ch 4 from "Here's where they are." through "B: go down the mountain, to the
   clearing, to be seen." End on "Comment A or B." (~3:01-3:45). Hook: "Three survivors, one wreck, one clearing
   below. Stay or go?" Title: "Day 1 After the Crash. Stay or Go?" (title.py before posting). Post 30 Jan.
2. **short-ep13-snatch** (the glider): ch 11 from "Here's how a glider snatch works." through "The hook catches."
   (~10:13-10:55). Hook: "No plane could land. So the plane didn't." Title: "How Do You Pick Up a Glider?" Post 2
   Feb.
3. **short-ep13-smile** (the handshake): ch 7 from "That same afternoon, they hear voices." through "His own name
   isn't in any source we read." (~6:00-6:40). Hook: "No common language. Some candy, a jackknife, and a
   handshake." Painted wide, from behind; no faces. Post 4 Feb.
4. **short-ep13-seen** (the price and payoff of B): ch 5 "They hear the search planes." through ch 6 "They've been
   seen." (~5:10-5:45). Hook: "Under the trees, the search planes couldn't see them." Post 6 Feb.
5. **short-ep13-walters** (sources disagree): ch 9 "It's led by Earl Walter" through "It's more like forty-five."
   (~8:28-8:50). Hook: "The Army dropped them ten miles away. It was forty-five." Post 8 Feb.
6. **short-ep13-days** (spare): ch 12 from "Every source gives the shape of it." through "Another says forty-eight."
   (~11:42-12:10). Hook: "46, 47 or 48 days?" Post 10 Feb if a slot is free.

## Notes

- Spend for this file: $0. No Composio, no GetAnyAPI, no paid scrapes, no ElevenLabs, no image calls. Library of
  Congress pages via the free loc.gov JSON API; other pages via the session's fetch and search tools (no cost).
  The production saturation re-check (see above) was run later, at voicing, and its spend is in the shot list.
- Decision point (once): ch 4, Monday on the mountain: stay with the wreck, or go down to the clearing McCollom saw
  from the tail. Chosen over "glider vs overland" because it is the best-documented choice the three made
  themselves ([HAS] primary, [MUS], [WATM]), it happens on day one, and the reveal has a measurable price (two days
  unseen under the trees, ch 5) and payoff (seen within the hour, ch 6). The glider-vs-walk-out choice was the
  Army's, and the sources describe options rather than a moment of decision. Present-day guidance [AIM] is quoted
  as guidance, not as a rule they broke or kept; no "stay with the aircraft" rule was found in it. One honest
  complication is voiced: [AP1] says they were seen near the fuselage.
- Original analysis (each labelled as ours in the narration): nobody knows anyone lived until someone sees them
  (ch 3); the wreck as where a search starts vs a glimpse of a clearing (ch 4); the price of B, two days harder to
  see (ch 5); seen within the hour of reaching the open (ch 6); "their land, the survivors are the guests" (ch 7);
  "they set the terms" on the shell trade (ch 10); 46 vs 47 vs 48 and the inclusive count, three dates for the
  sighting, 23 vs 24, the "first outsiders" claim (ch 12); the four-part reading of why they got out (ch 12).
- Thin lines resting on one source (all [HAS]; each attributed in the line or sitting on a card; the orchestrator
  may cut any): the tail breaking away (ch 2); tarps, kits and mirror; seventeen cans of water (ch 2); the Monday
  plane and the mirror (ch 3); "hopeless" under the jungle (ch 5); the wings dipping (ch 6, though [AP1] has the
  sighting on the same day); no common language; McCollom's "stand up and smile", the candy and the jackknife;
  gifts returned the next morning (ch 7); "gangrenous" as the word (ch 7); hours of wound-cleaning without
  anaesthetic (ch 8); about three weeks at the clearing; the helicopter talk; fifteen shells for a pig (ch 10). All
  could be checked against Zuckoff's book or Cann's film, which this draft did not read.
- Contradictions worth the orchestrator's eye: [BRAD] has the survivors in the valley camp by 1 June (everyone else
  mid-June); [AP7] reads as a first lift on 27 June; Hastings's chapter XVII OCR gives "Tuesday, June 10" for the
  arrival in the valley (impossible: probably 19 June); the lift passenger counts don't add up to Hastings's "15 of
  us"; Pacific Wrecks has Ramirez on the first glider, Hastings has Dungallo and the AP has Ramirez on the second.
- Respect line: no narrated line or card frames the valley people as dangerous; the 1945 slurs and cannibal jokes in
  [HAS] and the wire copy are named as words we won't repeat and are never shown. Image prompts must keep them
  small, wide, from behind or at a distance, with no faces and no close study of dress; nothing that would read as
  a likeness of a real person.
- Third plane crash: the crash itself is under a minute (ch 1-2); the valley people, the medics and the glider take
  about half the runtime.
- Checks run 2026-12-16: `daystorescue.dashboard.check(spec, strict=True)` on the dashboard block: no problems;
  `daystorescue.endplate.check` on the end plate block: no problems (`ask: false`, no "subscribe" in the line).
- Packaging (title.py output, 2026-12-16, thumbnail "47 DAYS LOST" unless noted):

      "Why Did 3 Survivors Leave the Wreck?"        36 chars  100/100
        ok  36 characters, inside the 60-character desktop cut
        ok  carries a concrete figure (3)
        ok  open question in the title
        ok  thumbnail and title carry different words
      "Why Send a Glider for 3 Crash Survivors?"    40 chars  100/100  (same four ok lines)
      "How Did a Glider Get 3 Survivors Out?"       37 chars  100/100  (same four ok lines)
      Also run: "Why Was a Glider the Only Way Out for 3?" 40 chars 100/100; "Why Leave the Wreck? 3 Survivors,
      1945" 38 chars 100/100 (no open-question line); "3 Survived. Why Did They Leave the Wreck?" 41 chars and
      "Why Did 3 Survivors Walk Away From a Wreck?" 43 chars (both outside the 40-character mobile cut). The kept
      title also scored 100/100 with thumbnails "SNATCHED BY GLIDER", "HOOKED OUT" and "47 DAYS · NO EXIT".
