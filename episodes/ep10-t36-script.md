# Episode 10 — "4 Soviet Soldiers and the Enemy Carrier" (working title)

Status: DRAFT (script only; no voice, no plates, no episode YAML yet). Painted documentary style with evidence frames
(docs/style-painted.md, "Evidence frames") and the strict survival dashboard. Target 14-15 minutes of narration (word
count at the foot of this header).
Logline: The Kuril Islands, January 1960. A storm tears a small army barge off its mooring with four young conscripts
aboard, no fuel and almost no food. Seven weeks later, more than a thousand miles out, the first people to find them
are the US Navy. Their first answer is: give us fuel and food, and we'll get home ourselves.

Why this story (decision of 15 Dec 2026, after Burke and Wills failed its production re-check; see "Saturation
check" below):
- It passes the refined saturation rule on the production re-check, including the 15 Dec clarification on
  non-English faceless videos that rank in English search (details and numbers below).
- It has the bank's only documented Cold War choice: on the last day, a carrier of the "probable adversary" offers
  rescue, and the crew first ask for fuel and food instead [RBTH][NG][AIF][TI]. That is the decision point.
- It is an ocean story after episode 9's snow, all four survived, and nothing in it forces graphic content.
- Sources: two independent modern Russian-language accounts that interviewed or quote the men ([NG] 2025, [AIF]
  2014), Russia Beyond [RBTH] 2018, TechInsider [TI] 2022, and two 1960 American primary texts: the Department of
  Defense press release of 8 March 1960 [DOD] and TIME, 28 March 1960 [TIME]. Wikipedia [WIKI] is background only.
  Every narrated fact rests on at least two of these, apart from lines marked [CALC] (our arithmetic) and lines
  framed as our reading.

Title candidates (run through `.claude/skills/yt-package/title.py`, 2026-12-15; output in "Notes"):
- KEEP: "4 Soviet Soldiers and the Enemy Carrier" + thumbnail "49 DAYS ADRIFT" (39 chars, 100/100). The angle no
  competitor leads with: every faceless version in the last 60 days leads with the boots. Ours leads with the choice.
  "Enemy" is the crew's own frame ("вероятный противник", the probable adversary [AIF]; the US as adversary [NG]).
- "1 Loaf of Bread and an Enemy Carrier" + "49 DAYS ADRIFT" (36 chars, 100/100).
- "4 Soviet Soldiers Ate Their Boots" + "49 DAYS ADRIFT" (33 chars, 100/100; competitor framing, so third).
Thumbnail: "49 DAYS ADRIFT" (count plus one word, number in yellow, experiment 9 style; repeats no title word). One small
flat barge, seen from high above, alone on a dark grey swell; a carrier's grey bow just entering the frame edge. No
people's faces, no flags, no hull numbers or insignia.

Story: Self-propelled barge T-36, a small landing barge (about 60 ft / 17 m [TIME][WIKI]) used to unload supply ships
at Iturup in the Kuril Islands [RBTH][NG]. Crew: Junior Sergeant Askhat Ziganshin, 21, and Privates Filipp Poplavsky,
Anatoly Kryuchkovsky and Ivan Fedotov, conscripts of the construction troops [NG][RBTH][DOD]. On 17 January 1960 a
storm broke the mooring; the fuel ran out a few minutes short of the beach and the barge was carried out to sea
[NG][RBTH]. Found by aircraft from USS Kearsarge (CVS-33) on 7 March local time and lifted aboard by helicopter
[DOD][TIME][NG].

Names: as [NG] gives them, in English: Askhat Ziganshin, Filipp Poplavsky, Anatoly Kryuchkovsky, Ivan Fedotov.
Variants in the sources: "Aschat" Ziganshin and "Fredotov" [DOD]; "Philipp" [DOD], "Philip" [WIKI]; "Kruchkovsky"
[RBTH text; its caption has Kryuchkovsky]; "Zyganshin" (a transliteration in [AIF]'s translation). The description
lists them once with the Cyrillic: Асхат Зиганшин, Филипп Поплавский, Анатолий Крючковский, Иван Федотов.

Day counting: the counter shows days since the storm. The storm (Sunday 17 January 1960) is DAY 0, said in narration
only; the panel starts at DAY 1, Monday 18 January (`day1: 1960-01-18`), as episode 9 did. 1960 was a leap year, so
the calendar gives DAY 49 = Sunday 6 March and the rescue, on the afternoon of Monday 7 March local time, falls on
DAY 50 [CALC]. Every source says forty-nine days; [AIF] notes that checking the dates gives fifty-one. The panel
therefore stops at DAY 49 (the forty-ninth whole day adrift) and comes off at the rescue line; chapter 10 explains
the count. (The story bank's "rescue on day 49 (7 Mar)" with day 0 = 17 Jan is one day out: it misses 29 Feb.)

Editorial lines:
- No recognisable faces: the four are painted from behind, in silhouette, or as small figures on a wide deck.
  American sailors and aviators the same way. No flags, hull numbers, red stars or US insignia in close-up; the
  carrier is a grey shape at distance.
- Hunger is told, not shown: no thin bodies, no close-ups of eating leather (a boot on a deck is enough).
- The decision point uses the hesitation that four sources record [RBTH][NG][AIF][TI]. The reasons given are their
  own (fear of a trap, wanting to be towed home, discipline [NG][TI]); no feelings beyond what they said on record.
- "Sources disagree" is voiced where the record really splits: how fast the food went (ch 5: TIME's sixteen days
  against the men's own account), where they were found (ch 10: off Midway or off Wake), and the count itself
  (ch 10). Smaller conflicts sit in the fact check.
- Narration word count (lines starting `> `, citation tags removed): 2,154 words; about 14:22 at 150 wpm;
  `scripts/painted.py plan` gives 16:43 with its silent timing (157 lines, 248 frames), plus the 7 s decision pause.
  The cold open runs about 27 s and states the stakes by 0:16. The decision question is at ~9:42.
- Chapters (for the description; `chapter:` on the first shot of each section when the YAML is built): 0:00 Cold
  open · 0:27 Four men and a barge · 1:45 The storm · 3:06 What they had · 4:36 Nobody is looking · 5:55 The ration ·
  7:59 Leather · 8:56 The carrier · 10:57 The Kearsarge · 11:48 Two governments · 13:49 Forty-nine, or fifty-one.
  Times are the silent plan's; they move with the real voice.

---

## Saturation check (2026-12-15, production re-check; GetAnyAPI YouTube search via Composio)

Method as docs/intel/2026-12-15.md and the episode 9 check: keep titles that match the story, count story videos over
100k views, list faceless versions from the last 60 days with their views, and apply the clarified rule (decision of
15 Dec): at most 5 story videos over 100k AND no faceless version in the last 60 days over 10k views, where a
non-English faceless video counts if it ranks in English search under a translated title. Counts are a lower bound
(about 20 results per query). Searches: "four Soviet soldiers 49 days" (popular), "T-36 Ziganshin" (popular),
"Barge T-36 49 days adrift" (relevance), "Зиганшин баржа" (popular), "баржа Т-36 49 дней" (popular); one video lookup
(GetAnyAPI) and one exact-date lookup (Supadata) for the closest threat. No YOUTUBE_* tools used.

| | English searches | Russian searches |
|---|---|---|
| Story videos over 100k | **0** in English searches. The top two are Russian channels shown under translated titles: Интернет Истории 95.6k (4:58, 1 y), Книга Героев 89.8k (42:11, uploaded 7 Sep 2026) | **3**: Максим Кац 857k (3 y, presenter on camera, shown as "T-36 Barge \| Dignity in Survival (English subtitles)"), Posnavatel TV 351k (6 y), Секретные Хроники 142k (4 y). Excluded: the 1962 Mosfilm feature film itself (1.17M, 4 y; a film, not a story video, as the Baalsrud film trailers were excluded) and "Зиганшин-рок" (136k, a song) |
| Faceless versions, last 60 days | **About 20, all under 1.1k**: TRAPPED: True Survival Stories 430 (2 wk), Scribble History 224 (1 mo), Lost Stories 174 (2 mo), Rarely Told 134 (1 mo), Тайны Океана 1,094 (55 min, 2 mo, Russian, shown in English search under a translated title), and about 15 more under 100 | Тихий Омут 306 (5 d); Feliks films 3.5k (2 mo, a 3-minute animated song clip); Скрытая История 1.0k (2 mo) |
| Closest threat | Книга Героев, 89.8k, faceless narrated documentary in Russian, ranks in English search as "49 Days in the Ocean: How Four Soviet Soldiers Survived on the Drifting T-36". Exact upload date 2026-09-07 (Supadata): **99 days ago**, outside the 60-day window | same video |

Verdict: **passes.** Story videos over 100k: 3 (4 if the 1962 feature film is counted), under the limit of 5. No
faceless version inside 60 days reached 10k; the largest inside the window is 3.5k (a song clip) and the largest
faceless narration is 1.1k. Changes since the story bank (15 Dec, morning): the bank's "0 over 100k" missed the three
Russian videos above (they surface only in Russian searches), and Книга Героев (89.8k) was not in it; neither changes
the verdict. Risk to note: that video sits just outside the window and will keep ranking in English search under its
translated title. Spend: 5 searches, 2 video lookups, $0.0025 billed (cap $1.00).

---

## 0. Cold open (0:00–0:27)

> January, nineteen sixty. A storm off the Kuril Islands. [NG][RBTH]
>
> A small army barge breaks loose. Four young soldiers are aboard. [NG][RBTH]
>
> No fuel. No radio. A loaf of bread, and a bucket of potatoes. [NG][RBTH][AIF]
>
> Seven weeks later, the American navy finds them. [DOD][NG]
>
> And their first answer is: give us fuel and food, and we'll get home ourselves. [AIF][TI][RBTH]

## 1. Four men and a barge — DAY 0 (0:27–1:45)

> Iturup is one of the Kuril Islands, a chain that runs north from Japan toward Kamchatka. [NG][WIKI]
>
> In nineteen sixty, the Soviet army keeps a garrison there. [NG][WIKI]
>
> Supply ships are unloaded offshore. Small flat barges carry the cargo in. [RBTH][NG]
>
> One of those barges is called T-thirty-six. It's about sixty feet long, built for short runs between a ship and a beach. [TIME][RBTH][CALC]
>
> Its crew are four conscripts from the construction troops. [NG][RBTH]
>
> The commander is Junior Sergeant Askhat Ziganshin. He's twenty-one. [NG][DOD]
>
> With him are three privates: Filipp Poplavsky, Anatoly Kryuchkovsky, and Ivan Fedotov. All of them about twenty. [NG][DOD]
>
> In winter, the barges are hauled up on shore, out of the storms. [NG][WIKI]
>
> But in January, a supply ship is expected. So two barges are put back in the water, and tied up offshore. [NG][WIKI]
>
> T-thirty-six is one of them. [NG]
>
> Keep its job in mind. Ship to beach, and back. Everything that follows happens to a boat that was never meant to be out of sight of land. That's our reading of a barge built for unloading. [RBTH][NG]

## 2. The storm — DAY 0 (1:45–3:06)

> Sunday, the seventeenth of January, nineteen sixty. [NG][RBTH]
>
> A storm hits the island, and it's a bad one. [NG][RBTH]
>
> The line holding the barge breaks. [NG][RBTH]
>
> Ziganshin gets a message out on the radio, that they've broken loose. Then a wave floods the set. From here on, the radio is dead. [NG][RBTH]
>
> They run the engines to keep off the rocks. They have about three hours of fuel. [RBTH][NG]
>
> So Ziganshin makes a call. Before the fuel runs out, try to run the barge up onto the beach. [RBTH][NG]
>
> The first attempt hits a rock. The hull is holed. Water comes into the engine room. [RBTH][NG]
>
> A few minutes short of the sand, the engines stop. The tanks are dry. [NG][RBTH]
>
> Our reading: every hour of fuel spent holding off the rocks was an hour that could have taken them home. The storm made them spend it.
>
> And the wind, which has been pushing them onto the island, now pushes them away from it. [RBTH][WIKI]
>
> By the end of that night, T-thirty-six is out in the open Pacific, with four men aboard, and no way to steer. [RBTH][NG]
>
> Every story on this channel is one clock, counted day by day from the record, so if that's what you came for, subscribe.

*(Experiment 16, ask arm (docs/experiments.md; docs/intel/subscribers.md S1, part a): the one reason-based subscribe
line, after the cold open's payoff and the storm, at the first chapter break (about 3:00). Channel framing, no claim
of fact. Episodes 11 and 13 leave it out.)*

## 3. What they had — DAY 1 (3:06–4:36)

> Day one. Monday, the eighteenth of January. [CALC]
>
> In the morning, Ziganshin takes stock. [NG]
>
> The barge's emergency rations were taken ashore with the barges in the winter. What's aboard now is what happened to be there. [NG][WIKI]
>
> One loaf of bread. [NG][RBTH][AIF]
>
> A bucket of potatoes. In the storm, fuel oil got into them. [NG][AIF]
>
> A small tin of fat. A few handfuls of peas and millet. [NG][RBTH][AIF]
>
> A few packs of cigarettes, and some matches. [NG][TI]
>
> Some accounts add a tin or two of canned meat. Others list none. The sources don't agree, so we leave it out of the count. [AIF][TI][NG][RBTH]
>
> The drinking water tank broke in the storm. [NG][WIKI]
>
> The only fresh water left is in the engines' cooling system. It's rusty. It's drinkable. [RBTH][AIF][TI]
>
> Four men. No idea how long. [NG]
>
> Here's the problem in one line. The food is a fixed amount. The time isn't.
>
> So Ziganshin sets a ration. [NG][RBTH]
>
> One pot of soup a day, for all four. Two potatoes, a spoonful of fat, and a pinch of peas or millet. [NG][RBTH]
>
> Water goes round in sips. [RBTH][AIF]
>
> They divide it equally. By their own later account, no one takes more than his share. [RBTH][NG]

## 4. Nobody is looking — DAY 2 (4:36–5:55)

> Day two. Back on Iturup, a search party walks the shore. [NG][TI]
>
> They find wreckage. A lifebuoy, and other pieces with the barge's number on them. [NG][TI]
>
> The army draws the obvious conclusion. The families are told the four are missing. [NG][TI]
>
> On day two, the army stops counting. Our clock keeps going.
>
> Out at sea, Ziganshin finds something too. An army newspaper, Red Star, left in the wheelhouse. [AIF][NG]
>
> It carries a notice. The waters they are drifting into are closed to shipping. The Soviet Union is about to test missiles there. [NG][AIF][TI]
>
> Think about what that means.
>
> On shore, the army believes they're dead. At sea, every ship has been told to keep away.
>
> That's our reading, not a source's. But it's what Ziganshin concluded, too: nobody would search those waters until the tests were over. [AIF][NG]
>
> So the plan isn't rescue. The plan is to last. [NG]
>
> One more thing follows from that notice, and it's ours, not a source's. If anyone was going to find them, it would be someone who wasn't following Soviet orders.

## 5. The ration — DAYS 3–37 (5:55–7:59)

> They keep a watch, day and night, around the clock. [NG][WIKI]
>
> They take turns at the helm, steering nowhere, watching for ships. [NG][WIKI]
>
> When it rains, they catch what they can. [AIF][TI]
>
> They try to fish. A net is lost to a wave. A lure made from a tin can catches nothing. [NG][RBTH]
>
> There are sharks. They try for one with a hook on a pole. They miss. [NG][RBTH]
>
> One soup a day. Week after week. [NG][RBTH]
>
> Day thirty-seven. Tuesday, the twenty-third of February. In the Soviet Union, it's Army Day. [NG][AIF][CALC]
>
> They eat the last of the potatoes. [AIF][NG]
>
> Now, here the sources split.
>
> In March nineteen sixty, TIME magazine told its readers the four had made no attempt to ration. That they'd eaten everything in the first sixteen days. [TIME]
>
> Every later account, built on what the men themselves said, has the strict ration, and the food lasting until the twenty-third of February. [NG][RBTH][AIF]
>
> Our reading: TIME was writing within days, through translators, from a story that was still coming in. The men told theirs for decades, and it stayed the same.
>
> But the record has both. So does this episode.
>
> Here's one way to test them. Do the arithmetic.
>
> Two potatoes a day, in one pot, for four men. That's half a potato each. [NG][RBTH][CALC]
>
> From the first morning to the twenty-third of February is thirty-seven days. At that rate, about seventy-four potatoes. [CALC]
>
> That's our arithmetic, not a source's. Seventy-four potatoes is a bucket or two. Eaten in sixteen days, it would have been more than a potato per man per day, and they'd have had nothing left for the three weeks after. [CALC]
>
> The men's own account adds up. [NG][RBTH][AIF]

## 6. Leather — DAYS 37–49 (7:59–8:56)

> With the food gone, they turn to the only thing left aboard that was once alive. [NG][RBTH][AIF]
>
> The sergeant's belt is leather. [AIF][NG]
>
> They cut it up, and boil it into the soup. [AIF][NG]
>
> There's an accordion aboard. Its bellows are trimmed with leather. That goes in too. [RBTH][NG][AIF]
>
> Then the boots. They cut the leather away, boil it, and eat it. [NG][AIF][RBTH][TIME]
>
> This is the one part of the story every source tells the same way. Even TIME, which doubted the ration, reported the boots. Bootstraps, boiled, and chewed. [TIME][RBTH][NG][AIF]
>
> In the last week, ships pass far off. [NG][AIF][TI]
>
> The men signal. They're weak by now. [NG][TI]
>
> Nobody sees them. [NG][AIF][TI]
>
> Day forty-nine. Sunday, the sixth of March. [CALC]
>
> They have one boot left, and three matches. [RBTH][AIF]

## 7. The carrier — DAY 50 (8:56–10:57)

> The next afternoon, the seventh of March, an aircraft passes over the barge. Then another. [NG][DOD][WIKI]
>
> They're from a carrier, the USS Kearsarge. An American warship. [DOD][TIME][NG]
>
> In nineteen sixty she's an anti-submarine carrier. Her job, in the Pacific, is to hunt Soviet submarines. [DOD][WIKI]
>
> Soon there are helicopters overhead, lowering rescue slings to the deck. [DOD][TIME][NG]
>
> Think about where these four are.
>
> They're Soviet soldiers. It's nineteen sixty. The country hovering over them is the one their army calls the probable adversary. [AIF][NG]
>
> They've been drifting seven weeks, and they've eaten their boots.
>
> And they're responsible for this barge.
>
> If you were Ziganshin, what would you do?
>
> A: get in the sling.
>
> B: stay with the barge. Ask the Americans for fuel and food, and make your own way home.
>
*(Pause, 7 s, not narrated: the two options hold on screen; no music change.)*

> Comment A or B.
>
> Here's the logistics. By the Navy's count, the barge had drifted about a thousand miles. [DOD]
>
> It was built to carry cargo a few hundred yards, from a ship to a beach. [RBTH][NG]
>
> And for seven weeks, the four had been drinking the water from its engine cooling system. [RBTH][AIF]
>
> That's our reading, not a source's. Even with full tanks, those engines had given up the water they needed to run.
>
> Here's what they did.
>
> Ziganshin told the Americans they needed fuel and food, and they'd get home on their own. [AIF][TI][RBTH]
>
> They would not get into the slings. [NG][RBTH]
>
> The accounts give two reasons. They feared a trap. And the barge was their post; they were under orders. [NG][TI]
>
> Then they changed their minds. They signalled to be taken aboard. [RBTH][NG]

## 8. The Kearsarge — DAY 50 (10:57–11:48)

> The helicopter slings lift them off the deck of T-thirty-six. [DOD][TIME]
>
> The barge is left behind. [RBTH][NG]
>
> The carrier sails on, for California. [TIME][RBTH][NG]
>
> The Pentagon announces the rescue the next day. [DOD]
>
> On the carrier, they're fed, and put in the sick bay. [NG][RBTH]
>
> They sleep. By their own account, for days. [RBTH][NG]
>
> The Navy reports them exhausted and emaciated, but in good spirits. [DOD][TIME]
>
> When they wake, they understand where they are. Aboard an American warship, without their barge. [RBTH][NG]
>
> And they're afraid. Not of the Americans now. Of home. [RBTH][NG][AIF]
>
> Soldiers who abandoned their post. On an enemy ship. In nineteen sixty, they didn't know what that would make them. [RBTH][NG][AIF]

## 9. Two governments (11:48–13:49)

> They needn't have worried. [RBTH][NG][TIME]
>
> Nikita Khrushchev sends the four a telegram, praising their courage. [NG][AIF][TI]
>
> He also sends a message to President Eisenhower, calling the American sailors' conduct an expression of friendly relations. [TIME][WIKI]
>
> In San Francisco, the mayor gives the four soldiers the key to the city. [RBTH][NG][TIME]
>
> They cross the Atlantic on the liner Queen Mary, and go on to Moscow, where the Minister of Defence receives them. [RBTH][NG][WIKI]
>
> Magazines put them on covers. Songs are written about them. A film follows. [RBTH][NG]
>
> One of the songs is by Vladimir Vysotsky. [RBTH][NG]
>
> Think back to the sick bay. They'd been afraid of coming home as deserters. [RBTH][NG]
>
> They came home to the Minister of Defence. [RBTH][NG]
>
> Our reading: nothing the four did in those days decided that. What decided it was that the Americans told the world first. The Pentagon's release is dated the eighth of March. [DOD]
>
> Once the rescue was public, Moscow could treat its soldiers as a scandal, or as heroes. It chose heroes. [TIME][NG][AIF]
>
> Here's our reading of that spring.
>
> Both governments needed the same story. In Moscow, four ordinary soldiers who stayed calm, shared fairly, and came home. In Washington, a navy that saves lives, whatever flag they're under. [TIME][NG]
>
> TIME noticed it at the time. In the Soviet telling, it wrote, the US came off well. [TIME]
>
> Its own headline called them four simple Soviet lads. [TIME]
>
> It didn't last. On the first of May, the Soviet Union shot down an American U-two spy plane, and the thaw was over. [WIKI]
>
> And in April nineteen sixty-one, Yuri Gagarin flew into space. After that, the four from the barge were yesterday's heroes. [RBTH][NG]

## 10. Forty-nine, or fifty-one (13:49–16:43)

> So why did four men with a loaf and a bucket last that long?
>
> Here's our reading.
>
> Water first. The engines that failed them still held fresh water, and the rain topped it up. [RBTH][AIF][TI]
>
> Then the ration. Set on the first morning, before anyone knew how long, and kept. [NG][RBTH]
>
> Then the order of things. Food, then leather, then the boots. They stopped with one boot left. [NG][AIF][RBTH]
>
> None of that was luck. The luck was an aircraft flying over a barge nobody was searching for.
>
> Every account gives the same number. Forty-nine days. [NG][RBTH][DOD][TIME]
>
> Count the calendar, and it's not that simple. [CALC]
>
> Nineteen sixty was a leap year. From the seventeenth of January to the seventh of March is fifty days. [CALC]
>
> Count the first day and the last as well, and you get fifty-one: the figure one Russian paper arrived at when it checked the dates. [AIF][CALC]
>
> Forty-nine is the number of whole days between the storm and the rescue. [CALC]
>
> And the American date differs again. The Navy's release put the rescue on Sunday, the sixth of March, at eleven at night, eastern time. Where the barge was, across the date line, that was already Monday afternoon. [DOD][CALC]
>
> Even where they were found depends on who's telling it. [DOD][TIME]
>
> The Navy said about a thousand miles west-northwest of Midway. TIME said twelve hundred miles north of Wake Island. [DOD][TIME]
>
> Put those two on a map, and they're about two hundred and seventy miles apart. The sources disagree. [CALC]
>
> That isn't rounding. It's two different reports of the same afternoon.
>
> What every source agrees on is the part that matters. Four went out on that barge, and four came home. [NG][RBTH][DOD][TIME]
>
> All four were offered places at naval schools. [NG][WIKI]
>
> Askhat Ziganshin spent his working life in a naval rescue unit, near Leningrad. He died in twenty seventeen. [NG][TI]
>
> The others went back to the water too. [NG][TI]
>
> Filipp Poplavsky served on ocean-going ships, and died in two thousand and one. [NG][TI]
>
> Anatoly Kryuchkovsky became a ship's engineer. [NG][TI]
>
> Ivan Fedotov kept working on boats. He died in nineteen ninety-nine, or in two thousand. The two accounts disagree. [NG][TI]
>
> Forty-nine whole days. One loaf. One boot left at the end. [CALC][NG][RBTH]
>
> And one choice, on the last afternoon, to trust the other side.
>
> That was day forty-nine. Next time, a different clock.

---

## Sources

Read 2026-12-15 (page text fetched directly) unless marked otherwise. Russian-language texts are translated by us.

[NG] Maksim Leonov, "Отважный дрейф" (A brave drift), Novaya Gazeta Europe, 29 March 2025:
https://novayagazeta.eu/articles/2025/03/29/otvazhnyi-dreif — Russian. Quotes Ziganshin's later interviews and
Fedotov's book; names the pilots and the carrier captain; the later lives of all four.
[RBTH] Alexey Timofeychev, "49 days at sea: When the U.S. Navy saved Soviet soldiers in distress," Russia Beyond, 8
August 2018: https://www.rbth.com/history/328928-49-days-at-sea-no-food — quotes Ziganshin's interviews.
[AIF] Andrey Sidorchik, "Одиночное плавание. Как солдаты из советского стройбата потрясли мир" (Solo voyage),
Argumenty i Fakty, 23 October 2014:
https://aif.ru/society/history/odinochnoe_plavanie_kak_soldaty_iz_sovetskogo_stroybata_potryasli_mir — Russian.
[TI] Nastya Fedorovich, "Четверо в лодке Т-36" (Four in a boat: T-36), TechInsider (Popular Mechanics Russia), 16
November 2022:
https://www.techinsider.ru/science/1531763-chetvero-v-lodke-t-36-neveroyatnaya-istoriya-spaseniya-sovetskih-moryakov-kotoraya-potryasla-ves-mir/
— Russian. Independence from [AIF] is partial (similar wording on the rescue); it is never the second source on its
own for a claim [AIF] also makes without a third.
[DOD] US Department of Defense, Press Release No. 257-60, 8 March 1960, "USS Kearsarge rescues four Soviet soldiers"
— text as reproduced at https://vladimir-pelevin.blogspot.com/2010/03/uss-kearsarge-rescues-four-soviet.html (a
transcription on a blog; the original release was not seen). A primary US text, 1960.
[TIME] "The High Seas: Four Simple Soviet Lads," TIME, 28 March 1960:
https://time.com/archive/6622289/the-high-seas-four-simple-soviet-lads/ — 1960 press. It reports Pravda,
Komsomolskaya Pravda and Khrushchev's cable to Eisenhower.
[WIKI] "Self-propelled barge T-36," English Wikipedia (read 2026-12-15):
https://en.wikipedia.org/wiki/Self-propelled_barge_T-36 — background only; also "1960 U-2 incident" (background
date). Its reference list cites the Kearsarge deck log, the NYT of 9-30 March 1960, LIFE of 21 March 1960 and Soviet
Life (1981); none of those was read directly.
[CALC] Our own arithmetic: day numbers from 17 Jan 1960 = day 0 (1960 a leap year; 7 Mar = day 50; 23 Feb = day 37;
17 Jan-7 Mar inclusive = 51 days; whole days between = 49); 11 pm EST 6 Mar = 04:00 UTC 7 Mar = mid-afternoon 7 Mar
at about 165° E; positions by great-circle destination from Midway (28.21 N, 177.38 W), 1,000 mi on bearing 292.5°
(WNW) = 32.8 N 166.7 E, and from Wake (19.30 N, 166.63 E), 1,200 mi due north = 36.7 N 166.6 E; distance between
them 266 mi (said as "about two hundred and seventy"); from Iturup (45.25 N, 148.0 E) to those points 1,314 and 1,135
mi. "About sixty feet": TIME's "60-ft." and [WIKI]'s 17.3 m (57 ft). Narration lines with no tag are the narrator's
own question or framing, or are flagged in the line itself as our reading, and make no claim of fact.

Not read directly: the NHHC page "USS Kearsarge Rescues Soviet Soldiers, 1960" (2018) and the DANFS entry for
Kearsarge III (both returned 404 on 2026-12-15); NYT, LIFE and Izvestia/Pravda of March 1960 (Pravda and
Komsomolskaya Pravda only as TIME reported them); Fedotov's book (only as [NG] reports it); War History Online
(Budnik, 2018: 404). The 1962 film is not named: [NG] and the Mosfilm upload credit different directors.

## Evidence plan (episode 9 rule: ~1 `card:` per chapter, real `map:` where geography matters)

Field names as in docs/style-painted.md. Quotes are verbatim from the text read; Russian quotes stay in Russian with
our English in brackets in this table only (renderer's choice: Russian on screen with English `title`, or English only
with "(translated)" in `kind`). All under 25 words.

| Ch | Line (approx.) | source | date | title | quote | kind | ref |
|---|---|---|---|---|---|---|---|
| 1 | "Its crew are four conscripts from the construction troops." | Russia Beyond | 8 Aug 2018 | 49 days at sea: When the U.S. Navy saved Soviet soldiers in distress | — (no quote; names only) | Magazine article | Alexey Timofeychev |
| 2 | "A few minutes short of the sand, the engines stop." | Novaya Gazeta Europe | 29 Mar 2025 | Отважный дрейф | "просто канат на кнехт намотали" [5] (they just wound the rope round the bollard) — a naval officer's verdict on the mooring | Newspaper article (translated) | Maksim Leonov |
| 3 | "The only fresh water left is in the engines' cooling system." | Argumenty i Fakty | 23 Oct 2014 | Одиночное плавание | "Пресную воду брали из системы охлаждения двигателей" [6] (Fresh water was taken from the engines' cooling system) | Newspaper article (translated) | Andrey Sidorchik |
| 4 | "It carries a notice." | TechInsider | 16 Nov 2022 | Четверо в лодке Т-36 | "в котором проводились учебные ракетные пуски" [5] (where training missile launches were carried out) | Magazine article (translated) | Nastya Fedorovich |
| 5 | "In March nineteen sixty, TIME magazine told its readers..." | TIME | 28 Mar 1960 | The High Seas: Four Simple Soviet Lads | "had apparently made no attempt to ration their food and had eaten it all in the first 16 days" [18] | Magazine report, 1960 | time.com archive |
| 6 | "Then the boots." | Argumenty i Fakty | 23 Oct 2014 | Одиночное плавание | "кожу с оказавшейся на борту гармошки" [5] (the leather from an accordion that happened to be on board) | Newspaper article (translated) | Andrey Sidorchik |
| 7 | "Ziganshin told the Americans they needed fuel and food..." | Argumenty i Fakty | 23 Oct 2014 | Одиночное плавание | "нужно топливо и продукты, и мы сами доплывём до дома" [10] (we need fuel and food, and we'll sail home ourselves) | Newspaper article (translated) | Andrey Sidorchik, quoting Ziganshin |
| 8 | "The Navy reports them exhausted and emaciated..." | US Department of Defense | 8 Mar 1960 | USS Kearsarge rescues four Soviet soldiers | "All four were exhausted and emaciated but reportedly in good spirits and coherent" [11] | Press release No. 257-60 | as transcribed |
| 9 | "In the Soviet telling, it wrote, the US came off well." | TIME | 28 Mar 1960 | The High Seas: Four Simple Soviet Lads | "In the Soviet telling, the U.S. came off well." [9] | Magazine report, 1960 | time.com archive |
| 10 | "The Navy said about a thousand miles west-northwest of Midway." | US Department of Defense | 8 Mar 1960 | USS Kearsarge rescues four Soviet soldiers | "about 1,000 miles west-northwest of Midway Island" [7] | Press release No. 257-60 | as transcribed |

Card notes: card 1 is a names card (four names in our type, Latin and Cyrillic), no quote. Card 10 sits beside the map
below, then a second card for TIME's "rescued 1,200 miles north of Wake Island" [7] (same issue as card 5).

Maps (`beat: map`; Natural Earth; no text top-left):

1. Ch 1, "Iturup is one of the Kuril Islands..." — where.
   ```yaml
   map:
     center: [44.5, 146.0]
     zoom_km: 1400
     pins:
     - {at: [45.25, 148.0], label: Iturup, sub: 17 Jan 1960}
     - {at: [43.06, 141.35], label: Sapporo, kind: place}
     - {at: [53.0, 158.65], label: Petropavlovsk-Kamchatsky, kind: place}
     labels: [{at: [46.5, 152.0], text: Pacific Ocean, kind: sea}, {at: [44.0, 136.0], text: Sea of Japan, kind: sea}, {at: [48.0, 142.5], text: Sakhalin, size: 16}]
   ```
   Iturup's pin is the island's centre (the garrison point is not in the sources read).
2. Ch 10, "Put those two on a map..." — the disagreement, drawn.
   ```yaml
   map:
     center: [36.0, 160.0]
     zoom_km: 4200
     pins:
     - {at: [45.25, 148.0], label: Iturup, sub: DAY 0}
     - {at: [32.82, 166.67], label: "US Navy: ABOUT 1,000 MI WNW OF MIDWAY", sub: DAY 50}
     - {at: [36.67, 166.63], label: "TIME: ABOUT 1,200 MI N OF WAKE", sub: DAY 50}
     - {at: [28.21, -177.38], label: Midway, kind: place}
     - {at: [19.30, 166.63], label: Wake, kind: place}
     route: [[32.82, 166.67], [36.67, 166.63]]
     distance: "SOURCES DISAGREE: ~270 MI APART"
     labels: [{at: [40.0, 175.0], text: North Pacific, kind: sea}, {at: [38.0, 141.0], text: Japan, size: 16}]
   ```
   No drift track is drawn: no source gives one. Both rescue pins are ABOUT (derived from a distance and a bearing in
   the source; [CALC]). The pin labels may be too long for the panel: if so, shorten to "US NAVY (ABOUT)" and "TIME
   (ABOUT)" and let cards 10 and 10b carry the wording.

## Dashboard plan (survival dashboard, strict schema: docs/style-painted.md, "Survival dashboard")

Counter DAY with `day1: 1960-01-18` (DAY 1 = Monday 18 January; the storm, 17 January, is DAY 0 and the panel is
hidden for it, as in episode 9). Three gauges: FOOD, WATER, FUEL, the three the record names. No source gives a
quantity that maps to a level, so every level is `{level, says}` where the state maps plainly (fuel: dry; food: last
eaten) or `{level, says, est: true}` where turning a sourced state into a level is our judgement. No bare numbers, no
percentages. No gauge for their bodies (weight, strength): the rule against hinting at what the story keeps off
screen. FOOD never climbs above 0.4: "a loaf and a bucket" for four men is not much, and nothing ever refills it.
FUEL is the decision point's subject, which is why it stays on the panel at zero for seven weeks.

| Ch | At (narration) | Counter | FOOD | WATER | FUEL | Source for the change |
|---|---|---|---|---|---|---|
| 0-2 | (cold open; storm) | hidden | - | - | - | `hide: true`; DAY 0 is said, not shown |
| 3 | "Day one. Monday..." | DAY 1 · 18 JAN 1960 | `{level: 0.4, says: "a loaf, potatoes, fat, peas, millet", est: true}` | `{level: 0.4, says: "tank broken; engine water", est: true}` | `{level: 0, says: "tanks dry since the storm"}` | Inventory [NG][RBTH][AIF]; tank broken [NG]; cooling water [RBTH][AIF][TI]; fuel out [NG][RBTH] |
| 3 | "One pot of soup a day..." | DAY 1 | `{level: 0.4, says: "one soup a day", est: true}` | (holds) | (holds) | [NG][RBTH] |
| 4 | "Day two. Back on Iturup..." | DAY 2 · 19 JAN 1960 | (holds) | (holds) | (holds) | Second day: debris found [NG]; "day two" placement [NG] |
| 5 | "When it rains, they catch what they can." | DAY 2 | (holds) | `{level: 0.4, says: "engine water and rain", est: true}` | (holds) | [AIF][TI] |
| 5 | "Day thirty-seven. Tuesday..." | DAY 37 · 23 FEB 1960 | (holds) | (holds) | (holds) | 23 Feb [NG][AIF]; [CALC] |
| 5 | "They eat the last of the potatoes." | DAY 37 | `{level: 0, says: "last food eaten, 23 Feb"}` | (holds) | (holds) | [AIF][NG][RBTH] |
| 6 | "...boil it, and eat it." | DAY 37 | `{level: 0, says: "leather: belt, accordion, boots"}` | (holds) | (holds) | [NG][AIF][RBTH] |
| 6 | "Day forty-nine. Sunday..." | DAY 49 · 6 MAR 1960 | (holds) | (holds) | (holds) | [CALC] |
| 6 | "...one boot left, and three matches." | DAY 49 | `{level: 0, says: "one boot left"}` | `{level: 0.2, says: "none, or half a kettle", est: true}` | (holds) | One boot, three matches [RBTH][AIF]; water: "no food or water left" [DOD] vs "half a kettle" [RBTH] |
| 7 | "The next afternoon, the seventh of March..." | hidden | - | - | - | `hide: true`: the counter stops at 49 whole days; the decision beat keeps the frame clean |
| 7-10 | (rest) | hidden | - | - | - | aftermath and analysis |

WATER at the end is a real disagreement ([DOD] none left; [RBTH] half a kettle), so it is `est` with both states in
`says` (22 characters). Every `says` is under 40 characters (longest: "a loaf, potatoes, fat, peas, millet", 35).

Strict-schema keys, as they would go into the YAML (written here only; `episodes/ep10-*.yaml` is not created yet):

```yaml
dashboard:
  strict: true
  counter: DAY
  day1: 1960-01-18
  gauges: [FOOD, WATER, FUEL]
  keys:
  - {at: 0, hide: true, fact: "Cold open and the storm; DAY 0 is 17 Jan 1960 [NG][RBTH]"}
  - at: "Day one. Monday"
    day: 1
    levels:
      FOOD: {level: 0.4, says: "a loaf, potatoes, fat, peas, millet", est: true}
      WATER: {level: 0.4, says: "tank broken; engine water", est: true}
      FUEL: {level: 0, says: "tanks dry since the storm"}
    fact: "Inventory [NG][RBTH][AIF]; water tank broken [NG]; engine cooling water [RBTH][AIF][TI]; fuel ran out [NG][RBTH]"
  - at: "One pot of soup a day"
    levels: {FOOD: {level: 0.4, says: "one soup a day", est: true}}
    fact: "One soup a day: two potatoes, a spoon of fat [NG][RBTH]"
  - {at: "Day two. Back on Iturup", day: 2, fact: "Debris found on the second day [NG][TI]"}
  - at: "When it rains"
    levels: {WATER: {level: 0.4, says: "engine water and rain", est: true}}
    fact: "Rainwater collected [AIF][TI]"
  - {at: "Day thirty-seven", day: 37, fact: "23 Feb 1960 [NG][AIF]; day 37 from 17 Jan [CALC]"}
  - at: "the last of the potatoes"
    levels: {FOOD: {level: 0, says: "last food eaten, 23 Feb"}}
    fact: "Last potatoes eaten on 23 Feb [AIF][NG][RBTH]"
  - at: "boil it, and eat it"
    levels: {FOOD: {level: 0, says: "leather: belt, accordion, boots"}}
    fact: "Belt, accordion leather, boot leather [NG][AIF][RBTH]"
  - {at: "Day forty-nine", day: 49, fact: "6 Mar 1960, the 49th whole day [CALC]"}
  - at: "one boot left"
    levels:
      FOOD: {level: 0, says: "one boot left"}
      WATER: {level: 0.2, says: "none, or half a kettle", est: true}
    fact: "One boot and three matches [RBTH][AIF]; water: none [DOD] vs half a kettle [RBTH]"
  - {at: "The next afternoon, the seventh of March", hide: true, fact: "Rescue, 7 Mar local [NG][WIKI]; 6 Mar 11 pm EST [DOD]"}
```

## Fact check

Every number, date and name in the narration, with its sources. "Conflict" rows say what was chosen and why. Rows
marked CUT were researched and left out.

| Claim in narration | Source | Notes |
|---|---|---|
| January 1960; storm; Kuril Islands | [NG] 17 Jan 1960, height of a storm; [RBTH] Jan. 17, 1960, off a Kuril island; [DOD] "crippled in a severe storm off Etorofu-to Island in the Kuriles" | Etorofu = Iturup (Japanese name). |
| Barge breaks loose from its mooring | [NG] mooring rope broke; [RBTH] storm broke the wire rope | [NG] adds a naval officer blaming the knot: card 2 only. |
| Four young soldiers | [NG][RBTH][DOD] | |
| Fuel gone; radio dead | [NG] radio flooded, fuel out short of the sand; [RBTH] radio broken, engines stalled when fuel ran out | |
| A loaf of bread and a bucket of potatoes | [NG] one loaf, a bucket of potatoes; [RBTH] one loaf, a bucket of potatoes; [AIF] a loaf, two buckets | Conflict on buckets: one [NG][RBTH] vs two [AIF][TI][WIKI]. Narration says "a bucket" (the lower figure, two sources). |
| No one will come looking | [NG] families told missing, test zone, Ziganshin thought no one would search; [TI] "made meeting a ship very unlikely"; [AIF] | |
| Found in seven weeks by the American navy | [DOD][NG][TIME] | |
| "Give us fuel and food, and we'll get home ourselves." | [AIF] "нужно топливо и продукты, и мы сами доплывём до дома"; [TI] "попросив только топливо и продукты"; [RBTH] asked for fuel and food | Narration paraphrase; the full request (fuel and food) is given in ch 7. |
| Iturup in the Kurils; chain from Japan toward Kamchatka | [NG] Iturup; [WIKI] background geography | |
| Soviet army garrison | [NG]; [WIKI] | |
| Supply ships unloaded offshore; barges carry cargo in | [RBTH] "while a cargo ship was being unloaded"; [NG] barge used to unload ships | |
| About sixty feet | [TIME] "60-ft. landing craft"; [WIKI] 17.3 m; [CALC] | [DOD] "a Soviet version of the Navy's LCM". |
| Construction troops; conscripts | [NG] стройбат, conscripts; [RBTH] "Construction Corps" | |
| Junior Sergeant Askhat Ziganshin, 21, commander | [NG] junior sergeant, 21; [DOD] "Master Sergeant Aschat Ziganshin, 21"; [RBTH] "Sgt." | Rank: [DOD]'s "Master Sergeant" is a 1960 translation; junior sergeant [NG][WIKI] used. |
| Poplavsky, Kryuchkovsky, Fedotov; privates; about twenty | [NG] each 20; [DOD] Kryuchkovsky 22, Poplavsky 20, Fedotov 20; [WIKI] Fedotov 22 | Conflict on ages (20 vs 22); narration says "about twenty". |
| Not sailors by training | — | CUT: an inference from their unit, not a source's claim. |
| Barges hauled ashore in winter; two relaunched for a supply ship | [NG] hauled ashore in December, two relaunched after New Year for an expected ship; [WIKI] | |
| Sunday 17 January 1960 | [NG][RBTH]; [CALC] weekday | |
| Radio message, then flooded | [NG] "Ziganshin radioed about the break, but waves flooded the radio"; [RBTH] radio broken | |
| About three hours of fuel; try to beach | [RBTH] Ziganshin: three hours of fuel left, tried to run aground; [NG] after about three hours fuel ran low, tried to beach | |
| Hit a rock; holed; water in the engine room | [RBTH] first attempt hit rock, water entered the engine room; [NG] hit a rock, took on water | [NG] names the rock (Chertova sopka): not voiced. |
| Patched the hole, tried again | — | CUT: [RBTH] only ("the hole was repaired quickly"); [NG] has one attempt. |
| Engines stop a few minutes short of the sand | [NG] "a couple of minutes"; [RBTH] engines stalled when fuel ran out | |
| Wind turns and pushes them out | [RBTH] taken out to sea; [WIKI] wind reversed | The wind-reversal detail is [WIKI]; narration keeps only "pushes them away". |
| Out in the open Pacific, no way to steer | [RBTH][NG] | |
| Day 1 = Mon 18 Jan | [CALC] | |
| Took stock in the morning | [NG] "on the first morning, the inventory" | |
| Emergency rations sent ashore in winter | [NG] barges beached for winter; [WIKI] emergency rations sent to a depot | Rations detail rests on [WIKI] with [NG]'s winter haul-out; said as "what happened to be there". |
| Loaf; potatoes with fuel oil; tin of fat; peas and millet | [NG] loaf, glass each of peas and millet, bucket of oil-soaked potatoes, small can of fat; [RBTH] loaf, peas, millet, bucket of potatoes, jar of fat; [AIF] loaf, can of fat, groats, potatoes soaked in fuel oil | Canned meat: [AIF] two cans of stew, [TI] one, [WIKI] 1.5, [DOD] "three cans of jerky beef", [NG][RBTH] none. Real conflict, not voiced (no agreed quantity). |
| Cigarettes and matches | [NG] two packs of Belomor, three boxes of matches; [TI] a few packs of Belomor | |
| Drinking water tank broke | [NG] "The water tank broke"; [WIKI] 2-bucket tank destroyed | |
| Engine cooling water, rusty, drinkable | [RBTH] "rusty"; [AIF] cooling system, rusty but drinkable; [TI] same | Quantity: [WIKI] ~120 litres only. CUT (single source). |
| Ration set by Ziganshin | [NG] strict rations; [RBTH] | |
| One soup a day: two potatoes, spoon of fat, pinch of peas or millet | [NG] exactly; [RBTH] "one cup of soup per day, made from a couple of potatoes and a spoon of fat" | |
| Water in sips | [RBTH] a little water three times a day; [AIF] sips | Conflict on frequency: [AIF] "once every two days" vs [RBTH] three times a day. Narration gives no frequency. |
| Divided equally; no one took more | [RBTH] divided equally, did not take advantage; [NG] | [NG] reports Ziganshin's claim that Fedotov protested and slept with an axe, which Fedotov's book denies: not voiced. |
| Day 2: search party, lifebuoy and wreckage with the number | [NG] lifebuoy and coal box marked T-36 washed up on the second day; [TI] lifebuoys among wreckage | |
| Families told missing | [NG]; [TI] "пропали без вести при исполнении воинского долга" | |
| Red Star newspaper with a missile-test notice; closed to shipping | [NG] Krasnaya Zvezda notice closed the area; [AIF] Ziganshin found a copy in the wheelhouse; [TI] missile launches; [WIKI] | [NG] dates the closure "until early March", [WIKI] "15 January to 15 February": not voiced. |
| Ziganshin concluded no one would search | [AIF] "no search would happen there until the tests ended"; [NG] | The "every ship told to keep away" line is framed as our reading. |
| Watch around the clock | [NG] watch at the helm; [WIKI] | |
| Rain caught | [AIF] rainwater; [TI] "rain also helped" | [WIKI]: sheets soaked and wrung: not voiced. |
| Net lost; tin-can lure; missed a shark with a hook | [NG] net lost to a wave, tin-can lure, shark missed with a gaff; [RBTH] no fish, sharks circling | "Hook on a pole" = gaff. [RBTH] supports the sharks and no catch. |
| Day 37 = Tue 23 Feb; Army Day | [NG] last food 23 Feb; [AIF] last potatoes 23 Feb, Defender of the Fatherland Day; [CALC] | "Army Day" = Soviet Army and Navy Day, 23 Feb ([AIF]'s Defender of the Fatherland Day is today's name). |
| Last of the potatoes | [AIF][NG][RBTH] "By Feb. 23 the food was gone" | |
| TIME: no attempt to ration, all eaten in 16 days | [TIME] verbatim | **Real contradiction, voiced in ch 5.** [DOD] adds "only three cans of jerky beef and one loaf of bread throughout": not voiced. |
| Later accounts: strict ration, food to 23 Feb | [NG][RBTH][AIF] | The "through translators, within days" line is our reading and says so. |
| Belt, boiled into soup | [AIF] sergeant's leather belt; [NG] a belt | |
| Accordion leather | [RBTH] leather parts of an accordion; [NG] accordion parts; [AIF] "кожу ... гармошки" | |
| Boots: leather cut away, boiled, eaten | [NG] boot leather boiled and fried in grease; [AIF] leather peeled from boots; [RBTH] boiled leather boots; [TIME] boiling their bootstraps | |
| Iron stove | — | CUT: [AIF] only. |
| Ships passed in the last week; signalled; not seen | [NG] three distant ships, too weak to attract attention; [AIF] 2 Mar and 6 Mar, signals unseen; [TI] a ship on the horizon, signals unnoticed | Number: three [NG][WIKI] vs two [AIF]; narration gives none. Dates (2 and 6 Mar): [AIF] only, so "in the last week" is the narration's range (both [AIF] dates fall in it; [WIKI]'s "around day 40" is earlier). |
| Day 49 = Sun 6 Mar | [CALC] | |
| One boot left; three matches | [RBTH] "one leather boot, and three matches"; [AIF] "один сапог и три спички" | [RBTH] adds half a kettle of water; [DOD] "no food or water left". Water conflict on the dashboard only. |
| 7 Mar, afternoon; aircraft; then another | [NG] patrol aircraft on day 49 (pilots Conrad and Merikle); [DOD] rescue 11 pm EST 6 Mar; [WIKI] two S-2 Trackers, about 3 pm local 7 Mar | "Then another": [NG] two pilots, [WIKI] two aircraft. Pilots' and captain's names: [NG] only, CUT. |
| USS Kearsarge, American warship | [DOD] "USS Kearsarge (CVS-33)"; [TIME]; [NG] | |
| Helicopters lowering slings | [DOD] "rescue gear of the helicopter"; [TIME] "slings lowered ... by helicopters"; [NG] helicopters, baskets | |
| "Probable adversary" | [AIF] "вероятный противник"; [NG] US seen as Cold War adversary | |
| Responsible for the barge | [TI] refused to leave out of discipline; [NG] wanted to be towed | Framing line for the A/B. |
| Drifted about a thousand miles | [DOD] "drifted about 1,020 miles" | Single source: said with "by the Navy's count". Conflict: [RBTH] "almost 1,500 miles"; [CALC] Iturup to the two rescue points 1,135-1,314 mi in a straight line. Kept as attributed. |
| Built for a few hundred yards, ship to beach | [RBTH][NG] used to unload ships offshore | [AIF] "not supposed to go more than 300 metres from shore": single source, so the narration says "a few hundred yards" as a description of the job, not the rule. |
| Drinking engine cooling water for seven weeks | [RBTH][AIF] | "The engines had given up their water" is framed as our reading. |
| Told the Americans: fuel and food, home on our own | [AIF][TI][RBTH] | |
| Would not get into the slings | [NG] would not board the baskets at first; [RBTH] did not want to leave the barge | |
| Two reasons: a trap; their post, orders | [NG] feared a trap (and wanted towing); [TI] refused "out of discipline" | Each account gives one reason; voiced as "the accounts give two reasons". Wanting to be towed: [NG] only, not voiced. |
| Changed their minds; signalled | [RBTH] "then changed their minds"; [NG] signalled to be taken aboard | [NG]: helicopters left and the carrier began to turn away first: single source, CUT. |
| Ziganshin first | — | CUT: [NG] only. |
| Slings lift them off the deck | [DOD][TIME] | |
| Barge left behind | [RBTH] "lost their barge"; [NG] | |
| Fed; sick bay | [NG] three days in the sick bay; [RBTH] ate, then slept | |
| Slept for days | [RBTH] "slept for several days"; [NG] three days in the sick bay | |
| Exhausted, emaciated, good spirits | [DOD] verbatim | [TIME] "four young Russian navymen" (no condition). Single source for the wording, so it is said as "The Navy reports". [DOD] "lost from 35 to 40 pounds": CUT (single source). |
| Woke aboard an American ship without their barge, frightened | [RBTH] frightened to find they had lost the barge and were aboard an American vessel; [NG] | |
| Afraid of home; deserters | [RBTH] feared being declared deserters; [NG] feared being accused of treason; [AIF] worried how they'd be seen | [NG]: Ziganshin considered suicide: CUT (single source; and off-limits). |
| Khrushchev telegram praising their courage | [NG] 16 Mar telegram praising courage; [AIF] welcome telegram; [TI] welcome telegram | |
| Khrushchev to Eisenhower: "an expression of those friendly relations" | [TIME] Khrushchev's cable; [WIKI] cites Public Papers of the Presidents, Eisenhower 1960-61 | Wording from [TIME]. |
| San Francisco: mayor, key to the city | [RBTH] symbolic key; [NG] honorary citizens and keys; [TIME] Mayor George Christopher | |
| Queen Mary; Moscow; Minister of Defence | [RBTH] Queen Mary; received by the Minister of Defense; [NG] liner to Cherbourg, Moscow, Malinovsky; [WIKI] Queen Mary | [NG] "flew to New York": [RBTH] "welcomed in New York": not voiced. Malinovsky's name: [NG] only (and Soviet newsreel titles on YouTube), not voiced. |
| Magazine covers; songs; a film | [RBTH] covers, songs (Vysotsky), a film; [NG] film (1962), Vysotsky song | Film not named (see Sources). |
| Both governments needed the same story | our analysis on [TIME] and [NG] | Analysis line, framed as ours. |
| TIME: "In the Soviet telling, the U.S. came off well." | [TIME] verbatim | |
| U-2 shot down 1 May 1960; the thaw ended | [WIKI] background ("1960 U-2 incident") | Background date only; the only [WIKI]-only line in the narration. Cut if the orchestrator wants no Wikipedia-only line. |
| Gagarin, April 1961, overshadowed them | [RBTH] "until Gagarin's spaceflight in April 1961"; [NG] | |
| Every account: 49 days | [NG][RBTH][DOD][TIME] | |
| Leap year; 17 Jan-7 Mar = 50 days | [CALC] | |
| One Russian paper: 51 | [AIF] "сверка дат даёт иной результат — 51 день"; [CALC] inclusive count | [AIF] also says the 49 came from Khrushchev: single source, CUT. |
| 49 = whole days between | [CALC] | Our reading of the discrepancy. |
| US date: Sunday 6 March, 11 pm EST | [DOD] verbatim; [CALC] = 04:00 UTC 7 Mar = afternoon 7 Mar at the barge | Consistent with [WIKI]'s "about 3 p.m. local, 7 March". |
| 1,000 mi WNW of Midway vs 1,200 mi N of Wake | [DOD] "about 1,000 miles west-northwest of Midway Island"; [AIF] and [TI] "about 1,000 miles northwest of Midway"; [TIME] "1,200 miles north of Wake Island"; [WIKI] 1,200 mi off Wake | **Real contradiction, voiced in ch 10.** [CALC] the two described points are 266 mi apart. [NG]'s "about 700 miles from Yokosuka" is the carrier's position (not the barge's) and our calc puts both rescue points about 1,500 mi from Yokosuka: CUT as unresolved. |
| Four went, four came home | [NG][RBTH][DOD][TIME] | |
| Offered places at naval schools | [NG] all four offered places without exams; [WIKI] | [NG]: Fedotov declined because his son was born during the drift: CUT (single source). |
| Ziganshin: naval rescue unit near Leningrad; died 2017 | [NG] emergency-rescue division, Leningrad naval base, Strelna, died 2017 aged 78; [TI] rescue unit, died 2017 | |
| Never thought of himself as a hero | — | CUT: rests on [WIKI]'s citation of a 1999 interview title (Babakov, Zerkalo Nedeli) only. |
| Some accounts add canned meat; others none | [AIF] two cans of stew; [TI] one can; [DOD] three cans of jerky beef; [NG][RBTH] none | **Real conflict, voiced in ch 3** as a one-line disagreement; not counted on the dashboard. |
| Turns at the helm, watching for ships | [NG] watch at the helm around the clock; [WIKI] | "Steering nowhere" is narration framing (the barge had no power). |
| Half a potato each per day; 37 days ≈ 74 potatoes; 16 days would be > 1 per man per day | [NG][RBTH] two potatoes per daily soup; [CALC] 2 × 37 = 74; 74 / 16 / 4 ≈ 1.16 | Our analysis, labelled in the narration. "A bucket or two" refers to the sourced quantity (one bucket [NG][RBTH], two [AIF][TI]); we claim no bucket capacity. |
| Carrier sails on for California | [TIME] San Francisco, Mayor Christopher; [RBTH] San Francisco; [NG] San Francisco | [WIKI]/DANFS snippet: arrived Alameda 15 March; not voiced. |
| Pentagon announced it the next day; release dated 8 March | [DOD] "Press Release No. 257-60, 8 March 1960" | A dated primary document; the date is the document's own. |
| Kearsarge an anti-submarine carrier, hunting Soviet submarines | [DOD] "CVS-33" (CVS = anti-submarine support carrier); [WIKI] background | Background reading of the hull designation. Cut if the orchestrator wants no Wikipedia-dependent line. |
| Vysotsky song | [RBTH]; [NG] | |
| Feared coming home as deserters; came home to the Minister of Defence | [RBTH][NG] | |
| "The Americans told the world first"; Moscow chose heroes | [DOD] release 8 Mar; [TIME] Soviet coverage favourable; [NG] Soviet press followed (12 Mar) and Khrushchev's telegram; [AIF] Moscow silent for a while | Our analysis, labelled. The 12 Mar Soviet date is [NG] only and is not voiced. |
| TIME's headline: four simple Soviet lads | [TIME] title | |
| Why they lasted: water, ration, order of things; one boot left | [RBTH][AIF][TI] water; [NG][RBTH] ration; [NG][AIF][RBTH] leather then boots; [RBTH][AIF] one boot | Our analysis, labelled. |
| Others went back to the water: Poplavsky ocean ships, died 2001; Kryuchkovsky ship's engineer; Fedotov on boats, died 1999 or 2000 | [NG] Poplavsky hydrographic ship *Stvor*, died 2001; Kryuchkovsky shipyard engineer in Kyiv; Fedotov whaler, marine mechanic, seiner, died 1999; [TI] Poplavsky large sea vessels, died 2001; Kryuchkovsky deputy chief mechanic; Fedotov river sailor, died 2000 | **Fedotov's death year is a real conflict, voiced.** Kryuchkovsky's death (2022) is [NG] only, not voiced. |
| Order of the Red Star | — | CUT: [NG] only. |
| Asylum offered and refused | — | CUT: [NG] only. |
| Pravda's correspondent told Ziganshin to say little | — | CUT: [NG] only. |
| Soap and toothpaste eaten | — | CUT: [NG] only (the story bank's other accounts and [WIKI] don't have it). |
| Rubber fenders burned for heat | — | CUT: [NG] and [WIKI] only (Wikipedia is background). |
| "Stronger than Death" headline (Izvestia) | — | CUT: [RBTH] only; Izvestia not read. |
| Komsomolskaya Pravda "Soviet people are a special alloy!" | — | CUT: [TIME] only as the reporter. |
| 1.5 tonnes of diesel; three-day supply issued on 15 Jan; ~120 litres of cooling water | — | CUT: [WIKI] only. |

## Shorts candidates (by line; each 20-40 s, vertical, the dashboard visible; parent ep10, so strict)

1. **The A/B (real decision):** ch 7 from "The next afternoon, the seventh of March" through "B: stay with the barge.
   Ask the Americans for fuel and food, and make your own way home." End on "Comment A or B." Title: "Enemy Carrier
   Overhead. Get In?" (title.py before posting). The reveal stays in the long episode (related-video link).
2. **The inventory:** ch 3 from "One loaf of bread." to "One pot of soup a day, for all four..." with FOOD/WATER/
   FUEL setting on screen. Title: "1 Loaf for 4 Men. 49 Days."
3. **Nobody is looking:** ch 4 from "Day two. Back on Iturup" to "nobody would search those waters until the tests
   were over." Title: "Declared Missing. Still Alive."
4. **Sources disagree:** ch 5 from "Now, here the sources split." to "So does this episode." The channel's research in
   30 s. Title: "TIME Said 16 Days. They Said 37."
5. **The 17 January anniversary Short (experiment 15, T5):** cold open lines 1-7, posted 17 Jan 2027 linking to the
   episode, only if the episode is public by then.

## Notes

- Saturation re-check passed (above). Spend for this file: $0.0025 (5 GetAnyAPI searches, 1 GetAnyAPI video lookup,
  1 Supadata lookup). Web pages read with the session's fetch tool (no cost).
- Decision point (once): ch 7, the carrier overhead. Chosen because four independent accounts record a real
  hesitation and its stated reason: the crew first asked for fuel and food and said they'd get home themselves
  ([AIF][TI][RBTH][NG]). A/B narrated, 7 s pause, "Comment A or B" once, about 20 s of logistics (the drift distance
  by the Navy's count, what the barge was built for, and our reading that its cooling water had been drunk), then the
  reveal.
- Original analysis (each labelled as ours in the narration): act 1, the barge built for ship-to-beach runs and the
  fuel spent holding off the rocks (ch 1-2), and the test-zone notice plus "missing" meaning no one was searching
  (ch 4); act 2, TIME's sixteen days against the men's own account, tested with potato arithmetic (ch 5); act 3, the
  engines' cooling water as the hidden cost of "just give us fuel" (ch 7), the propaganda both governments needed,
  why Moscow chose heroes, and how fast it ended (ch 9); close, why they lasted, 49 / 50 / 51 and the date line,
  and the 270-mile gap between the two rescue positions (ch 10).
- Weakest sourcing, flagged in the fact check for the orchestrator's call: the U-2 line ([WIKI] background only) and
  "drifted about a thousand miles" (said as the Navy's count, [DOD] alone; [RBTH] says almost 1,500).
- Packaging (title.py output, 2026-12-15, thumbnail "49 DAYS ADRIFT"):

      "4 Soviet Soldiers and the Enemy Carrier"      39 chars  100/100
        ok  39 characters, inside the 60-character desktop cut
        ok  carries a concrete figure (4)
        ok  thumbnail and title carry different words
      "1 Loaf of Bread and an Enemy Carrier"         36 chars  100/100  (same three ok lines)
      "4 Soviet Soldiers Ate Their Boots"            33 chars  100/100  (same three ok lines)
      Also run: "1960: 4 Soviet Soldiers vs the Pacific" 38 chars 100/100; "The US Navy Found 4 Soviet Soldiers"
      35 chars 100/100; "4 Soviet Soldiers, 1 Loaf, and a US Carrier" 43 chars 98/100 (mobile cut); "4 Soviet
      Soldiers Asked the US Navy for Fuel" 44 chars 98/100 (mobile cut; also close to a competitor's title); "They
      Asked the US Navy for Fuel, Not Rescue" 43 chars 80/100 (mobile cut, no number).
