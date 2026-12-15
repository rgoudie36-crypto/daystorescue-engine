> PARKED 2026-12-15: too crowded (18 videos over 100k, 3 faceless versions in our format in the last 2 months; docs/intel/2026-12-15.md); episode 9 is now Jan Baalsrud (episodes/ep09-baalsrud-script.md).

# Episode 9 — "133 Days Alone on a Raft in the Atlantic" (working title)

Status: DRAFT (script only; no voice, no plates). Painted documentary style with evidence frames (docs/style-painted.md,
"Evidence frames"). Target ~15-18 minutes of narration (word count at the foot of this header).
Logline: A cargo ship is torpedoed in the South Atlantic and sinks in two minutes. One steward, who can barely swim,
reaches an empty raft. Ships and planes see him and leave. He is picked up off Brazil four and a half months later,
and walks ashore.

Why this story (chosen over Mauro Prosperi and Ricky Megee, 2026-12-07):
- Sources: an official citation (London Gazette), a U.S. Navy photograph caption, the U-boat loss record (uboat.net),
  three 1943 wire interviews read in full from Library of Congress newspaper scans, and his own 1978 interview. No other
  candidate has primary sources this close to the event.
- Structure: his own 1943 account gives day numbers (day 7, day 55, day 65, about day 128, day 133), so the day counter
  has real anchors, not invented ones.
- Geography: a known sinking position (0°30'N 38°45'W) and a named landing (Belém, Brazil) make a real map with a
  measurable drift.
- Nothing forces graphic content. Prosperi's story turns on a suicide attempt; Megee's account has been publicly
  questioned and would need a large share of the episode spent on the dispute.

Title candidates (run through `.claude/skills/yt-package/title.py`, 2026-12-07; full output at the end of "Notes"):
- KEEP: "133 Days Alone on a Raft in the Atlantic" + thumbnail "SHIP TURNED AWAY" (40 chars, 100/100; the number, the
  stake and the place; no word shared with the thumbnail).
- "Torpedoed, Then 133 Days Alone on a Raft" + "STILL THE RECORD" (40 chars, 100/100; leads with the cause).
- "The Man Who Lived 133 Days on a Raft" + "SHIP TURNED AWAY" (36 chars, 100/100; shortest, leads with the man).
Thumbnail options: "SHIP TURNED AWAY", "STILL THE RECORD" (3 words each; neither repeats a title word).

Story: Poon Lim (8 Mar 1918 – 4 Jan 1991), from Hainan, China, was second mess steward on the British cargo ship
Benlomond (Ben Line, Leith), sailing unescorted and in ballast from Cape Town toward Paramaribo and New York. On
23 November 1942 U-172 (Carl Emmermann) hit her with two torpedoes at 0°30'N 38°45'W; she sank in about two minutes.
Of 54 aboard, 53 died [UBN]. He was in the water about two hours, reached a raft, and lived on it alone for 133 days
[LG] until a Brazilian fishing boat picked him up off Pará, east of Salinas; he was landed at Belém on 8 April 1943
[UBN]. He received the British Empire Medal [LG], helped the U.S. Navy with survival training [NAVY][GS], became a U.S.
citizen in 1952 [GS], and worked at sea until 1983 [WIKI].

Day counting: the counter shows days elapsed since the sinking. The sinking (Monday 23 Nov 1942) has no badge; DAY 1 is
Tuesday 24 Nov; DAY 133 is Monday 5 April 1943, the date most sources give for the rescue [WIKI][GS] and the one that
fits the landing at Belém on 8 April "three days" later [UBN][AP43][GS]. Other rescue dates in the record: 4 April (Navy
caption [NAVY]) and 3 April (AP, May 1943 [AP43]). Other totals: 131 days [AP43][ES0722], 132 [UP43]. The official
figure, 133 [LG], is the one used. Day numbers inside the story come from his own 1943 account (day 7, 55, 65, about 128)
[AP43][UP43]; "about day 100" comes from his 1978 account [GS] and is said as "about".

Editorial lines:
- Poon Lim is never painted with a recognisable face: a figure from behind, hands, a small shape on a wide sea. No
  likeness from the 1943 Navy photographs.
- The 53 men who died are told with restraint: that they were aboard, that the ship went down in two minutes, that the
  men on the other raft were never found. Nothing about how.
- Nothing graphic. The birds and fish he caught are food, said plainly; no killing on screen. Left out on purpose: the
  shark story and the blood-drinking detail that appear in later retellings (Wikipedia marks the shark passage
  "citation needed"; none of the 1943 interviews or the 1978 interview mentions a shark).
- His two accounts disagree in tone: in 1943 he said he didn't pray and thought he "might just as well die" [UP43]; in
  1978 he said he never gave up hope and "did some praying" [GS]. The script gives both, dated, and does not choose.
- He believed the submarine was Italian [UP43][GS]. The loss record says U-172, a German boat [UBN]. Said once, plainly.
- The racism claim in some retellings (that ships passed him because he was Chinese) rests on a source not read here
  (Daily Telegraph, Sydney, 2018, paywalled). The script uses his own 1978 explanation instead.
- Narration word count (lines starting `> `, citation tags removed): 2,340 words; about 15:36 at 150 wpm;
  `scripts/painted.py plan` gives 18:11 with its silent timing (169 lines, 269 frames). The ship turns away at ~0:21.

---

## 0. Cold open (0:00–0:39)

> A wooden raft, about eight feet across, in the middle of the Atlantic Ocean. [WIKI][ES0722]
>
> One man is on it, and he can barely swim. [GS]
>
> A ship comes over the horizon. It comes within about a mile of him. [GS]
>
> He lights a smoke signal. [GS]
>
> Then the ship turns away. [GS]
>
> It's his first week alone. [AP43][GS]
>
> He will be out here for another four months. [LG]
>
> By the time he's found, no one will ever have survived longer on a raft at sea. [UP43][WIKI]

## 1. The Benlomond (0:39–1:57)

> November, nineteen forty-two. The South Atlantic. [UBN]
>
> The Benlomond is a British cargo ship, twenty years old, owned by the Ben Line of Leith, in Scotland. [UBN]
>
> She's sailing empty, in ballast, from Cape Town toward Paramaribo, in South America, and then on to New York. [UBN]
>
> She has no escort. [UBN]
>
> Fifty-four men are aboard. The officers are British. Most of the crew are Chinese. [UBN][UBC]
>
> Eight are gunners, carried to work the ship's guns. [UBN]
>
> One of the stewards is Poon Lim. [UBC]
>
> He's twenty-four, from Hainan, an island off the south coast of China. [WIKI][LOOK]
>
> His father taught martial arts. In nineteen thirty-six, he was sent to Hong Kong, and trained as a sailor. [WIKI]
>
> On the Benlomond, he's the second mess steward. [UBC][LG]
>
> By the twenty-third of November, they're about two weeks out of Cape Town. [GS]
>
> The ship is half a degree north of the equator. The nearest land, the coast of Brazil, is about two hundred and fifty miles away. [UBN][CALC]
>
> In the same stretch of water is a German submarine, U-172. [UBN]

