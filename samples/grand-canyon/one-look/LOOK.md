# One light: the Grand Canyon look (30 Dec 2026)

Owner on the first moving cut: right vision, but "looks like 4 different artists made it". Four council seats (art director,
phone viewer, film editor, skeptic) answered separately and agreed: the real footage sets the standard and everything else
rises to it. Nobody proposed going back to painted stills, cutouts or a narrator.

## Rules
- Luminous blue world, ONE warm light per shot: engine fire, then the town, then the sun. Light that keeps being taken away.
- Sky: real dusk cloud (park service clip 23_0944e89d) recolored. Never black.
- Plane and parachutes: simple 3D models, lit by the fire on one side and cool light on the other.
- Rim: cut from the same real clip as the reveal (08_042a6d87), so the shape that hides the lights IS the canyon at sunrise.
- Captions: one place, warm white, soft shadow, no thick outline. Amber only for the shouted order and the day count.
- Always sinking, never a slow zoom. No drawn cutouts, no filter laid over mismatched parts.
- Accuracy effort goes to the story, not to details no viewer would notice (owner, on moonlight).

## Cuts
Fire shrinks to a point, that point becomes the first town light, the rim rises over the lights, the same rock turns to
sunrise with no cut, then the river and the day count.

## Blind check
A fresh reader given the stills shuffled put them in story order unprompted and picked the plane and parachutes as the scroll
stoppers. It called the first bomber a plastic toy, the men mannequins and the town glitter: all three rebuilt since, not
rechecked blind. "Where'd they go?" was read as the two friends, so the line becomes "Where'd the lights go?" (record it).
Weakest frame: the empty canyon at night; keep it short.

The 3D scripts are not in this public repo, because the 3D tool's scripting licence is GPL. Cost so far: nothing beyond Claude.

## Fire (30 Dec, after "the fire doesn't look good")
The first flame came out pink and smooth. Now the 3D flame gives only its heat, and `comp.py` colors it: deep red edges, orange
body, yellow heart, smoke behind, sparks along the wind. The 2.5 s moving test took about 6 minutes to render, so draft at 60% size.
Then the owner saw it look wrong at the left tail: the plume ran behind the fin, was cut to a hard edge and came out the other
side. It now ends before the tail and only lights it (3D plume 9.5 long instead of 17).
