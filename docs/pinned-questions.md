# Pinned questions (council review 19 Dec 2026)

Each episode's pinned comment is meant to hold the sources list (checked 22 Dec: none had been posted on
eps 4-8; posted that day). Add the question as the **first line** of
that same comment (one pin slot per video), once the episode is public. Rules from the council:

- All of eps 9-13 get one, so both arms of experiment 16 are treated the same. No subscribe ask in the
  question or in replies, on any episode.
- Reply to comments within about a day, the same way on every episode.
- ep11 involves a living family with a child: keep the talk about the plan, not the parents; hold for
  review or remove comments that blame them.
- Not on Shorts until experiment 17 closes (it would confound that test).

| Episode | Public | Question (first line of the pinned sources comment) |
|---|---|---|
| ep09, 70 Strangers Got Him to Sweden | 22 Dec | Hunted after Toftefjord, Baalsrud sees two girls on a path. A: show yourself and ask for help, or B: stay hidden? |
| ep10, 4 Soviet Soldiers and the Enemy Carrier | 25 Dec | Seven weeks adrift, a US carrier overhead. A: get in the sling, or B: ask for fuel and food and sail home yourselves? |
| ep11, Why Did a Family of 3 Leave Their Truck? | 28 Dec | Day five, food nearly gone. The rule says stay with the vehicle. A: stay with the truck, or B: walk out for help? |
| ep12, Why Did 8 Men Untie Their Rafts? | 31 Dec | Day 20, planes have flown past for three days. A: stay tied together and wait, or B: untie the rafts and spread out? |
| ep13, Why Did 3 Survivors Leave the Wreck? | 3 Jan | The morning after the crash. A: stay at the wreck, where a search starts, or B: climb down to the clearing to be seen? |

## How to post the sources comment
The owner approved this on 22 Dec for eps 4-13. The agent posts; the owner pins (the API cannot pin).
1. Check the video is public. A scheduled video reports "comments are disabled"; if a public one does, tell the owner.
2. List its comments (YOUTUBE_LIST_COMMENT_THREADS2). Skip if one already contains "Sources for this episode".
3. Text: the question from the table, a blank line, then the block between the two `---` lines under
   "Pinned comment" in `episodes/epNN-description.md`, word for word.
4. Post once (YOUTUBE_POST_COMMENT), list again to confirm, then send the owner
   `https://www.youtube.com/watch?v=<video>&lc=<comment id>` to pin.
5. If the API quota is used up (seen on 22 Dec at 03:54 and 17:15 UTC), nothing was posted. Schedule one retry for
   08:07 UTC the next day, just after the reset. If that fails too, give the owner the text to paste.

Posted 22 Dec: eps 4, 5, 6, 7 and 8 (sources only; ep07's starts with the "nearest land" correction).
Posted 23 Dec: ep09 (question + sources).
Posted 26 Dec: ep10 (question + sources; the 25 Dec try hit the quota).
Posted 29 Dec 08:08 UTC: ep11 (question + sources), comment UgyldlOP1RnT2PIco-14AaABAg, confirmed by listing: 2,642 characters, the only comment on the video.
Posted 1 Jan 08:07 UTC: ep12 (question + sources), comment Ugzq1odvK-YdF-X8k1t4AaABAg. Owner asked to pin it.

The quota is usually gone by the 17:00 UTC publish, so comments go up at 08:07 UTC the next day: ep12 on 1 Jan, ep13 on 4 Jan.

## Channel trailer
The council (Scout) found the trailer slot still exists but plays once, to non-subscribers, on a page
that gets about 87 visits in 28 days. So no custom cut for now: set the best-holding existing episode,
"Trapped by a Boulder" (ep06, 72% average viewed), as the trailer for people who haven't subscribed, and put
the "Survival, Day by Day" playlist first on the home tab. A 40-45 s text-card cut (Viewer's shot list,
in the 19 Dec decisions row) is parked until channel-page traffic grows.