## 2. Two minutes (1:57–3:58)

> Monday, the twenty-third. Around the middle of the day, two torpedoes hit the Benlomond. [UBN][GS]
>
> Poon Lim is in his cabin. He grabs his life jacket and goes to his boat station. [WIKI]
>
> Two officers and a seaman are getting a lifeboat ready to lower. [WIKI]
>
> Before they can launch it, the sea comes over the deck, and he's washed overboard. [LG][UP43][WIKI]
>
> The ship sinks in about two minutes. [UBN]
>
> It pulls him under with it. [WIKI][GS]
>
> When he comes back up, there's wreckage, and not much else. He finds a hatch board and holds on. [GS]
>
> He's lost almost all his clothes. [AP43][UP43]
>
> Then the submarine surfaces. [GS]
>
> Not far off there's another raft, with about five men on it. [GS][WIKI]
>
> He said later that the submarine took those men aboard, questioned them, and put them back on their raft. [GS]
>
> The German side of the record agrees on that much. The crew questioned survivors before they left the area. [UBN]
>
> Nobody takes Poon Lim out of the water. [GS]
>
> For years, he believed the submarine was Italian. He said so in nineteen forty-three, and again in nineteen seventy-eight. [UP43][GS]
>
> It wasn't. The loss record names it: U-172, a German boat. [UBN]
>
> The other raft drifts away. He never learned what happened to the men on it. [ES0722]
>
> Fifty-three men from the Benlomond were lost. He would be the only one found. [UBN]
>
> He's in the water for about two hours. [LG]
>
> Then, in the distance, he sees a raft with no one on it. [GS][AP43]
>
> He gets to it, and climbs aboard. [LG][GS]
>
> By now, no one else from the Benlomond is in sight. [GS]

## 3. The raft — DAY 1 (3:58–5:36)

> Day one. Tuesday, the twenty-fourth of November. [UBN]
>
> The raft is made of wood, about eight feet on a side. Accounts vary. He once put it at nine feet, and one wire report said seven. [WIKI][ES0722][UP43]
>
> It was meant to carry several men for a short time. And its stores haven't been touched. [AP43]
>
> Thirty-five years later, he could still list them. [GS]
>
> Six boxes of hard biscuit. Two pounds of chocolate. Ten cans of pemmican, a dried meat ration. Five cans of evaporated milk. A bottle of lime juice. And ten gallons of fresh water. [GS]
>
> There are flares and smoke pots for signalling, a flashlight, rope, and two paddles. [GS]
>
> And there are four poles and a canvas sheet. He ties the canvas to the poles, and it becomes a roof against the sun. [GS]
>
> It can catch rain, too. That will matter later. [GS]
>
> He has no compass and no chart. Nothing in any account says he knew where he was. [GS][AP43][UP43]
>
> With no sail and no engine, the raft goes where the wind and the current take it. [AP43][GS]
>
> So he does the one thing he can control. He rations. [ES0722]
>
> A little water. A few biscuits. Every day the same. [ES0722]
>
> The official citation, written months later, says the raft held provisions for about fifty days. [LG]
>
> That's the clock now. [LG]

## 4. The ship — DAY 7 (5:36–7:01)

> Day seven. Monday, the thirtieth of November. [AP43][UP43]
>
> A ship, a freighter, appears in the distance. [AP43][GS]
>
> He sets off the smoke pots. [GS]
>
> How close it came depends on when he was asked. A wire report in nineteen forty-three said half a mile. In nineteen seventy-eight, he said about a mile. [AP43][GS]
>
> In nineteen forty-three, he told reporters he didn't think anyone on board had seen him. [AP43][UP43]
>
> Thirty-five years later, he said the crew must have seen him. [GS]
>
> Either way, the ship turned away. [GS]
>
> He was asked why, in nineteen seventy-eight. Since it was a time of war, he said, it would have been dangerous for anyone to try to pick up just one person, not even knowing if he were a friend or enemy. [GS]
>
> He added that this was how he made himself think about it, so he wouldn't feel too disappointed. [GS]
>
> But in nineteen forty-three, weeks after his rescue, he told the United Press something harder. [UP43]
>
> After that first week, he said, he gave up hope of being rescued. [UP43]
>
> I thought I might just as well die, he said. [UP43]
>
> He didn't stop working, though. [AP43][LG]

## 5. The hook — DAY 55 (7:01–8:49)

> Day fifty-five. Sunday, the seventeenth of January, nineteen forty-three. [AP43]
>
> The food is gone. The biscuits, the chocolate, the pemmican, the milk. [AP43][NAVY]
>
> He's already been getting ready for this. [LG][GS]
>
> Asked in nineteen seventy-eight how he survived once the food ran out, his answer was three words. By planning ahead. [GS]
>
> He takes the flashlight apart and pulls out the spring. He bends it into a small fish hook. [NAVY][AP43][GS]
>
> He works a nail out of the raft's boards, and bends that into a bigger one. [AP43][UP43]
>
> He unravels a length of rope to make a fishing line. [AP43]
>
> Bait is a crumb of biscuit. Later, it's barnacles, scraped off the bottom of the raft. [LG][ES0722][GS]
>
> The small fish he catches become bait for bigger fish. [LG][GS]
>
> Some of them were big. Twenty pounds, he said in one interview. About fifty, in another. [GS][UP43]
>
> He eats them raw. At first, he said, they were hard to get down. As time went on, they tasted better and better. [UP43]
>
> Eating raw fish got to be a habit, he told a reporter, with a smile. [UP43]
>
> What he doesn't eat, he cuts into strips and hangs on the canvas, to dry in the sun. [GS]
>
> He fishes whenever he can. His catch, he said, was good. [UP43]
>
> He makes a knife from the tin of a pemmican can. [GS]
>
> And he still has water. The ten gallons are lasting longer than the food. [AP43]
>
> But not for much longer. [AP43]

## 6. No water — DAY 65 (8:49–9:47)

