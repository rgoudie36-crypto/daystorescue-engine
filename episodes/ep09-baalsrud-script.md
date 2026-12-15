# Episode 9 — "70 Strangers Got Him to Sweden" (working title)

Status: DRAFT (script only; no voice, no plates, no episode YAML yet). Painted documentary style with evidence frames
(docs/style-painted.md, "Evidence frames"). Target 15-17 minutes of narration (word count at the foot of this header).
Logline: Arctic Norway, March 1943. Twelve men land on a secret mission; a German warship finds them the next day.
One swims ashore. Sixty-three days later he crosses into Sweden on a reindeer sled, unable to walk, after more than
seventy people risked their lives to move him there.

Why this story (chosen 2026-12-15 to replace Poon Lim, parked as too crowded; see "Saturation check" below):
- It is the only gap candidate that passes the views half of the rule (4 story videos over 100k; Prosperi, Hall and
  Weathers each have more than 5) without a recent faceless version that took the audience (every faceless Baalsrud
  video found from the last 60 days has under 300 views; Ada Blackjack has Atlas One at 136k one month ago).
- Day-count fit, the tie-breaker: the encyclopedia record dates the whole arc. Day 0 is the attack (30 March 1943);
  dated anchors at day 13 (night to 12 April), day 25 (24 April), day 32 (1 May), day 40 (night to 9 May), day 42
  (11 May) and day 63 (1 June, "63 days since the fight in Toftefjord") [SNL][HN].
- Sources: Store norske leksikon's biography by a historian at the Norwegian Armed Forces Museum, which lists as
  its sources Baalsrud's own 1943 report and the Haug and Karlsen Scott book; a Military History
  magazine article; the UK National Archives file of his report (catalogue). Weaker than Poon Lim's primary record:
  no contemporary press was found (a Library of Congress search turned up only 1959-62 book listings), and the two
  books were not read directly. Every claim
  below rests on [SNL] or [HN]; [WIKI] is used for background and for the conflicts.
- Nothing forces graphic content. The hard parts are named once, plainly, and left: the eleven men who did not
  survive (no detail of how), and the toes he removed himself (one sentence, no description). No recognisable faces:
  Baalsrud is painted from behind, in silhouette, or as a shape on a sled; no likeness from his photographs.
- Rival candidates: Mauro Prosperi fails on volume (13 videos over 100k) and turns on a suicide attempt; Lincoln
  Hall and Beck Weathers fail on volume (8+ and 10+) and centre on frostbite injuries; Ada Blackjack fails on recency
  (Atlas One 136k and three more faceless versions in the last 60 days) and centres on her companions' deaths;
  Ricky Megee has 3-4 over 100k but two faceless versions in the last 3 weeks, and his account has been publicly
  questioned.

Title candidates (run through `.claude/skills/yt-package/title.py`, 2026-12-15; output in "Notes"):
- KEEP: "70 Strangers Got Him to Sweden" + thumbnail "63 DAYS HUNTED" (30 chars, 100/100; the number is the angle no
  competitor uses: the helpers, not the lone hero; no word shared with the thumbnail).
- "The Only Man of 12 Who Got Out of Norway" + "63 DAYS HUNTED" (40 chars, 100/100; closer to the competitors'
  "only one of 12" framing, so second).
- "1 of 12 Escaped. 70 Strangers Carried Him" + "63 DAYS HUNTED" (41 chars, 98/100; mobile cut; "carried" overstates:
  not all seventy carried him).
Thumbnail: "63 DAYS HUNTED" (count plus one word, number in yellow, competitor style; repeats no title word). One wide
painted figure on a sled in a white valley, no face, small and alone in the frame.

Story: Jan Sigurd Baalsrud (13 Dec 1917 – 30 Dec 1988), an instrument maker from Oslo, served in Kompani Linge, the
Norwegian section of Britain's Special Operations Executive [SNL][WIKI]. On 24 March 1943 the fishing boat Brattholm
left Shetland with four Linge men and a crew of eight, under Lieutenant Sigurd Eskeland, to organise resistance groups
in Troms and prepare sabotage, Bardufoss airfield above all [SNL]. Five days later she put into Toftefjorden on
Rebbenesøya [SNL]. A local merchant they approached for help reported them; on the afternoon of 30 March the German
warship R 56 came into the fjord [SNL]. They blew up the boat; Baalsrud alone got away [SNL]. Helped by more than
seventy women and men, he reached the frozen lake at Kilpisjärvi on the Swedish border on 1 June 1943, 63 days after
the fight [SNL].

Day counting: the counter shows days since the attack. The attack (Tuesday 30 March 1943) is shown as DAY 0 only in
narration; the panel starts at DAY 1, Wednesday 31 March (`day1: 1943-03-31`), the morning he was rowed to
Ringvassøya [SNL]. DAY 63 is Tuesday 1 June 1943, the date [SNL] gives for the border, which it calls 63 days after
the fight. Days between dated anchors are worked out from the record's own intervals and marked ABOUT.

Editorial lines:
- Baalsrud is never painted with a recognisable face. Helpers are figures at a distance, from behind, or hands.
- The eleven: they were twelve; eleven did not survive; he learned it in Sweden [SNL][HN]. Nothing about how. The
  sources disagree on how many died in the fjord and how many afterwards (see fact check); the narration does not
  split them.
- The shooting: "he shot his way clear of a German patrol" [SNL]. No death on screen, no detail.
- The toes: one sentence that he removed nine of his frostbitten toes himself, with his own knife, and that we will
  leave it there [SNL][HN]. No image. No gauge hints at his feet.
- "Sources disagree" is voiced only where the record really splits: how long he lay on the mountain (ch 8), and the
  book title "We Die Alone" against his own words (ch 10). Smaller conflicts sit in the fact check.
- No feelings that are not on record. His one quoted line is "I am not the hero" [HN].
- Narration word count (lines starting `> `, citation tags removed): 2,285 words; about 15:14 at 150 wpm;
  `scripts/painted.py plan` gives 17:44 with its silent timing (163 lines, 263 frames), plus the 7 s decision pause.
  The boat blows apart at ~0:07. The decision question is at ~4:41.
- Chapters (for the description; `chapter:` on the first shot of each section when the YAML is built): 0:00 Cold
  open · 0:39 Twelve men · 2:55 Toftefjord · 4:09 Two girls on a path · 5:47 The islands · 7:27 The avalanche ·
  8:29 Hotel Savoy · 9:45 Under the snow · 12:04 Seventeen days or twenty-seven? · 13:11 The reindeer · 14:46 Why he
  lived. Times are the silent plan's; they move with the real voice.

---

## Saturation check (2026-12-15, GetAnyAPI YouTube search via Composio; spend $0.0026)

