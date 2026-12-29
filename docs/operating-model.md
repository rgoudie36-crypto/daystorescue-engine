# How Day Count Files is run

Owner's mandate (2026-12-03): reach YouTube Partner Program status as fast as possible. The agent runs
the channel end to end with full creative freedom (style, characters, format, length) and makes the
final calls. The owner is told about larger expenses before they happen and gets status updates.

## Goal and the numbers that matter
- Partner Program: 1,000 subscribers plus 4,000 public watch hours in 12 months, or 10M Shorts views in
  90 days.
- Weekly scorecard: views by source (Shorts feed, browse, suggested, search), subscribers gained,
  watch hours, average view percentage, Shorts viewed-vs-swiped, click-through rate (owner's Reach-tab
  screenshot). Checkpoints are in docs/shorts-plan.md.

## The council (subagents, convened every few days and after each release)
| Seat | Job | Model |
|---|---|---|
| Scout | What is working now on other channels; benchmarks our videos against them | fast model |
| Critic | Attacks each episode and Short before release: facts, sensitivity, policy | strongest model |
| Viewer | Watches as a stranger, second by second: hook, pacing, clarity, drop-off. Also runs the context check below | strongest model |
| Art director | Owns the look; runs style tests against competitors | strongest model |
| Growth lead | Titles, thumbnails, Shorts, analytics, schedule | strongest model |
| Advisor | Second opinion on big decisions only: niche or format changes, spend over $25, publishing policy risk, anything hard to reverse. Gets the evidence, not the agent's conclusion | Fable 5.2 |

Seats are hired and dropped as the work needs. Reviewers get the material, not the agent's opinion, so
their reads are not anchored.
Every review ends with proposals: a seat that finds a problem also pitches a way to fix it.

### The context check ("what does that even mean?")
The owner's rule, 29 Dec 2026. It runs on every script before voicing, and again on the finished cut, for Shorts too.
- **Who:** a new Viewer each time, who has not worked on the story. They get only the script or the video: no research
  notes, no sources, no hint about what to look for.
- **What:** they list each moment where a normal person would not feel what it means: size, distance, height, food, water,
  cold, time, weight, money, odds, jobs, tools, places and special words. For each one they write what they pictured.
- **Sort each one:** *fix* if the story turns on it, *simplify* if a plainer word is enough, *leave* if it does not matter.
  Not everything needs a comparison: aim for one or two an episode, at most one in a Short.
- **A good fix** uses something most people know, and shows what it means for the people in the story. "Two spoonfuls of
  tuna" is only an amount; beside what a person normally eats in two days, it is hunger. Show it on screen if we can.
- **Then the Critic** checks each comparison like any other fact: the sum, "about" where it is a rough one, and
  above all the numbers that go in: each needs a source, not our own estimate. Compare like with like (height above sea
  level or above the ground, roof or tip, straight down or distance walked). Never make suffering sound cute.
- **Pass:** no *fix* items left, and the Viewer can say in their own words where the people are, what they have and
  what stands in their way.

### Big decisions: sealed counter-plan, bets, clean data
Adopted 2026-12-03 from the Did The AI Work? lane, which ran it first.
- **Sealed counter-plan.** For any decision that goes to the Advisor, a Counter-planner subagent builds its own
  plan from the same evidence without seeing ours. The Skeptic and the Advisor get both, labelled only A and B.
- **Every decision is a bet.** It names one metric, a number and a date (e.g. "Shorts impressions > 1,000/week
  by 15 Dec"). Bets are logged in docs/experiments.md and scored on their date. Once each side has 6 scored bets,
  the track record (orchestrator vs Counter-planner) breaks ties. A habit behind 2 misses in a row gets a
  written lesson in docs/decisions.md.
- **Audit the data first.** Before a decision rests on analytics, check the pull for duplicate rows, overlapping
  date ranges and Shorts counted twice (the other lane found 23% double-counting in its social data).

## The loop
1. Measure (weekly analytics plus the Reach screenshot).
2. Decide 2-3 experiments, each with one change, a success metric and a decision date.
3. Ship them (episodes, Shorts, packaging).
4. Keep what wins, drop what doesn't; record both in docs/experiments.md and docs/decisions.md.

## Standing rules
- Real events only, sourced; on-screen quotes verified word for word; nothing graphic.
- No paid promotion, bought views or link-dropping.
- Small costs (a few dollars of images) are decided by the agent and logged; larger or recurring
  costs are put to the owner first.
- Public repo: no secrets, nothing about the owner.