> Day sixty-five. Wednesday, the twenty-seventh of January. [AP43]
>
> The last of the fresh water is gone. [AP43][UP43]
>
> For five days, according to the official citation, he has none at all. [LG]
>
> Then, it rains. [LG]
>
> He catches it in the cloth cover of his life jacket. [LG]
>
> He sets the canvas roof lower at one end, so the rain runs off it into the empty water tank. [GS]
>
> From now on, the sky is his only supply. [AP43][GS]
>
> The fish drying on the canvas bring something new. Birds. [GS]
>
> They land on the raft, and he catches them. [LG][GS]
>
> Toward the end, he said, dark seabirds came to roost on the raft at night, and he took them by hand. [AP43][ES0722]
>
> They're food. And they're bait for more fish. [AP43]

## 7. The moon — DAYS 70–100 (9:47–12:10)

> He keeps track of time by the moon, counting the days from each full moon. [AP43]
>
> To fill the hours, he sings folk songs from Hainan, the island where he grew up. [AP43]
>
> Once, he falls into the sea. It's calm that day, and he manages to swim back to the raft. [AP43]
>
> He has dizzy spells, and bouts of fever. What bothered him most, he said, was the pain in his stomach. [AP43]
>
> Around the eighty-third day, he passes a mark he has no way of knowing about. [UP43][WIKI]
>
> Two months before his rescue, survivors of another torpedoed ship had been picked up after eighty-three days on a raft. That was the longest anyone knew of. [UP43][WIKI]
>
> From here on, every day is a new record. [UP43][WIKI]
>
> How did he get through it? He gave two answers, thirty-five years apart. [UP43][GS]
>
> In nineteen forty-three, he said he didn't pray. When he wasn't fishing or sleeping, he just sat. [UP43]
>
> In Washington that summer, reporters asked if he'd given up hope. His interpreter, Li Ling Ai, answered for him. No, he didn't give up hope. And, at the same time, he had no hope. It's hard to explain. [ES0722]
>
> He figured, she said, that fate would decide, and there was no use worrying. [ES0722]
>
> In nineteen seventy-eight, he told it differently. [GS]
>
> He said he thought about his parents, and his family. He went back over his boyhood on Hainan. He made plans. [GS]
>
> He said he did some praying too, but mostly he would not let himself lose hope. [GS]
>
> Both are his words. One was given through an interpreter, a few weeks off the raft. The other, half a lifetime later. [UP43][ES0722][GS]
>
> Around the hundredth day, by his later account, six planes fly over in formation. [GS]
>
> He signals. One of them comes down to look. [GS]
>
> It doesn't pick him up. The sea was too rough, he thought. [GS]
>
> I was disappointed, of course, he said. But what could I do? [GS]

## 8. Land — DAY 128 (12:10–13:11)

> Day one hundred and twenty-eight, or close to it. The last day of March. [AP43]
>
> Four months of wind and current have carried him west, toward Brazil. [UBN][CALC]
>
> On the horizon, there's a dark line. The outline of land, many miles off. [AP43]
>
> He has two paddles, but he can't move the raft toward it. [GS][AP43]
>
> Then an airplane. It flies over low, circles, and comes back. [AP43]
>
> And then it flies away. [AP43]
>
> Later, in hospital, he met the pilot. [AP43]
>
> The pilot told him he'd seen him on the first pass. But after circling, he couldn't find the raft again. [AP43]
>
> A ship in the first week. Planes around day one hundred. Now this one. [GS][AP43]
>
> On the water, a raft eight feet across is a very small thing to find twice. [WIKI][AP43]

## 9. The fishing boat — DAY 133 (13:11–14:37)

> Day one hundred and thirty-three. Monday, the fifth of April, nineteen forty-three. [WIKI][GS]
>
> He's twenty-five now. His birthday came and went on the raft, in March. [WIKI]
>
> A small Brazilian fishing boat finds him, off the coast of Pará, east of the town of Salinas, not far from the mouth of the Amazon. [UBN][WIKI][ES0722]
>
> He later said it was a family, out fishing. Other accounts say three fishermen. [GS][WIKI]
>
> They speak Portuguese. He speaks Chinese. [GS]
>
> But he said they could tell, from him and from the raft, that he'd been at sea a very long time. [GS]
>
> The only food on board is fish, with a side of beans. That's his first meal. [UP43]
>
> It's three more days before the boat reaches land. [AP43][GS]
>
> On the eighth of April, he's landed at Belém, in northern Brazil. [UBN]
>
> And he walks ashore. [AP43][GS]
>
> Not every account agrees on that, or even on the day he was found. Some put the rescue on the third or the fourth of April. The fifth fits the landing three days later. [AP43][NAVY][UBN][WIKI]
>
> What they all agree on is the total. The British government's citation put it in writing. One hundred and thirty-three days. [LG][LOOK]

## 10. After (14:37–17:29)

> In Belém, he asks for the British consul, and gives his name and the name of his ship. [GS]
>
> The consul checks. He is the only survivor of the Benlomond. [GS][UBN]
>
> He spends weeks in hospital. Four, five or six, depending on the account. [LOOK][GS][UP43]
>
> Then he's flown to Miami, and on to New York. [LOOK][GS]
>
> On the thirteenth of July, the London Gazette announces his award, the British Empire Medal. [LG]
>
> Poon Lim displayed exceptional courage, fortitude and resource, the citation says. [LG]
>
> At a ceremony in New York, the Ben Line gives him an inscribed gold watch. [LOOK]
>
> The acting British consul general calls him a living example of the toughness of the Chinese. [ES0717]
>
> At the close, the seamen in the room sing For He's a Jolly Good Fellow, and give three cheers for their Chinese shipmate. [LOOK]
>
> A week later, the United States Navy brings him to Washington. Its rescue equipment section wants to know how men survive on rafts. [ES0722][WDN0722]
>
> A Navy photograph from that week shows him with an admiral, showing how he turned the spring from a flashlight into a fish hook. [NAVY]
>
> From his drawings, he said, the Navy built a copy of his raft for survival training. [GS]
>
> He told them how he found food and water, how he kept out of the sun, and how he made his own tools. [GS]
> He tells a reporter he'd like to stay in America, because the people are so kind. [ES0722]
>
> That isn't simple. The United States lets in very few Chinese immigrants. [WIKI]
>
> Friends ask a senator, Warren Magnuson, for help. In nineteen forty-seven, he said, President Truman signed a special bill to let him apply. [GS][WIKI]
>
> He became an American citizen in nineteen fifty-two. [GS][WIKI]
>
> During the war he worked on land, at an aircraft engine plant in New Jersey. When it closed, he went back to sea. [GS][WIKI]
>
> He became a chief steward with United States Lines. [GS][WIKI]
>
> He married, and had three daughters and a son. [GS][WIKI]
>
> He retired in nineteen eighty-three. He died in Brooklyn in nineteen ninety-one, at seventy-two. [WIKI]
>
> His name went into Ripley's Believe It or Not, and into the Guinness Book of Records. [GS]
>
> People have since survived longer adrift at sea, in disabled boats. [WIKI]
>
> Alone, on a life raft, no one is known to have beaten his hundred and thirty-three days. [WIKI]