Method as docs/intel/2026-12-15.md: popular-sorted search per story, keep titles that match the story, count videos
over 100k views, list faceless versions from the last 60 days. For the winner, two more searches (relevance and a
second popular query) and three video lookups for exact upload dates. Rule (decision of 15 Dec): ≤5 videos over 100k
and no faceless version in the last 60 days; day-count fit breaks ties. Counts are a lower bound (about 20 results
per query; non-English titles that don't name the story are missed).

| Story | Queries | Story videos >100k | Faceless versions, last 60 days | Verdict |
|---|---|---|---|---|
| Jan Baalsrud | "Jan Baalsrud" (popular); "Jan Baalsrud true story" (relevance); "Norwegian commando escape Nazis 1943 survival" (popular) | **4**: Dark Docs 264k (Mar 2025), The Infographics Show 262k (2021), The Movie Recap 212k (film recap, 2022), WW2 Legends & Traitors 160k (38:45, uploaded 68 days ago by its exact date). Excluded: two film trailers (885k, 351k) | **About 15, every one under 300 views**: STRANDED — True Survival Stories 164 (22:16, 2 wk), Lone Soldier Stories 143 (35:50, 1 mo), Yazalio 284 (3 wk), The Chronovault 22 (10 d), Shadow Castaways 0 and Inked Alive 1 (2 d), and others | **Passes on volume; fails the 60-day rule literally.** Nothing in the window has reached an audience; the one that did (160k) is 68 days old. Chosen, flagged for the orchestrator |
| Mauro Prosperi | "Mauro Prosperi Sahara" (popular) | 13 (Brew 1.18M, Zem TV 1.05M at 8 mo, François Calvier 759k, Elisa True Crime 614k ...) | Серёга Етти 66k (1 mo, Russian) | Fails volume |
| Ada Blackjack | "Ada Blackjack Wrangel Island" (popular) | 4 (Mystery Bond 358k, Forgotten Weapons 245k, Atlas One 136k, Deep Sea Rahasya 103k) | **Atlas One 136k (1 mo)**, Worth Knowing Files 34k (1 mo), Der Chronist 37k and History Mystery 37k (2 mo) | Fails recency |
| Lincoln Hall | "Lincoln Hall Everest" (popular) | 8+ (Ximena Sofia Tapia 2.2M, David Snow 1.1M, Bentropi 953k, I Shouldn't Be Alive 739k and 281k, Mukzz 358k ...) | not checked (fails volume) | Fails volume |
| Beck Weathers | "Beck Weathers Everest" (popular) | 10+ incl. general 1996-disaster videos (60 Minutes Australia 7.2M, François Calvier 1.74M ...) | not checked (fails volume) | Fails volume |
| Ricky Megee | "Ricky Megee outback 71 days" (popular) | 3-4 (Back 2 Basics 965k, AF World 334k, Outdoor Disasters 293k; Bentropi 497k may be him) | Rejuvenate things 14.6k (2 wk); The Long Wait (3 wk, per the intel) | Fails recency; account questioned |

Read: no candidate passes both halves as written. Baalsrud is the only one that passes the volume half where the
60-day failures are all under 300 views; Megee's recent versions reached 10-15k, Ada Blackjack's reached 136k. If the
orchestrator reads "no faceless version" strictly, no gap story qualifies today and the list needs new candidates.
Tie-breaker in Baalsrud's favour either way: a dated 63-day arc. Spend: 8 searches and 3 video lookups, $0.0026
billed (cap $0.25). No YOUTUBE_* tools used.

---

## 0. Cold open (0:00–0:39)

> The thirtieth of March, nineteen forty-three. A fjord on an island in Arctic Norway. [SNL]
>
> A fishing boat blows apart. [SNL]
>
> Twelve men came here on it. [SNL]
>
> One of them is in the water, swimming for the shore. [SNL]
>
> He'll be the only one of the twelve to get away. [SNL][HN]
>
> Sixty-three days from now, he'll cross into Sweden lying on a sled, pulled by reindeer. [SNL]
>
> He won't walk there. [SNL]
>
> More than seventy people will risk their lives to get him across. [SNL]

## 1. Twelve men (0:39–2:55)

> His name is Jan Baalsrud. He's twenty-five, from Oslo. [SNL][WIKI]
>
> Before the war, he was an instrument maker, like his father. [SNL]
>
> In April nineteen forty, Germany invaded Norway. He fought, and when the Norwegian lines broke, he crossed into Sweden. [SNL]
>
> Sweden was neutral. Working as a courier, he was arrested, and spent five months in prison. [SNL]
>
> Then he went the long way round to Britain. A flight to Moscow, then ships, by way of India, South Africa, South America and the United States. [SNL]
>
> In October nineteen forty-one, he joined Kompani Linge, Norwegians trained by Britain's secret sabotage service. [SNL][WIKI]
>
> On the twenty-fourth of March, nineteen forty-three, a fishing boat called the Brattholm leaves Shetland, heading northeast. [SNL]
>
> She carries a crew of eight, and four Linge men under Lieutenant Sigurd Eskeland. Baalsrud is one of the four. [SNL]
>
> The operation's code name is Martin Red. [SNL]
>
> Their job: organise resistance groups in the far north of Norway, and prepare sabotage, above all against the airfield at Bardufoss. [SNL]
>
> German patrol boats are working the coast where they meant to land, so Eskeland takes them further north. [SNL]
>
> Five days out, they put into a fjord called Toftefjorden, on the island of Rebbenesøya. [SNL]
>
> They need a small boat to reach their contacts in Tromsø. So Eskeland goes to a local merchant he'd been told he could trust. [SNL]
>
> That man has died. The man who's taken over his shop won't help. [SNL]
>
> Instead, he telephones the local police. The police report the strangers to the German security police. [SNL]
>
> That call matters more than any of them know. [SNL]
>
> In the autumn of nineteen forty-two, Hitler had issued an order about men like these. [SNL]
>
> Enemy soldiers caught operating behind German lines were to be put to death. [SNL]
>
> The twelve men on the Brattholm are exactly who that order was written for. [SNL]

## 2. Toftefjord — DAY 0 (2:55–4:09)

> Tuesday, the thirtieth of March. In the afternoon, a German warship, R fifty-six, comes into the fjord. [SNL]
>
> The men set a time fuse and get off the boat. [HN]
>
> The Brattholm blows up. [SNL][HN]
>
> In the fight that follows, Baalsrud goes into the water and swims for the shore. [SNL][HN]
>
> He's lost a boot. He's soaked to the skin. [HN]
>
> A German patrol tries to cut him off. He shoots his way clear. [SNL]
>
> To get away from the men chasing him, he swims again, to the small island next door, Hersøy. [SNL]
>
> Behind him, it's over. [SNL]
>
> Of the twelve who came on the Brattholm, he's the only one who got away. [SNL][HN]
>
> None of the other eleven survived. He wouldn't learn that until he reached Sweden. [SNL][HN]
>
> We won't tell how. A memorial to them stands in Toftefjord. [WIKI]
>
> On Hersøy it's evening, and he's alone. [HN]
>
> He's far north of the Arctic Circle, with no food, no dry clothes, and one boot. [HN][CALC]

## 3. Two girls — DAY 0, evening (4:09–5:47)

> On Hersøy, one house has people living in it all year round. [SNL]
>
> And on the path that evening, two teenage girls are out for a walk. Cousins. [HN]
>
> Think about where he is. [SNL]
>
> A day or two ago, his team trusted a local man. That man called the police. [SNL]
>
> Anyone who helps him is risking their life. [SNL]
>
> So. Two girls on a path, in a country under occupation. [HN]
>
> If you were him, what would you do?
>
> A: show yourself, and ask them for help.
>
> B: stay hidden, and keep moving alone until dark.
>
*(Pause, 7 s, not narrated: the two options hold on screen; no music change.)*

> Comment A or B.
>
> Here's what the cold says. He has just swum in the Arctic sea, in March. [SNL][HN]
>
> Water carries heat away from the body about twenty-three times better than air does. [PHYS][CALC]
>
> Soaked clothing holds that water against the skin. Every hour he stays wet, outdoors, he loses heat he can't easily get back. [PHYS]
>
> Hiding costs him heat. Asking costs him trust.
>
> He asks. [HN]
>
> The girls take him home. Their family gives him food, and dry clothes, and boots. [HN][SNL]
>
> He sleeps under a roof, while they dry his uniform. [SNL]
>
> It's the first time on this journey that someone chooses to help him. It won't be the last. [SNL]

## 4. The islands — DAYS 1–8 (5:47–7:27)

> Day one. Wednesday, the thirty-first of March. [SNL]
>
> In the morning, the eldest boy of the house rows him across to Ringvassøya, a much bigger island. [SNL][HN]
>
> The plan is to find a man who can take him to the mainland. He'd left hours before. [HN]
>
> Baalsrud gets a few hours' rest. Then he has to move. [SNL]
>
> So Baalsrud walks. More than forty kilometres, across hard country, to the south side of the island. [SNL]
>
> He moves at night, and shelters by day with people willing to hide him. [HN]
>
> His goal is Sweden, about a hundred and twenty kilometres away in a straight line. [SNL]
>
> But there are fjords in the way, German checkpoints, and mountains. He can't do it alone. He needs boats, food, hiding places, and people who know the ground. [SNL]
>
> Four days after he starts out across the island, he reaches a place called Bjørneskaret. [SNL]
>
> There, a telegraph manager, Einar Sørensen, and his father row him across the sound to the mainland. [SNL]
>
> On the mainland, a farmer, Alfred Lockertsen, takes him in. He sleeps. He eats. [SNL]
>
> Lockertsen finds him a boat up the Ullsfjord, to Kjosen, near Lyngseidet. And he gives him skis and poles. [SNL]
>
> Skiing down toward the village, Baalsrud nearly runs straight into a German checkpoint. [SNL]
>
> He turns back. The only way left is up, into the mountains. [SNL]

## 5. The avalanche — DAY 9 (7:27–8:29)

> On the heights west of the Lyngen fjord, the weather turns. [SNL]
>
> Fog. Driving snow. He can't see where he's going. [SNL]
>
> Then an avalanche takes him. [SNL]
>
> It breaks one ski, and carries off the other, along with his bag of food. [HN]
>
> He survives it. The Norwegian encyclopedia's word for it is miraculous. [SNL]
>
> He keeps going, on foot, in the storm. [SNL][HN]
>
> Day nine, or close to it. Thursday, the eighth of April. [SNL][CALC]
>
> Three days after he turned away from Lyngseidet, or four after the avalanche, depending on the account, he stumbles through a door in the village of Furuflaten. [SNL][HN]
>
> It's the small farm of Marius Grønvold. [SNL]
>
> Baalsrud is snow-blind. He's completely exhausted. And he has serious frostbite. [SNL]
>
> From this day on, he never walks on his own again for the rest of this journey. [SNL][HN]

## 6. Hotel Savoy — DAY 13 (8:29–9:45)

> Grønvold hides him, and in half a week he's well enough to be moved. [SNL]
>
> First, the stretcher has to be carried past the German garrison, which is quartered in the village school. [SNL]
>
> Day thirteen. The night to Monday, the twelfth of April. [SNL]
>
> Grønvold and his friends row him across the fjord, to its empty east side. [SNL]
>
> They put him in a small outbuilding on an abandoned farm, in the valley of Revdalen. [SNL]
>
> Baalsrud gives it a name: the Hotel Savoy. [HN][WIKI]
>
> He lies there for nearly two weeks. [SNL]
>
> And in the cold, the frostbite in his feet gets worse. [SNL]
>
> Meanwhile, Grønvold builds a chain. His old schoolteacher, Ingjald Leigland, reaches a resistance man in Tromsø, Sverre Larsen, for money and supplies. [SNL]
>
> A school caretaker, Martin Jensen, builds a light sled on skis. [SNL]
>
> The plan: men from Furuflaten haul him up to the plateau above Revdalen. Men from Manndalen take him on. Then Sámi reindeer herders carry him the last and longest stretch, over the border. [SNL]

## 7. Under the snow — DAYS 25–42 (9:45–12:04)

> Day twenty-five. Saturday, the twenty-fourth of April. [HN]
>
> Grønvold and three friends, Alvin Larsen, Amandus Lillevold and Olaf Lanes, drag the sled up the mountain. [SNL]
>
> It's a hard climb, and a risky one. They reach the meeting place. [SNL]
>
> The men from Manndalen aren't there. [SNL][HN]
>
> Taking the sled back down that slope is out of the question. [SNL]
>
> So they leave him in a hollow in the snow, under a slab of rock. [SNL]
>
> In Manndalen, a small German force is searching houses. The helpers can't come. [SNL]
>
> Twice, men from Manndalen try to find him. Both times they fail. Drifting snow has covered the hollow. [SNL]
>
> Day thirty-two. Saturday, the first of May. [SNL]
>
> He's been under the snow for a week. Grønvold climbs back up, with his girlfriend, Agnethe Lanes. [SNL]
>
> He expects to find a dead man. [SNL]
>
> Baalsrud is alive. He can talk. [SNL]
>
> They leave him what supplies they can carry, and go down, and hope the Manndalen men can find the place this time. [SNL]
>
> A day later, four of them do. [SNL]
>
> A coded message goes down to the valley. The fish yarn is completed and ready to be picked up. [HN]
>
> They start east with the sled. A new storm drives them back. [SNL]
>
> By a marker stone above Manndalen, they build him a better shelter, and leave him again. [SNL]
>
> His frostbitten feet are full of sores. Here, with the knife he carried, he removed nine of his own toes, to stop the damage spreading. We'll leave it there. [SNL][HN]
>
> Day forty. The night to Sunday, the ninth of May. Six men try again for the border. Thick fog. They turn back. [SNL]
>
> Supplies keep him alive, but he's very weak now. [SNL]
>
> Day forty-two. Tuesday, the eleventh of May. They bring him down from the mountain, into a cave at the head of the valley, out of the wind. [HN][SNL]

## 8. Seventeen days, or twenty-seven (12:04–13:11)

> How long did he lie up on that mountain?
>
> It depends who's telling it. [WIKI][SNL][HN]
>
> One popular account says twenty-seven days. Another adds it up as four days buried, and five more under open sky. [WIKI]
>
> The dated record gives something in between. Up on the twenty-fourth of April, found on the first of May, down on the eleventh. [HN][SNL]
>
> That's about seventeen days. [CALC]
>
> Here's what the record does agree on. The snow that hid him from his own helpers also lay over him. [SNL]
>
> Packed snow is mostly trapped air. It carries heat away anywhere from ten to forty times more slowly than solid ice. [PHYS][CALC]
>
> A hollow under a rock, roofed with drift, is not warm. But it's far less cold than the wind outside. [PHYS]
>
> That's our reading, not a source's. But it fits the one thing everyone agrees on. A week under that snow didn't kill him. [SNL]

## 9. The reindeer — DAY 63 (13:11–14:46)

> In the cave, he waits seventeen more days. [HN]
>
> Then two Sámi brothers, Aslak and Per Thomas Baal, agree to take him across. [SNL]
>
> The Manndalen men haul the sled up onto the high plateau, to a new meeting place. [SNL]
>
> He rides in a pulk, a boat-shaped sled with no runners, pulled by reindeer. [SNL][HN]
>
> The trip to the border takes two days. [SNL]
>
> One account says a German patrol fired on them as they crossed. [HN]
>
> Day sixty-three. Tuesday, the first of June, nineteen forty-three. [SNL]
>
> The sled crosses a lake near Kilpisjärvi, still covered in ice, where the borders of Norway, Sweden and Finland meet. [SNL][CALC]
>
> Sixty-three days since the fight in Toftefjord. [SNL]
>
> In Sweden, a doctor asked him who had taken off his toes. He said he'd done it himself. [HN]
>
> The Swedish doctors saved his legs, with no further amputations. [SNL]
>
> After two months in hospital, and more time to recover, he went back to Britain that autumn. [SNL]
>
> He couldn't go back into the field yet. He trained other men instead, as a weapons instructor in Scotland, until the war ended. [SNL]
>
> In May nineteen forty-five, he came home to Norway, landing at Bergen as second in command of a group of Linge instructors, to help oversee the disarming of the German forces. [SNL]

## 10. Why he lived (14:46–17:44)

> So why did he live, when the cold and the hunt should have ended it a dozen times?
>
> Count the days. [CALC]
>
> For about nine of the sixty-three, he moved on his own: swimming, walking, skiing, until he fell through Grønvold's door. [SNL][CALC]
>
> For the other fifty-four, he was rowed, hauled, hidden, fed and carried. [SNL][CALC]
>
> More than seventy women and men did that, knowing what the occupiers did to people who helped men like him. [SNL]
>
> In nineteen fifty-five, the British writer David Howarth published the story. He called it We Die Alone. [SNL][WIKI]
>
> It's a good title. The record doesn't support it. [SNL]
>
> Think about the two kinds of people he met.
>
> One local man made one phone call, and twelve men were trapped. [SNL]
>
> More than seventy others made a different choice, again and again, for nine weeks. Rowing at night. Hauling a sled up a mountain. Climbing back to a snow hole expecting to find a body. [SNL]
>
> His survival wasn't one man's endurance. It was a chain, and every link was somebody who could have said no. [SNL][CALC]
>
> Baalsrud said it more simply, for the rest of his life. I am not the hero, he said. The people in Troms are. [HN]
>
> After the war, he went back to work in the family firm, and led Norway's association of disabled war veterans. [SNL]
>
> His own account became a Norwegian film, Ni liv, Nine Lives, in nineteen fifty-seven. [SNL]
>
> In nineteen sixty-two, to ease the long effects of what his body had been through, he moved with his family to Tenerife, and farmed fruit. [SNL]
>
> He spent his last years back in Norway. [SNL]
>
> Norway gave him the St. Olav's Medal with Oak Branch. Britain made him a Member of the Order of the British Empire. [SNL]
>
> In nineteen forty-six, he and other Linge veterans founded their own club. He was its first chairman. [SNL]
>
> He died in nineteen eighty-eight, at seventy-one. [SNL][WIKI]
>
> His ashes were buried, as he asked, in the churchyard in Manndalen. [SNL]
>
> He shares a grave with Aslak Fossvoll, one of the men of Manndalen who helped him. [WIKI]
>
> Every summer, people walk his route, over eight days and two hundred kilometres. [SNL]
>
> In Toftefjorden, the wreck of the Brattholm is still on the bottom. [SNL]
>
> He crossed it in sixty-three days. For fifty-four of them, someone else carried the weight. [SNL][CALC]
>
> That was day sixty-three. Next time, a different clock.

---

## Sources

Read in full (page text downloaded directly, 2026-12-15) unless marked otherwise.

[SNL] Frode Færøy (dr.philos. in history, Forsvarshistorisk museum / Norwegian Armed Forces Museum), "Jan Baalsrud",
Store norske leksikon, last updated 25 March 2025: https://snl.no/Jan_Baalsrud — Norwegian; translations in the
narration are ours. The article's sources: Baalsrud's own report on Operation Martin Red and the escape (SOE
archive, Norges Hjemmefrontmuseum); Tore Haug and Astrid Karlsen Scott, Jan Baalsrud og de som reddet ham
(Gyldendal, 2001); David Howarth, Ni liv (1955); Jensen, Ratvik and Ulstein, Kompani Linge II (1948).
[HN] David Saunders, "Sole Survivor: This Commando Evaded the Nazis in the Arctic for 63 Days," HistoryNet (Military
History magazine), 5 Sep 2022: https://www.historynet.com/sole-survivor-commando-evaded-nazis-arctic/
[WIKI] "Jan Baalsrud" and "Operation Martin," English Wikipedia (wikitext read 2026-12-15):
https://en.wikipedia.org/wiki/Jan_Baalsrud , https://en.wikipedia.org/wiki/Operation_Martin — used for birth and
death dates, the "Hotel Savoy" name (also [HN]), the memorial, the shared grave, the "27 days" figure, and its
quotation of Robert Kolker, "The Fugitive," New York Times Magazine, 16 Mar 2016 (Kolker not read directly; paywalled).
[PHYS] "Thermal Conductivity of Selected Materials and Gases," The Engineering ToolBox (read 2026-12-15):
https://www.engineeringtoolbox.com/thermal-conductivity-d_429.html — air 0.0262 W/m·K (25 °C), water 0.606, ice
(0 °C) 2.18, snow (below 0 °C) 0.05–0.25.
[CALC] Our own arithmetic: day numbers from 30 March 1943 = day 0; 0.606 / 0.0262 ≈ 23; 2.18 / 0.25 ≈ 9 and
2.18 / 0.05 ≈ 44 (said as "ten to forty"); 24 April to 11 May = 17 days; great-circle distances (haversine,
R = 6,371 km): Rebbenesøya (70.068 N 18.870 E) to Kilpisjärvi (69.047 N 20.797 E) 136 km / 84 mi; Ringvassøya
(69.887 N 19.173 E) to Kilpisjärvi 113 km; Shetland (Scalloway 60.137 N 1.281 W) to Rebbenesøya 1,438 km / 894 mi.
Coordinates from Wikipedia (en, no). Narration lines with no tag are the narrator's own question or framing and make no claim.

Not read directly: Howarth, We Die Alone (1955); Haug and Karlsen Scott, Defiant Courage (2001) / Jan Baalsrud og de
som reddet ham (2001); Baalsrud's 1943 report (UK National Archives HS 2/161, reference as given by [WIKI]:
http://www.nationalarchives.gov.uk/catalogue/externalrequest.asp?requestreference=HS2/161 ; catalogue not opened); Kolker, NYT Magazine 2016 (paywalled). Seen but not used: Explorersweb's "Great Survival Stories" retelling
(contradicts [SNL] on the toes and adds an unsourced bullet wound); the Nord-Troms Museum video "De reddet hans liv / They saved his life"
(YouTube, 42k views; not watched; a candidate source for a later revision).

## Evidence plan (episode 9 rule: ~1 `card:` per chapter, real `map:` where geography matters)

Field names as in docs/style-painted.md. Quotes are verbatim from the text read (Norwegian quotes carry our English
in `title`/notes only if the renderer needs it; card quotes stay in the source language where the source is
Norwegian, with our translation in brackets in this table only). Word counts in brackets, all under 25.

| Ch | Line (approx.) | source | date | title | quote | kind | ref |
|---|---|---|---|---|---|---|---|
| 1 | "That man has died. The man who's taken over his shop won't help." | Store norske leksikon | 2025 | Jan Baalsrud | "Vedkommende var imidlertid død, og etterfølgeren ville ikke hjelpe." [9] (That man, however, was dead, and his successor would not help.) | Encyclopedia biography | Frode Færøy, Norwegian Armed Forces Museum |
| 2 | "The Brattholm blows up." | Military History / HistoryNet | 2022 | Sole Survivor | "The detonation completely destroyed Brattholm" [5] | Magazine article | David Saunders |
| 3 | "The girls take him home." | Military History / HistoryNet | 2022 | Sole Survivor | "The girls took him home, where relatives provided food, dry clothes and replacement boots." [14] | Magazine article | David Saunders |
| 4 | "His goal is Sweden, about a hundred and twenty kilometres away..." | Store norske leksikon | 2025 | Jan Baalsrud | "en distanse på omkring 120 kilometer i luftlinje" [7] (a distance of about 120 km in a straight line) | Encyclopedia biography | Frode Færøy |
| 5 | "Baalsrud is snow-blind..." | Store norske leksikon | 2025 | Jan Baalsrud | "Baalsrud var da snøblind, totalt utmattet og hadde pådratt seg alvorlige frostskader." [10] | Encyclopedia biography | Frode Færøy |
| 6 | "Baalsrud gives it a name: the Hotel Savoy." | Military History / HistoryNet | 2022 | Sole Survivor | "a crude, remote hut the grateful commando nicknamed the “Hotel Savoy.”" [10] | Magazine article | David Saunders |
| 7 | "A coded message goes down to the valley." | Military History / HistoryNet | 2022 | Sole Survivor | "“The fish yarn is completed and ready to be picked up.”" [10] | Magazine article | the helpers' message, as quoted |
| 8 | "Packed snow is mostly trapped air." | The Engineering ToolBox | — | Thermal Conductivity of Selected Materials | "Snow (temp < 0 oC) 0.05 - 0.25" ... "Ice (0 oC, 32 oF) 2.18" [W/m K] | Reference table | engineeringtoolbox.com |
| 9 | "Sixty-three days since the fight in Toftefjord." | Store norske leksikon | 2025 | Jan Baalsrud | "var det gått 63 dager siden trefningen i Toftefjord og kalenderen viste 1. juni 1943" [14] | Encyclopedia biography | Frode Færøy |
| 10 | "I am not the hero, he said. The people in Troms are." | Military History / HistoryNet | 2022 | Sole Survivor | "“I am not the hero,” ... “The people in [the region of] Troms are.”" [10] | Magazine article | David Saunders, quoting Baalsrud |

Card notes: card 10 joins two quoted sentences with "..." exactly as in [HN] (the attribution sits between them).
Card 8 is a data card, no quotation marks on screen; label it "Reference data". Card 1 and 9 are in Norwegian on
screen with our English as the `title` line, or English only with "(translated)" in `kind`: renderer's choice.

Maps (`beat: map`; Natural Earth; no text top-left):

1. Ch 1, "a fishing boat called the Brattholm leaves Shetland" — the voyage.
   ```yaml
   map:
     center: [65.5, 9.0]
     zoom_km: 2200
     pins:
     - {at: [60.137, -1.281], label: Scalloway, sub: 24 Mar 1943, kind: place}
     - {at: [70.068, 18.870], label: Toftefjorden (ABOUT), sub: 29 Mar 1943}
     route: [[60.137, -1.281], [70.068, 18.870]]
     labels: [{at: [66.0, 2.0], text: Norwegian Sea, kind: sea}, {at: [64.0, 13.5], text: Norway}, {at: [64.5, 17.5], text: Sweden}]
   ```
   No distance label: the boat's real track is not known. The Toftefjorden pin is the island's coordinate, so ABOUT.
2. Ch 4, "His goal is Sweden, about a hundred and twenty kilometres away in a straight line." — the problem.
   ```yaml
   map:
     center: [69.55, 19.9]
     zoom_km: 260
     pins:
     - {at: [70.068, 18.870], label: Toftefjorden (ABOUT), sub: 30 Mar 1943}
     - {at: [69.887, 19.173], label: Ringvassøya, kind: place}
     - {at: [69.652, 18.956], label: Tromsø, kind: place}
     - {at: [69.047, 20.797], label: Kilpisjärvi, kind: place}
     route: [[69.887, 19.173], [69.047, 20.797]]
     distance: both          # ~113 km / 70 mi, matches [SNL] "about 120 km"
     labels: [{at: [69.2, 18.6], text: Norway}, {at: [68.85, 21.3], text: Sweden / Finland, size: 18}]
   ```
3. Ch 9 or 10, "He crossed it in sixty-three days." — the route by stages (straight segments between named places;
   the real paths are not drawn).
   ```yaml
   map:
     center: [69.55, 19.9]
     zoom_km: 260
     pins:
     - {at: [70.068, 18.870], label: Toftefjorden (ABOUT), sub: DAY 0}
     - {at: [69.887, 19.173], label: Ringvassøya, sub: DAY 1}
     - {at: [69.576, 20.219], label: Lyngseidet, kind: place}
     - {at: [69.441, 20.154], label: Furuflaten, sub: ABOUT DAY 9}
     - {at: [69.523, 20.539], label: Manndalen, sub: DAYS 25-61}
     - {at: [69.047, 20.797], label: Kilpisjärvi, sub: DAY 63}
     route: [[70.068, 18.870], [69.887, 19.173], [69.576, 20.219], [69.441, 20.154], [69.523, 20.539], [69.047, 20.797]]
     distance: "136 KM / 84 MI AS THE CROW FLIES"
     labels: [{at: [69.2, 18.6], text: Norway}, {at: [68.85, 21.3], text: Sweden / Finland, size: 18}]
   ```
   The route line is schematic (stage points joined straight); the distance label is the straight line start to
   end [CALC], and says so. Revdalen and the plateau are not pinned: their exact points are not in the sources read.

## Dashboard plan (survival dashboard, strict schema: docs/style-painted.md, "Survival dashboard")

Counter DAY with `day1: 1943-03-31` (DAY 1 = Wednesday 31 March; the attack, 30 March, is DAY 0 and the panel is
hidden for it). Two gauges, FOOD and SHELTER, five pips each. Neither record gives a quantity of food or a
temperature, so every level is our reading of a state the source names: values are `{level, says}` where the state
maps plainly (food carried: none; shelter: none) and `{level, says, est: true}` where turning the state into a level
is our judgement. No bare numbers, no percentages. No gauge for his feet, his sight or his strength (rule: never a
gauge that hints at what the story keeps off screen). Key times are words of the narration (`at:`).

| Ch | At (narration) | Counter | FOOD | SHELTER | Source for the change |
|---|---|---|---|---|---|
| 0-1 | (cold open; twelve men) | hidden | - | - | `hide: true` |
| 2 | "Behind him, it's over." | hidden | - | - | DAY 0 is said, not shown; no badge for the attack day ("Day counting") |
| 3 | "He asks." | hidden | - | - | the decision beat keeps the frame clean |
| 3 | "He sleeps under a roof..." | hidden | - | - | still DAY 0 (evening of 30 Mar) |
| 4 | "Day one. Wednesday..." | DAY 1 · 31 MAR 1943 | `{level: 0.6, says: "fed on Hersøy", est: true}` | `{level: 0.6, says: "a house on Hersøy", est: true}` | Food, dry clothes, boots [HN]; food and shelter in the only lived-in house [SNL] |
| 4 | "He moves at night, and shelters by day..." | DAY 1 | (holds) | `{level: 0.4, says: "hidden by day", est: true}` | Travelling at night, sheltering by day with helpers [HN] |
| 4 | "Four days after he starts out..." | DAY 5 (about) · 4 APR 1943 | (holds) | (holds) | "Fire dager senere nådde Baalsrud omsider Bjørneskaret" [SNL]; start day not given exactly, so about |
| 4 | "He sleeps. He eats." | DAY 5 (about) | `{level: 0.6, says: "fed at Snarby", est: true}` | `{level: 0.6, says: "Lockertsen's farm", est: true}` | Alfred Lockertsen, overnight, recovered [SNL] |
| 4 | "The only way left is up, into the mountains." | DAY 5 (about) | (holds) | `{level: 0.2, says: "open mountain", est: true}` | Forced into the mountains by the checkpoint [SNL] |
| 5 | "...along with his bag of food." | DAY 5 (about) | `{level: 0, says: "food bag lost"}` | `{level: 0, says: "storm, no cover"}` | Avalanche swept away a ski and the food satchel [HN]; fog and drifting snow [SNL] |
| 5 | "Day nine, or close to it." | DAY 9 (about) · 8 APR 1943 | `{level: 0, says: "food bag lost"}` | `{level: 0, says: "storm, no cover"}` | Three days after Lyngseidet [SNL]; "half a week" before the night to 12 April [SNL]; so about |
| 5 | "It's the small farm of Marius Grønvold." | DAY 9 (about) | `{level: 0.6, says: "Grønvold's farm", est: true}` | `{level: 0.8, says: "Grønvold's farm", est: true}` | Taken in at Furuflaten [SNL] |
| 6 | "Day thirteen. The night to Monday..." | DAY 13 · 12 APR 1943 | (holds) | `{level: 0.4, says: "outhouse, Revdalen", est: true}` | Night to 12 April, a small outbuilding on an abandoned farm [SNL] |
| 7 | "Day twenty-five. Saturday..." | DAY 25 · 24 APR 1943 | (holds) | (holds) | Night of 24 April, by sled to the mountain [HN] |
| 7 | "So they leave him in a hollow in the snow, under a slab of rock." | DAY 25 | `{level: 0.4, says: "left with supplies", est: true}` | `{level: 0.2, says: "snow hole under a rock", est: true}` | Snow hollow under a rock slab [SNL]; sled under a rocky overhang [HN] |
| 7 | "Day thirty-two. Saturday, the first of May." | DAY 32 · 1 MAY 1943 | `{level: 0.2, says: "a week under snow", est: true}` | (holds) | A week under the snow when Grønvold went up on 1 May [SNL]; "close to death for lack of food" [WIKI] |
| 7 | "They leave him what supplies they can carry..." | DAY 32 | `{level: 0.4, says: "fresh supplies", est: true}` | (holds) | "litt etterforsyninger" (some fresh supplies) [SNL] |
| 7 | "...build him a better shelter, and leave him again." | DAY 33 (about) · 2 MAY 1943 | (holds) | `{level: 0.4, says: "shelter by a marker stone", est: true}` | "Et døgn senere" (a day later) four men found him; a better place by a marker stone [SNL] |
| 7 | "Day forty. The night to Sunday..." | DAY 40 · 9 MAY 1943 | (holds) | (holds) | Night to 9 May, six men, fog [SNL] |
| 7 | "Day forty-two. Tuesday..." | DAY 42 · 11 MAY 1943 | (holds) | `{level: 0.6, says: "cave, out of the wind", est: true}` | 11 May, carried to a cave [HN]; better sheltered from weather and wind [SNL] |
| 8 | (seventeen days or twenty-seven) | DAY 42 | (holds) | (holds) | analysis chapter: the panel holds, no change |
| 9 | "Day sixty-three. Tuesday, the first of June..." | DAY 63 · 1 JUN 1943 | hidden | hidden | 63 days, 1 June 1943 [SNL]; the gauges come off (`null`): in Sweden, the story leaves the hunt |
| 10 | "So why did he live..." | hidden | - | - | `hide: true` |

Strict-schema keys, as they would go into the YAML (written here only; `episodes/ep09-*.yaml` is not created yet):

```yaml
dashboard:
  strict: true
  counter: DAY
  day1: 1943-03-31
  gauges: [FOOD, SHELTER]
  keys:
  - {at: 0, hide: true, fact: "Cold open and the attack day; DAY 0 is 30 Mar 1943 [SNL]"}
  - at: "Day one. Wednesday"
    day: 1
    levels:
      FOOD: {level: 0.6, says: "fed on Hersøy", est: true}
      SHELTER: {level: 0.6, says: "a house on Hersøy", est: true}
    fact: "Food, dry clothes and boots [HN]; the only lived-in house on Hersøy [SNL]"
  - at: "along with his bag of food"
    levels:
      FOOD: {level: 0, says: "food bag lost"}
      SHELTER: {level: 0, says: "storm, no cover"}
    fact: "Avalanche swept away a ski and the food satchel [HN]; fog and drifting snow [SNL]"
  - {at: "Day nine, or close to it", day: 9, about: true, fact: "Three days after Lyngseidet; half a week before the night to 12 Apr [SNL]"}
  - {at: "Day sixty-three", day: 63, levels: {FOOD: null, SHELTER: null}, fact: "63 days after Toftefjord, 1 Jun 1943 [SNL]"}
  # ... one key per row of the table above
```

`says` captions are under 40 characters (SAYS_MAX). FOOD at 0 and SHELTER at 0 turn red (one pip or none), which is
what the record says at the avalanche. FOOD never climbs above 0.6: no source gives amounts, and "fed" is not "full".

## Fact check

Every number, date and name in the narration, with its source. "Conflict" rows say what was chosen and why.

| Claim in narration | Source | Notes |
|---|---|---|
| 30 March 1943; fjord on an island in Arctic Norway | [SNL] "Om ettermiddagen 30. mars 1943 ... Toftefjorden"; Rebbenesøya | Conflict: [WIKI] says the boat was attacked on 29 March. [SNL] and [HN] say 30 March; [SNL] has them anchoring on 29 March (five days after leaving on the 24th). 30 March is used. |
| Boat blows apart | [SNL] "Karene rakk å sprenge Brattholm i luften"; [HN] | |
| Twelve men; only one got away | [SNL] eight crew + four KPL; "bare Baalsrud som klarte å unnslippe"; [HN] | |
| 63 days; into Sweden on a reindeer sled | [SNL] "63 dager", pulk and reindeer; [HN] | Conflict: [WIKI] says the Sámi took him "across Finland and into neutral Sweden" and he was collected at Kilpisjärvi; [HN] says they crossed the Swedish border. Narration: "a lake near Kilpisjärvi ... where the borders ... meet" and "In Sweden". |
| He won't walk there | [SNL] carried by sled from Furuflaten on; [HN] "the helpless Baalsrud" | |
| More than seventy people | [SNL] "Mer enn 70 kvinner og menn hadde satt liv og helse på spill" | |
| Twenty-five; from Oslo | [WIKI] born 13 Dec 1917 in Kristiania; [HN] "25-year-old" | [SNL] grew up in Oslo, moved to Kolbotn 1935. |
| Instrument maker, like his father | [SNL] | |
| April 1940; fought; crossed into Sweden | [SNL] Fossum bridge, crossed 17 April 1940 | |
| Courier; arrested; five months in prison | [SNL] sentenced to seven months, released after five | [WIKI] "convicted of espionage and expelled". |
| Moscow, then India, South Africa, South America, US; Britain | [SNL] flight to Moscow 6 May 1941; sea via India, South Africa, South America, USA; mid-October | [WIKI] lists "Soviet Union, India, Africa, Brazil and the US". |
| October 1941, Kompani Linge | [SNL] admitted 23 October 1941 | |
| 24 March 1943, Brattholm leaves Shetland, northeast | [SNL] Scalloway, "med kurs mot nordøst" | |
| Crew of eight; four Linge men; Eskeland; Baalsrud one of the four | [SNL] | [SNL] "a radio operator and two weapons instructors, one of them Baalsrud". |
| Code name Martin Red | [SNL] "kodenavnet «Martin Red»" | [WIKI] "Operation Martin (Red)". |
| Resistance groups; sabotage; Bardufoss | [SNL] | |
| Patrol boats; went further north | [SNL] | |
| Five days out; Toftefjorden on Rebbenesøya | [SNL] | |
| Merchant, dead; successor won't help; telephones police; police report to German security police | [SNL] | Conflict in the details: [WIKI] says the man had the same name as their contact and feared a German test; [HN] says they "mistakenly believed" him to be the contact. The narration uses [SNL] only. |
| Kommandobefehl, autumn 1942: death for enemy soldiers operating behind German lines | [SNL] "Adolf Hitlers «Kommandobefehl» fra høsten 1942 foreskrev dødsstraff for fiendtlige soldater som opererte bak de tyske linjene" | |
| Afternoon; R 56 | [SNL] "tyske krigsfartøyet «R 56»" | [WIKI] "Räumboot R56". |
| Time fuse; off the boat | [HN] "lighting a time-delay fuze"; "made for shore in dinghies" | |
| Into the water, swims for shore | [SNL] "iskald svømmetur"; [HN] "Having swum ashore" | |
| Lost a boot; soaked to the skin | [HN] "soaked to the skin and having lost a boot" | |
| Shoots his way clear of a patrol | [SNL] "skjøt han seg fri fra en tysk patrulje" | [HN] "killed a German officer and wounded a soldier"; [WIKI] "a German Gestapo officer". Not voiced. |
| Swims to Hersøy | [SNL] "svømte han over til den mindre naboøya Hersøy" | |
| None of the other eleven survived; learned it in Sweden | [SNL] three killed or mortally wounded, eight executed 2 April 1943; [HN] "There Baalsrud learned his team members had been tortured and executed." | Conflict: [WIKI] (Operation Martin) "one was shot at the site, ten were captured ... executed", and elsewhere "eight"; [HN] "killed one ... captured everyone else". The narration gives only the total. |
| Memorial in Toftefjord | [WIKI] | [SNL]: the wreck still lies in Toftefjorden. |
| Evening; alone | [HN] "That evening" | |
| Far north of the Arctic Circle | [CALC] Rebbenesøya 70.07° N vs the Arctic Circle ~66.56° N: about 390 km / 240 mi | [HN] says "270 miles above the Arctic Circle" for an island north of Tromsø; our calc gives ~240, so no figure is said. |
| 270 miles inside the Arctic Circle | [HN] "an island north of Tromsö, Norway, 270 miles above the Arctic Circle" | |
| One house lived in all year | [SNL] "det eneste huset på øya hvor det bodd fastboende" | |
| Two teenage girls, cousins, out for a walk | [HN] "two teenage cousins out for a walk. The girls took him home" | [SNL] does not describe how he reached the house. [Explorersweb] says he banged on a door: not used. The decision is framed as ours ("If you were him"); the record says only that he went with them. |
| Anyone who helps him is risking their life | [SNL] "satt liv og helse på spill" (risked life and health), of the helpers | No claim about penalties or rewards: none is in a source read. |
| Water conducts heat ~23x better than air | [PHYS] 0.606 vs 0.0262 W/m·K; [CALC] | Conductivity only; real heat loss in water also depends on convection. Said as "carries heat away ... better", not as a survival time. |
| Food, dry clothes, boots; dried his clothes; slept under a roof | [HN]; [SNL] "hjulpet med mat, husly og fikk tørket klærne" | |
| Day 1 = Wed 31 Mar; next morning rowed to Ringvassøya by the eldest boy | [SNL] "Neste morgen ble han rodd over"; [HN] "The eldest boy then rowed Baalsrud" | Weekday computed. |
| Man to the mainland had left hours before | [HN] "the husband of the local midwife ... had left hours earlier" | |
| A few hours' rest on Ringvassøya | [SNL] "fikk han noen timers hvile" | |
| More than forty kilometres to the south side | [SNL] "over 40 kilometer" | |
| Night travel, day shelter | [HN] | |
| Sweden ~120 km in a straight line | [SNL] "omkring 120 kilometer i luftlinje"; [CALC] Ringvassøya–Kilpisjärvi 113 km | |
| Fjords, checkpoints, mountains; needs boats, food, hiding, local knowledge | [SNL] | Paraphrase of [SNL]'s list. |
| Four days later, Bjørneskaret | [SNL] | Start point of the four days not exact; hence DAY 5 (about). |
| Einar Sørensen and his father row him across the sound | [SNL] "telegrafbestyrer Einar Sørensen og hans far rodde han over Grøtsundet" | [HN] "One sympathetic fisherman rowed him to the mainland and gave him a pair of skis" — conflicts with [SNL] (Sørensen rows; Lockertsen gives skis). [SNL] used. |
| Alfred Lockertsen; slept, ate; boat up the Ullsfjord to Kjosen near Lyngseidet; skis and poles | [SNL] | |
| Nearly ran into a checkpoint; forced up into the mountains | [SNL] | |
| Heights west of Lyngen; fog, drifting snow; avalanche; survived it "miraculously" | [SNL] "på mirakuløst vis overlevde" | |
| Broke one ski, swept away the other and his food | [HN] | |
| Kept going on foot | [SNL][HN] | |
| Day 9 = Thu 8 Apr (about) | [SNL] "Tre dager etter flukten fra Lyngseidet"; "En halv uke senere" before the night to 12 April; [CALC] | Conflict: [HN] "Four days later" (after the avalanche). Both voiced. |
| Furuflaten; Marius Grønvold's farm; snow-blind, exhausted, serious frostbite | [SNL] | [HN] "Snow-blind and starving". |
| Never walks on his own again this journey | [SNL] stretcher (båren) from Furuflaten, sled, pulk; [HN] | Inferred from every later stage being carried; said as fact because no source has him walking after Furuflaten. |
| Half a week; past the German garrison at the school | [SNL] | |
| Day 13 = night to Mon 12 Apr; across the fjord; outbuilding on an abandoned farm; Revdalen; nearly two weeks | [SNL]; [HN] "On April 12 ... east by boat across Lyngenfjord" | |
| "Hotel Savoy" | [HN][WIKI] | [WIKI] calls it "a wooden hut at Revdal". |
| Frostbite worsened | [SNL] | |
| Leigland; Sverre Larsen in Tromsø; Martin Jensen built a light sled | [SNL] | [SNL] "skolebestyrer" (headmaster) of Lyngseidet school; "his old schoolteacher" = "sin tidligere lærer". |
| Plan: Furuflaten men, Manndalen men, Sámi herders over the border | [SNL] | |
| Day 25 = Sat 24 Apr | [HN] "On the night of April 24" | [SNL] gives no date for the ascent; consistent with "nearly two weeks" from 12 April. |
| Grønvold + Alvin Larsen, Amandus Lillevold, Olaf Lanes; hard, risky climb; Manndalen men absent; can't go back down; snow hollow under a rock slab | [SNL] | [HN] "beneath a rocky overhang". |
| German force searching houses in Manndalen; twice failed to find him; drift snow covered the hollow | [SNL] | |
| Day 32 = Sat 1 May; a week under the snow; Grønvold with Agnethe Lanes; expected a dead man; alive, could talk | [SNL] "Det var blitt 1. mai og Grønvold regnet med å finne en død mann, men Baalsrud var fortsatt i live og kunne snakke." | Conflict: [HN] "four days passed before resistance members could make it back up". [SNL] used for the week; ch 8 gives the range. |
| Supplies left; a day later four Manndalen men found him | [SNL] "Et døgn senere fant fire menn fra Manndalen frem" | |
| "The fish yarn is completed and ready to be picked up." | [HN] (message sent after they found him alive) | [HN] places the message after the four-day return; placement in the sequence is approximate. |
| Started east; storm drove them back; shelter by a marker stone | [SNL] | |
| Nine toes, himself, with his own knife | [SNL] "skjære av seg hele ni av tærne med sin medbrakte lommekniv" (at the marker stone) | Conflict: [HN] says one big toe and part of another at the Revdal hut, then six more and part of a seventh in the cave; [WIKI] says the big toe at Revdal and nine on the plateau. The narration gives [SNL]'s total and place, once, with no description. |
| Day 40 = night to Sun 9 May; six men; thick fog | [SNL] | |
| Very weak; supplies kept him alive | [SNL] | |
| Day 42 = Tue 11 May; down to a cave at the head of the valley | [HN] "On May 11 the Manndalen team carried Baalsrud to lower ground and hid him in another cave"; [SNL] "en hule øverst i Manndalen" | |
| 27 days; four buried and five under open sky | [WIKI] "he was there for 27 days"; Kolker (quoted in [WIKI]) "entombed alive in snow for another four days and abandoned under open skies for five more" | **Real contradiction, voiced in ch 8.** |
| About seventeen days on the mountain | [CALC] 24 Apr [HN] to 11 May [HN] | |
| Snow conducts heat 10-40x more slowly than ice | [PHYS] ice 2.18, snow 0.05-0.25; [CALC] 9-44x, said as "ten to forty" | Rounded in the narration; the "trapped air" phrasing is explanation, not a quote. Flagged as our reading in narration. |
| Seventeen more days in the cave | [HN] "He remained there 17 days" | |
| Sámi brothers Aslak and Per Thomas Baal | [SNL] | |
| Sled hauled up to a new meeting place; pulk; reindeer | [SNL]; [HN] "a pulk—a sled without runners—drawn by reindeer" | |
| Two days to the border | [SNL] "tok to dager" | |
| German patrol fired on them | [HN] | Only [HN]; said as "one account". |
| Day 63 = Tue 1 Jun 1943; frozen lake near Kilpisjärvi | [SNL] "Da sleden med Baalsrud krysset den enda islagte innsjøen ... 1. juni 1943" | "Where the borders of Norway, Sweden and Finland meet": geography (the three-country cairn is in this area) [CALC map]. |
| Doctor asked who took off his toes; "himself" | [HN] | |
| Swedish doctors saved his legs; no further amputations | [SNL] | Conflict: hospital stay "two months" [SNL] vs "seven months in a Swedish hospital in Boden" [WIKI]. Not voiced. |
| Nine of sixty-three days on his own; fifty-four carried | [CALC] from day 9 (about) at Furuflaten [SNL] | Our analysis. "About nine" because day 9 is approximate. |
| Two months in hospital; back to Britain in autumn 1943; weapons instructor in Scotland until May 1945; Bergen, second in command of Linge instructors, disarmament | [SNL] | [WIKI] "seven months in a Swedish hospital"; "sent to Norway as an agent at his request" — conflicts with [SNL]; [SNL] used. |
| Ni liv (1957) built on his own account | [SNL] "spillefilmen Ni liv fra 1957 som bygger på Baalsruds egen beretning" | |
| Tenerife, 1962, for the late effects; fruit farm; last years in Norway | [SNL] | |
| One phone call vs seventy helpers; "a chain" | [SNL]; our analysis | Analysis line, framed as ours. |
| David Howarth, 1955, We Die Alone | [SNL][WIKI] | |
| "I am not the hero ... The people in Troms are." | [HN] | [HN] inserts "[the region of]"; the narration drops the insertion. |
| Family firm; led the disabled veterans' association | [SNL] Krigsinvalideforbundet 1957–1964; [WIKI] | |
| St. Olav's Medal with Oak Branch; MBE; Lingeklubben 1946, first chairman | [SNL]; [WIKI] | [WIKI]: the MBE was honorary. |
| Wreck still in Toftefjorden | [SNL] "I Toftefjorden ligger fortsatt restene etter skøyta" | |
| Died 1988 at seventy-one | [SNL][WIKI] 30 Dec 1988 | |
| Ashes in Manndalen churchyard, as he asked | [SNL] "Urnen ble etter eget ønske satt ned på kirkegården i Manndalen" | |
| Shares a grave with Aslak Fossvoll, a Manndalen helper | [WIKI] "Aslak Aslaksen Fossvoll (1900–1943)" | [WIKI] only; consider a second source before voicing. |
| Annual march: eight days, 200 km | [SNL] "går over åtte dager og er på 200 kilometer" | Conflict: [WIKI] "nine days", [HN] "125-mile" (201 km). [SNL] used. |
| Explosives aboard | — | Not voiced. [WIKI] "around 100 kilograms" (Jan Baalsrud) vs "8 tonnes" (Operation Martin); unresolved. |
| Length of the escape | [SNL][HN] 63 days | Not voiced: [WIKI] "approximately two months", Kolker "nine weeks", Operation Martin "three-month escape". |

## Notes

- Before recording: the shared grave (ch 10) rests on [WIKI] alone; confirm it or cut the line. Reading Haug and
  Karlsen Scott would strengthen ch 3-9 and is the first source to add.
- Quote check, 2026-12-15: [HN] quotes and [SNL] Norwegian quotes in the card table were compared with the
  downloaded text. Narration translations of [SNL] are ours and paraphrase; nothing in quotation marks is translated
  except card 1 and 9's bracketed English, which is marked as ours.
- Things the script deliberately does not claim: how he shot the German (and whom); how his companions died; the
  bullet wound to a toe (Explorersweb only); that he considered suicide (Explorersweb only); that Sweden or Finland was
  crossed first; the seaplane to Boden ([WIKI] only); any temperature, sea or air (no source read gives one).
- Decision point (once): ch 3, the two girls on the path. A/B narrated, 7 s pause, "Comment A or B" once, the
  science in two lines (about 20 s), then the reveal. The choice is framed by the narrator; [HN] records only that the
  girls took him home.
- Original analysis: "about nine days on his own feet, fifty-four carried" (ch 10, our count from [SNL]'s dates);
  the mountain duration conflict (ch 8: 27 vs 4+5 vs about 17); "We Die Alone" set against "I am not the hero" (ch
  10); snow as insulation, flagged as our reading (ch 8).
- Packaging (title.py output, 2026-12-15):

      "70 Strangers Got Him to Sweden" + "63 DAYS HUNTED"              30 chars  100/100
        ok  30 characters, inside the 60-character desktop cut
        ok  carries a concrete figure (70)
        ok  thumbnail and title carry different words
      "The Only Man of 12 Who Got Out of Norway" + "63 DAYS HUNTED"    40 chars  100/100  (same three ok lines)
      "1 of 12 Escaped. 70 Strangers Carried Him" + "63 DAYS HUNTED"   41 chars   98/100  (mobile cut: "...Carried...")
      Also run: "The Commando 70 Strangers Carried to Sweden" 43 chars 98/100 (mobile cut); "70 Strangers Risked
      Their Lives to Hide Him" 43 chars 98/100 (mobile cut); "Buried in Snow Behind Enemy Lines" 94/100 (no number);
      "He Swam Ashore Into Occupied Norway" 94/100 (no number); "Shot At, Snow-Blind, Then Carried to Sweden" 80/100;
      "The Commando Who Lay a Week Under the Snow" 80/100; "A Week Buried in Snow Behind Enemy Lines" 94/100.