## 11. What it comes down to (17:29–18:11)

> He had a raft, a flashlight spring, a nail, and the rain. [NAVY][AP43][LG]
>
> He couldn't steer, and he could barely swim. [AP43][GS]
>
> In a straight line, he drifted nearly six hundred miles. The real path, nobody knows. [CALC][UBN]
>
> In nineteen seventy-eight, he was asked what helped him survive. [GS]
>
> Each day, he said, I told myself, maybe today someone will see me. [GS]
>
> On day seven, a ship turned away. On day one hundred and thirty-three, a fishing boat stopped. [GS][AP43]
>
> That was day one hundred and thirty-three. Next time, a different clock.

---

## Sources

Read in full (page text or newspaper OCR downloaded directly, 2026-12-07) unless marked otherwise.

[UBN] Guðmundur Helgason, "Benlomond," uboat.net, Allied ships hit by U-boats (position 0°30'N 38°45'W, grid FC 1138;
14.10 hours, 23 Nov 1942; two torpedoes; sank within 2 minutes; 54 aboard, 53 dead; landed at Belém 8 Apr 1943):
https://uboat.net/allies/merchants/ship/2462.html
[UBC] Guðmundur Helgason, "Crew list: Benlomond," uboat.net (52 named; Poon Lim, Second Mess Steward, the only one not
marked lost): https://uboat.net/allies/merchants/crews/ship2462.html
[LG] The London Gazette, issue 36091, Tuesday 13 July 1943, p. 3169, "Awarded the British Empire Medal (Civil
Division)" (the citation; read from the Gazette's own page PDF):
https://www.thegazette.co.uk/London/issue/36091/page/3169 (PDF: https://www.thegazette.co.uk/London/issue/36091/page/3169/data.pdf)
[AP43] The Associated Press, "Chinese Tells How He Lived During 131 Days On a Raft" (Miami, May 24), Springfield Weekly
Republican (Springfield, Mass.), 27 May 1943, p. 6, Library of Congress, Chronicling America:
https://www.loc.gov/resource/sn83020847/1943-05-27/ed-1/?sp=6
[UP43] John B. McDermott, United Press, "Naked Chinese Drifts 132 Days on a Raft" (Miami, May 25), The Washington Daily
News, 25 May 1943, p. 5: https://www.loc.gov/resource/sn82016181/1943-05-25/ed-1/?sp=5 — same UP text as "Chinese
Sailor Alone on Life Raft for 132 Days," Imperial Valley Press (El Centro, Calif.), 25 May 1943, p. 2:
https://www.loc.gov/resource/sn92070146/1943-05-25/ed-1/?sp=2
[ES0722] Carter Brooke Jones, "Poon Lim Tells of Patient Wait For Fate on Raft 131 Days," Evening Star (Washington,
D.C.), 22 Jul 1943, p. 8 (press interview at the Navy's Emergency Rescue Equipment Section; interpreter Li Ling Ai):
https://www.loc.gov/resource/sn83045462/1943-07-22/ed-1/?sp=8
[WDN0722] "131 Days on Raft, He Says People Here Are Kind," The Washington Daily News, 22 Jul 1943, p. 2:
https://www.loc.gov/resource/sn82016181/1943-07-22/ed-1/?sp=2
[ES0717] The Associated Press, "Chinese Afloat 133 Days Awarded British Medal" (New York, July 17), Evening Star, 17 Jul
1943, p. 4 (cross-check: medal, invitation to receive it from the King): https://www.loc.gov/resource/sn83045462/1943-07-17/ed-1/?sp=4
[WDN1028] "Lim to Be Honored" (Chungking, Oct. 28), The Washington Daily News, 28 Oct 1943, p. 17 (cross-check only):
https://www.loc.gov/resource/sn82016181/1943-10-28/ed-1/?sp=17
[LOOK] "Chinese Seaman Honored" item, The Lookout (Seamen's Church Institute of New York), vol. XXXIV no. 8, August 1943
(ceremony of Friday 16 July; gold watch from the Ben Line; "four weeks in a hospital"; New York on 26 May; reprints the
Gazette citation): https://seamenschurch-archives.org/sci/archive/files/8c9f70763cade32b3decdfac984a22ee.pdf
[NAVY] Official U.S. Navy photograph 80-G-42356, photographed 21 Jul 1943, National Archives; caption as published by the
National Museum of the U.S. Navy: https://www.flickr.com/photos/127906254@N06/27048304586/ (caption read from the
Wikimedia Commons copy: https://commons.wikimedia.org/wiki/File:80-G-42356_(27048304586).jpg)
[GS] Margie Lew, "Faith, Hope – and Survival," Gum Saan Journal (Chinese Historical Society of Southern California),
vol. 2, 1978 — question-and-answer interview with Poon Lim recorded 22 Sep 1978:
https://gumsaanjournal.com/vol2-1978-walter-uriah-lim-lim-poon/faith-hope-and-survival/
[WIKI] "Poon Lim," Wikipedia (wikitext read 2026-12-07; used for birth and death dates, the boat-station and U-boat
details it takes from George Blake, The Ben Line, Thomas Nelson, 1956, pp. 155–158, the record status, U.S. Lines
retirement in 1983 from Ruthanne Lum McCunn, Sole Survivor, Beacon Press, 1999, and the rescue position "about 9 nmi off
the coast of Pará, east of Salinas"): https://en.wikipedia.org/wiki/Poon_Lim — and "MV Zaandam" for the 83-day raft
survivors: https://en.wikipedia.org/wiki/MV_Zaandam
[CALC] Our own great-circle calculation (haversine, R = 6,371 km) from the [UBN] position to Acaraú, Ceará (2.88°S
40.12°W; 406 km / 252 mi, nearest coast) and to a pickup point about 9 nmi off Salinópolis (0.45°S 47.10°W, ABOUT;
934 km / 581 mi). Salinópolis town itself: 965 km / 600 mi.

Not read directly: George Blake, The Ben Line (1956) and McCunn, Sole Survivor (1999) — books, used only where Wikipedia
cites them, and only for details no 1943 source contradicts; The New York Times, 25 May and 17 Jul 1943 (paywalled; the
"I hope no one will ever have to break that record" quote rests on it and is not used); the Ellesmere Guardian and
Wairarapa Times-Age, 1943, on Papers Past (blocked to automated fetch); the Daily Telegraph (Sydney), 5 Apr 2018
(paywalled; source of the racism claim and the shark passage in Wikipedia; neither is used); National Geographic, 1945
(the Navy's raft reconstruction photograph; mentioned by [GS], not read).

## Evidence plan (episode 9 rule: ~1 `card:` per chapter, real `map:` where geography matters)

Field names as in docs/style-painted.md. Quotes are verbatim from the source text read; word counts in brackets (all
under 25). Plates named here are suggestions for the shot list.

Cards:

| Ch | Line (approx.) | source | date | title | quote | kind | ref |
|---|---|---|---|---|---|---|---|
| 1 | "In the same stretch of water is a German submarine, U-172." | uboat.net | 23 Nov 1942 | Benlomond | "hit by two torpedoes from U-172 and sank within 2 minutes about 750 miles east of the River Amazon, Brazil." [20] | Loss record | uboat.net, Allied ships hit by U-boats |
| 2 | "He's in the water for about two hours." | The London Gazette | 13 Jul 1943 | Awarded the British Empire Medal (Civil Division) | "After being in the water for about two hours he managed to reach a raft on which he existed alone for 133 days" [23] | Official citation | Issue 36091, page 3169 |
| 3 | "Six boxes of hard biscuit..." | Gum Saan Journal | 1978 | Faith, Hope – and Survival | "Six boxes of hardtack, 2 pounds of chocolate, 10 cans of pemmican" [11] | Interview | Chinese Historical Society of Southern California; interview of 22 Sep 1978 |
| 4 | "Thirty-five years later, he said the crew must have seen him." | Gum Saan Journal | 1978 | Faith, Hope – and Survival | "The crew must have seen me, because the ship came within a mile, but they did not pick me up." [20] | Interview | Poon Lim, answering the Society's questions |
| 5 | "He takes the flashlight apart and pulls out the spring." | U.S. Navy | 21 Jul 1943 | Official photograph 80-G-42356 | "shows Rear Admiral Julius Furer how he took the spring out of an electric light and made a fish hook" [19] | Photo caption | National Archives; National Museum of the U.S. Navy |
| 6 | "The last of the fresh water is gone." | The Associated Press | 24 May 1943 | Chinese Tells How He Lived During 131 Days On a Raft | "The food lasted for 55 days." ... "The water held out for 65 days." [12] | News report | Springfield Weekly Republican, 27 May 1943, quoting Poon Lim through an interpreter |
| 7 | "No, he didn't give up hope. And, at the same time, he had no hope." | Evening Star | 22 Jul 1943 | Poon Lim Tells of Patient Wait For Fate on Raft 131 Days | "He didn't hope and he didn't despair. He just lived on from day to day" [16] | News report | Washington, D.C.; by Carter Brooke Jones |
| 8 | "Then an airplane. It flies over low, circles, and comes back." | The Associated Press | 24 May 1943 | Chinese Tells How He Lived During 131 Days On a Raft | "An airplane flew low overhead, circled and came back, but flew away again." [13] | News report | Springfield Weekly Republican, 27 May 1943 |
| 9 | "One hundred and thirty-three days." | The Lookout | Aug 1943 | (item on the award ceremony, 16 July) | "rescued 133 days later by a fishing boat which subsequently landed him at a Brazilian port." [15] | Magazine report | Seamen's Church Institute of New York |
| 10 | "In nineteen forty-seven, he said, President Truman signed a special bill..." | Gum Saan Journal | 1978 | Faith, Hope – and Survival | "In July 1947, President Truman signed a special bill to let me apply for citizenship." [14] | Interview | Chinese Historical Society of Southern California |
| 11 | "Each day, he said, I told myself, maybe today someone will see me." | Gum Saan Journal | 1978 | Faith, Hope – and Survival | "Each day I told myself – “Maybe today someone will see me.”" [10] | Interview | Poon Lim, 22 Sep 1978 |

Card notes: card 6 joins two consecutive quoted sentences with "..." exactly as they appear (the reporter's attribution
sits between them); if the renderer prefers one sentence, use "The water held out for 65 days." Card 9's source item
has no headline of its own in the scan; use title "Seamen's Church Institute ceremony, 16 July 1943" or the quote alone.
Card 1's "750 miles east of the River Amazon" is the ship's distance from the river mouth at the sinking, not the drift
(see fact check).

Maps (`beat: map`; Natural Earth; no text top-left):

1. Ch 1, "from Cape Town toward Paramaribo..." — the voyage.
   ```yaml
   map:
     center: [-12.0, -12.0]
     zoom_km: 9000
     pins:
     - {at: [-33.92, 18.42], label: Cape Town, kind: place}
     - {at: [5.85, -55.20], label: Paramaribo, kind: place}
     - {at: [0.50, -38.75], label: Benlomond sunk, sub: 23 Nov 1942}
     route: [[-33.92, 18.42], [0.50, -38.75]]
     labels: [{at: [-15.0, -20.0], text: South Atlantic, kind: sea}, {at: [-10.0, -50.0], text: Brazil}, {at: [-20.0, 22.0], text: Africa}]
   ```
   No distance label (the ship's real track is not known; the line only joins port and position).
2. Ch 1, "The nearest land ... is about two hundred and fifty miles away." — the sinking position.
   ```yaml
   map:
     center: [-1.5, -40.5]
     zoom_km: 1400
     pins:
     - {at: [0.50, -38.75], label: Benlomond sunk, sub: "0°30'N 38°45'W"}
     - {at: [-2.88, -40.12], label: Acaraú, kind: place}
     - {at: [-3.72, -38.54], label: Fortaleza, kind: place}
     route: [[0.50, -38.75], [-2.88, -40.12]]
     distance: both          # ~406 km / 252 mi
     labels: [{at: [-5.5, -41.5], text: Brazil}, {at: [1.8, -41.5], text: Atlantic Ocean, kind: sea}, {at: [0.05, -36.4], text: Equator, size: 18}]
   ```
3. Ch 9 or 11, "In a straight line, he drifted nearly six hundred miles." — the drift.
   ```yaml
   map:
     center: [-0.4, -43.4]
     zoom_km: 1500
     pins:
     - {at: [0.50, -38.75], label: Benlomond sunk, sub: 23 Nov 1942}
     - {at: [-0.45, -47.10], label: Picked up (ABOUT), sub: 5 Apr 1943, side: left}
     - {at: [-1.455, -48.49], label: Belém, kind: place}
     - {at: [-0.613, -47.356], label: Salinópolis, kind: place}
     route: [[0.50, -38.75], [-0.45, -47.10]]
     distance: "ABOUT 580 MI IN A STRAIGHT LINE"
     labels: [{at: [-4.0, -45.0], text: Brazil}, {at: [1.6, -44.0], text: Atlantic Ocean, kind: sea}, {at: [-0.05, -49.6], text: Mouth of the Amazon, size: 18}]
   ```
   Straight line only: the drift path is not recorded. The pickup pin is "about 9 nmi off the coast of Pará, east of
   Salinas" [WIKI]; [GS] says 50 miles off Salinópolis; hence ABOUT.
4. Ch 9, "On the eighth of April, he's landed at Belém." — close map.
   ```yaml
   map:
     center: [-0.95, -47.8]
     zoom_km: 320
     pins:
     - {at: [-0.45, -47.10], label: Picked up (ABOUT), sub: 5 Apr 1943}
     - {at: [-0.613, -47.356], label: Salinópolis, kind: place}
     - {at: [-1.455, -48.49], label: Belém, sub: Landed 8 Apr 1943}
     labels: [{at: [-1.6, -47.3], text: Pará}, {at: [-0.2, -48.2], text: Atlantic Ocean, kind: sea, size: 20}]
   ```
   No route: the boat's track is unknown and a straight line would cross land.

## Dashboard plan (survival dashboard: docs/style-painted.md, "Survival dashboard")

Counter DAY with `day1: 1942-11-24` (DAY 1 = Tuesday 24 Nov, as in "Day counting" above); the engine works out each
date. Two gauges, FOOD and WATER, five pips each: 5 = the raft's stores untouched, 0 = gone. Levels are qualitative
and change only at the moments below, each resting on a row of the fact check; between them they hold (he rationed,
but no source gives amounts, so nothing drains on its own). "(about)" marks a day the record gives only roughly: the
key sets `about: true` and the date line reads "ABOUT ...". Key times are words of the narration (`at:`).

| Ch | At (narration) | Counter | FOOD | WATER | Source for the change |
|---|---|---|---|---|---|
| 0-2 | (cold open, the ship, the sinking) | hidden | - | - | The sinking (23 Nov) has no badge; DAY 1 is 24 Nov ("Day counting") |
| 3 | "Day one. Tuesday..." | DAY 1 · 24 NOV 1942 | 5 | 5 | Stores untouched, meant for several men [AP43]; his list incl. ten gallons of water [GS]; provisions for about fifty days [LG] |
| 4 | "Day seven. Monday..." | DAY 7 · 30 NOV 1942 | 5 | 5 | Day 7 [AP43][UP43]; no change: rationed [ES0722], amounts not recorded |
| 5 | "Day fifty-five. Sunday..." | DAY 55 · 17 JAN 1943 | 0 | 5 | "The food lasted for 55 days." [AP43][NAVY] |
| 5 | "His catch, he said, was good." | DAY 55 | 2 | 5 | Hooks from the flashlight spring and a nail [NAVY][AP43]; "His catch was good." [UP43] |
| 5 | "But not for much longer." | DAY 55 | 2 | 1 | The water held out ten days longer than the food [AP43] |
| 6 | "Day sixty-five. Wednesday..." | DAY 65 · 27 JAN 1943 | 2 | 0 | "The water held out for 65 days." [AP43][UP43] |
| 6 | "Then, it rains." | DAY 70 (about) · 1 FEB 1943 | 2 | 1 | Five days without water, then rain caught in the life-jacket cover [LG]; 65 + 5, so about |
| 6 | "From now on, the sky is his only supply." | DAY 70 (about) | 2 | 1 | Rain run off the canvas into the empty tank [GS][AP43]; stays low (rain only) |
| 7 | "Around the eighty-third day..." | DAY 84 (about) · 15 FEB 1943 | 2 | 1 | The 83-day record passed [UP43][WIKI]; "around", so about |
| 7 | "Around the hundredth day..." | DAY 100 (about) · 3 MAR 1943 | 2 | 1 | Six planes, by his 1978 account [GS] |
| 8 | "Day one hundred and twenty-eight..." | DAY 128 (about) · 31 MAR 1943 | 2 | 1 | "After about 128 days" [AP43] |
| 9 | "Day one hundred and thirty-three..." | DAY 133 · 5 APR 1943 | 2 | 1 | 133 days [LG]; 5 April [WIKI][GS] (conflicts in the fact check) |
| 9 | "A small Brazilian fishing boat finds him..." | DAY 133 | hidden | hidden | Picked up [UBN][WIKI]: the gauges come off (`null`), the counter stays |
| 10-11 | (After; what it comes down to) | hidden | - | - | `hide: true`: the story leaves the raft |

FOOD stays at 2 from the catch to the rescue: fish [UP43][GS] and, from about day 65, birds [LG][GS][AP43] are food,
but no source says how much, so it never climbs back. The gauges never show the sea or the fish as a measure of
health; his dizziness and fever [AP43] stay in the narration. The panel sits top left; map frames keep their text out
of that corner already, and card frames are centred clear of it.

## Fact check

Every number and date in the narration, with its source. "Conflict" rows say what was chosen and why.

| Claim in narration | Source | Notes |
|---|---|---|
| Raft about eight feet across | [WIKI] (Blake) | [ES0722] "9 feet square" (his estimate); [UP43] "seven-foot raft". Ch 3 says all three. |
| Can swim "just a little" | [GS] | "No. I could swim just a little." |
| Ship came within about a mile; first week | [GS] "within a mile", "After the first week"; [AP43] "On the seventh day ... within one-half mile" | Ch 4 gives both distances. |
| Another four months | [LG] 133 days | 133 − 7 ≈ 126 days ≈ 4 months. |
| No one had survived longer on a raft | [UP43] "unequaled in maritime history"; [WIKI] record status | |
| November 1942, South Atlantic | [UBN] | |
| Ship twenty years old; Ben Line, Leith | [UBN] completed Jan 1922 | |
| In ballast; Cape Town → Paramaribo → New York; unescorted | [UBN] route "Port Said - Capetown - Paramaribo - New York"; "unescorted" | |
| Fifty-four aboard; officers British, crew mostly Chinese | [UBN] complement 54; [UBC] names; [WIKI] | |
| Eight gunners | [UBN] "eight gunners were lost" | |
| Age twenty-four | [WIKI] born 8 Mar 1918 | 1943 reports say 25 at the time of interview (after his March birthday) [UP43][AP43][LOOK]; [GS] says 26 (wrong by its own dates). |
| Hainan; Hong Kong in 1936; father taught martial arts | [WIKI] (citing the Hainan Association of New York); [LOOK] "a native of Hainan" | |
| About two weeks out of Cape Town on 23 Nov | [GS] "15 days out of Capetown" | |
| Half a degree north of the equator; nearest land ~250 miles | [UBN] 0°30'N; [CALC] 252 mi to Acaraú | [WIKI] also says "about 250 mi north of the coast of Brazil". |
| U-172, German | [UBN] | [UP43][GS] say Italian; ch 2 says so and corrects it. |
| Monday 23 Nov 1942; around the middle of the day; two torpedoes | [UBN] 23 Nov, 14.10 hours, two torpedoes; [GS] "between 11:30 and noon" | Weekday computed. uboat.net times are as logged by the U-boat, usually German time, several hours ahead of local time at 38°W; the two accounts are compatible but the offset is not confirmed by a source, so the script says "around the middle of the day". |
| Boat station; two officers and a seaman; washed overboard | [WIKI] (Blake); [LG] "washed overboard"; [UP43] "washed overboard while trying to climb into a lifeboat" | |
| Sank in about two minutes | [UBN] "sank within 2 minutes" | |
| Pulled under; hatch board | [GS] "sucked under by the swirling waters"; "I found a hatch board"; [WIKI] "dragged underwater" | |
| Lost almost all his clothes | [AP43] "Naked, except for the lifebelt"; [UP43] | |
| Other raft, about five men; submarine questioned them | [GS] "a raft with five men on board ... took the five men in for questioning"; [WIKI] "four or five men"; [UBN] "The Germans questioned the survivors before leaving the area." | [WIKI]/Blake also say the U-boat crew laughed and waved him away; not used (book not read). |
| He never learned their fate | [ES0722] "he has never been able to learn what happened to them" | |
| Fifty-three lost; one survivor | [UBN] "53 dead and 1 survivor" | [UP43] "approximately 55"; [AP43] "54 shipmates"; the loss record is used. |
| About two hours in the water | [LG] | [UP43] "an hour and a half"; [AP43] "over an hour"; [GS] "an hour". The citation is used. |
| Day 1 = Tuesday 24 Nov | computed | |
| Stores untouched; meant for several men | [AP43] "meant to sustain several men for a short period, were intact" | |
| Six boxes hard biscuit, two pounds chocolate, ten cans pemmican, five cans evaporated milk, a bottle of lime juice, ten gallons water; flares, smoke pots, flashlight, rope, two paddles; four poles and a canvas | [GS] (his own list); matches [WIKI] (Blake, Tennent) | |
| "Thirty-five years later" | 1943 → 1978 [GS] | |
| No one else in sight | [GS] "By this time, none of his fellow crewmen were in sight." | |
| Canvas catches rain | [GS] "The awning was used to catch rain water" | |
| No sail, no engine; drifts | [AP43] "could not maneuver the raft"; [GS] stores list (paddles only) | |
| "His catch was good" | [UP43] "His catch was good." | |
| Rationed | [ES0722] "He rationed himself with water and crackers for 50 days" | |
| Provisions for about fifty days | [LG] | |
| Day 7 = Monday 30 Nov | [AP43][UP43] "seventh day"; date computed | |
| Half a mile (1943) / about a mile (1978) | [AP43] / [GS] | |
| Didn't think they saw him (1943); "must have seen me" (1978) | [AP43] "apparently those aboard never saw the raft"; [UP43] "It did not see him"; [GS] | |
| "Since it was a time of war..." | [GS] verbatim (narration reads "he said" mid-sentence) | |
| "I thought I might just as well die" | [UP43] verbatim | |
| Day 55 = Sunday 17 Jan 1943; food gone | [AP43] "The food lasted for 55 days."; [UP43] "about 55 days"; [NAVY] "enough food on it to last him for 55 days" | [GS] and [ES0722] say about 50; [LG] "provisions for about 50 days". 55 is his own 1943 figure. |
| "By planning ahead." | [GS] verbatim | |
| Flashlight spring hook; nail hook; rope line | [NAVY]; [AP43]; [UP43]; [GS] | |
| Biscuit bait; barnacles | [LG] "using biscuit for bait"; [ES0722][GS] barnacles | |
| Twenty pounds / about fifty | [GS] "quite a few 20-pounders"; [UP43] "several fish which weighed about 50 pounds" | |
| Ate raw; tasted better and better; "Eating raw fish got to be a habit" | [UP43] | OCR of the rest of that quote is garbled; only the first clause is used. |
| Strips dried on the canvas; knife from a pemmican tin | [GS] | |
| Day 65 = Wednesday 27 Jan 1943; water gone | [AP43] "The water held out for 65 days."; [UP43] | |
| Five days without water; rain caught in life-jacket cover | [LG] | |
| Canvas lower at one end into a container | [GS] "one end lower than the other to let the water run into a container" | Narration says "the empty water tank"; [AP43] "kept in the raft's container". |
| Birds drawn by drying fish; caught; dark birds roosting at night | [GS]; [LG] "caught seagulls which settled on the raft"; [AP43] "black birds roosted on the raft at night"; [ES0722] | |
| Counted days from the full moon | [AP43] | [ES0722] says he "lost track entirely"; [WIKI]'s knots-then-moons story is uncited and not used. |
| Folk songs from Hainan; fell overboard once and swam back; dizziness, fever, stomach pain | [AP43] | [GS] (1978): "No, I was very lucky to be able to keep well". |
| Eighty-three-day previous record, two months before | [UP43] "surpasses by 49 days" (132 − 49 = 83) "about two months ago"; [WIKI] Zaandam, 83 days | Narration: "around the eighty-third day" = Day 84 is the first day past it. |
| Didn't pray; "just sat" | [UP43] | |
| Interpreter Li Ling Ai; "No, he didn't give up hope..." | [ES0722] verbatim | |
| Parents, boyhood, plans; "did some praying" | [GS] | |
| About day 100; six planes; one came down; rough seas; "I was disappointed, of course, but what could I do?" | [GS] | Said as "around" / "by his later account". |
| Day 128, "or close to it"; land; plane circled; pilot in hospital | [AP43] "After about 128 days ... An airplane flew low overhead, circled and came back" | Day 128 = 31 Mar 1943, computed. |
| Two paddles | [GS] | [AP43] "could not maneuver the raft toward it". |
| Twenty-five at rescue; birthday in March on the raft | [WIKI] born 8 Mar 1918 (Day 105) | [UP43][AP43] "25". |
| Wind and current carried him west | [UBN] position vs landing; [CALC] | Direction only; no current named. |
| Day 133 = Monday 5 Apr 1943 | [WIKI]; [GS] "April 5, 1943" | Conflict: [NAVY] 4 April; [AP43] 3 April. 5 April + "three more days" = 8 April landing [UBN]. Said once in ch 9. |
| Off Pará, east of Salinas, near the Amazon mouth | [UBN] "east of Salinas"; [WIKI] "off the coast of Pará"; [ES0722] "mouth of the Amazon River" | [GS] "50 miles off the coast of Salinopolis" vs [WIKI] about 9 nmi; neither figure is said. |
| A family / three fishermen | [GS] / [WIKI] | [WDN0722] "Portuguese fishermen". |
| Fish and beans, first meal | [UP43] | |
| Three more days; landed Belém 8 April | [AP43][GS]; [UBN] | |
| Walked ashore | [AP43] "managed to walk ashore"; [GS]; [WDN0722] "could 'walk straight'" | Conflict: [WIKI] (Blake) says rescuers had to lift him off the raft; [ES0722] says he drifted to shore and walked through the surf. Ch 9 says not every account agrees. |
| 133 days total | [LG][LOOK][ES0717] | |
| Only survivor, told by the consul | [GS]; [UBN] | |
| Hospital four, five or six weeks | [LOOK] "four weeks"; [GS] "35 days"; [UP43] "45 days", [WDN0722] "a month and a half" | |
| Miami, then New York | [LOOK] (New York on 26 May); [GS] | |
| July: Navy brings him to Washington; Emergency Rescue Equipment Section | [ES0722]; [WDN0722] | |
| Navy photo with an admiral, spring hook | [NAVY] Rear Admiral Julius Furer, 21 Jul 1943 | |
| Navy built a raft from his drawings | [GS] | Supported by the Commons photo "Poon Lim and his raft ... for its Survival Training" (not cited in narration). |
| 13 July: Gazette, British Empire Medal; citation quote | [LG] | |
| New York ceremony; inscribed gold watch from the Ben Line | [LOOK] ("Friday, July 16"); [ES0717] | |
| Acting consul general: "a living example of the toughness of the Chinese" | [ES0717] (Leonard H. Leach) | Narration drops "—a toughness that bodes ill for Japan". |
| Seamen sang "For He's A Jolly Good Fellow", three cheers | [LOOK] | |
| "A week later" (Washington) | [LOOK] ceremony Fri 16 Jul; [NAVY] photographed 21 Jul; [ES0722] interview 22 Jul | |
| Told the Navy about food, water, sun, tools | [GS] "I told them about the different ways to get food and water, how to keep out of the sun, and how I made my own tools." | |
| "people are so kind" | [ES0722] verbatim ("because, he said, 'people are so kind.'") | |
| Very few Chinese immigrants admitted | [WIKI] ("the quota for Chinese immigrants had been reached") | Kept general. |
| Magnuson; Truman special bill, July 1947; citizen 1952 | [GS]; [WIKI] | |
| Aircraft engine plant in New Jersey; back to sea when it closed | [GS] "Wright Aeronautical Corporation of New Jersey"; [WIKI] Curtiss-Wright | |
| Chief steward, United States Lines | [GS] (S.S. American Lancer, 1978); [WIKI] | |
| Three daughters and a son | [GS]; [WIKI] | |
| Retired 1983; died Brooklyn 1991, aged 72 | [WIKI] (McCunn; SSDI) | |
| Ripley's Believe It or Not; Guinness Book of Records | [GS] | A 1944 Ripley's radio dramatisation is also mentioned in a syndicated column (Western News, Libby, Mont., 17 Feb 1944, LOC sn89075140); not cited in narration. |
| Longer survivals adrift in disabled boats; raft record unbeaten | [WIKI] (Mexican fishermen 2005–06; Alvarenga) | |
| Nearly six hundred miles in a straight line | [CALC] 581 mi to the ABOUT pickup point; 600 mi to Salinópolis | Wikipedia's "drifted westward about 750 miles" matches [UBN]'s "about 750 miles east of the River Amazon", which is the ship's distance from the river mouth (our calc: 778 mi to 0°, 50°W), not a drift; not used as a drift figure. |

## Notes

- Quote check, 2026-12-07: every quote in the narration and the card table was compared word for word with the
  downloaded text ([GS] web page; [LG] Gazette PDF; [UP43][AP43][ES0722] Library of Congress OCR, cross-read for OCR
  errors). Narration inserts "he said" mid-sentence in [GS] and [ES0722] quotes and reads [GS]'s "Each day I told
  myself – 'Maybe today someone will see me'" as spoken speech.
- Things the script deliberately does not claim: how he felt beyond what he said; that the U-boat crew laughed at him
  (Blake via Wikipedia only); that ships passed him because he was Chinese (Daily Telegraph 2018, not read); the shark
  (uncited in Wikipedia, absent from every primary source read); the US Navy marker buoy (uncited); the "knots in a
  rope" counting (uncited); the NYT "I hope no one will ever have to break that record" (not read in the original).
- Other conflicts not voiced: [AP43] says rescued "131 days later, on April 3"; [UP43] 132 days; [ES0722] 131; the
  Montana item of 1944 "113 days" is a misprint of a Ripley's broadcast. The Gazette's 133 is the official figure.
- Medal presentation: [ES0717] (July 1943) says he was invited to England to receive it from the King; [WDN1028] (Oct
  1943) reports him arriving in England for that; [GS] says July 1943 at Buckingham Palace. The dates disagree, so the
  narration says only that the Gazette announced the award.
- Packaging (title.py output, 2026-12-07):

      "133 Days Alone on a Raft in the Atlantic" + "SHIP TURNED AWAY"   40 chars  100/100
        ok  40 characters, inside the 60-character desktop cut
        ok  carries a concrete figure (133)
        ok  thumbnail and title carry different words
      "Torpedoed, Then 133 Days Alone on a Raft" + "STILL THE RECORD"   40 chars  100/100  (same three ok lines)
      "The Man Who Lived 133 Days on a Raft" + "SHIP TURNED AWAY"       36 chars  100/100  (same three ok lines)
      Also run: "Alone on a Raft for 133 Days" 28 chars 100/100 (too close to the ep07 title pattern);
      "133 Days on a Raft: The Record Still Stands" 43 chars 98/100 (mobile cut: "...The Record Still...").
