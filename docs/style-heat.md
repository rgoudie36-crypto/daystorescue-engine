# Style: Body heat (pilot)

Piloted by short-ep11-walk, 14 Jan 2027 (experiment 18 in docs/experiments.md). Not the channel's look until that test and its follow-ups say so.

"Brightness" means average perceived lightness (L*), 0 black to 100 white. `lstar()` in `daystorescue/heat.py` measures it. Targets are working choices, not proven to lift views.

## 1. Brightness follows the story
| Moment | Target |
|---|---|
| Thumbnails | 35-43 |
| Ordinary day scenes | 28-35 |
| Danger, night, lowest point | 15-25, and never two in a row |
| Safety, rescue, indoors with someone | 38-46 |

Brighten with sky, horizon, water planes, snow and window light. Never with haze. Change the time of day between scenes: dawn, noon, dusk, night.

## 2. You must see the people first
- Clothes against the ground behind them: at least 15 points of brightness apart, 20 is better.
- Two people together: at least 12 points apart from each other.
- Check at 168x94. If you cannot count the people and see what the hands do, redo it.
- Measured here: thumbnails 24 and 27; indoors, her 16 and him 33 from the wall, 17 from each other.

## 3. Faces
- Cream skin with one flat shaded side. Never a black hole, never a blank white plate.
- Turned, bowed or in profile. Eyes lowered, few lines, nobody recognisable.

## 4. The glow
- One constant glow: #ff8648 against the body, second step #d8573f outside it. Never recoloured, never dimmed.
- On living people only. A death has none. Machines, fires, windows and lettering never use it.
- It follows the body's own outline: full on the sheltered side, over the head, shoulders and chest, then thinning smoothly to nothing on the windward side. If it looks like a shifted copy of the figure, it is wrong.
- It never fills a gap between legs, under an arm or under furniture. It stops at the snow or floor line.
- No flames, points or sparks. No even sticker border. No swell past the fingertips. No rings or arcs.
- Two people share one glow while they are close. It draws back as they part.
- No dark band outside it. The dark clothes separate it from the blue.

## 5. Colour follows the story
| Moment | Palette |
|---|---|
| Alone or in danger | Blue: 0b1030, 1b2256, 26357a, 34488f, 3f57a0, 6f8cc6, b4c8e6 |
| Hope, not safe yet | Half way between blue and plum (violet) |
| Safe, with someone | Plum: 1d0a2e, 3a1748, 4d2560, 67366f, 7a3f78, b0688f, e0a9b4 |

- Warm up gradually, and only as far as the story has got.
- No teal, indoors or out. Cream #fce9cd, never pure white, for skin, snow light and lettering.
- One colour family per picture plus the glow. No gold beside it.
- Glow under about 10% of the picture. No flashing in video.

## 6. Our print, not a superhero comic
- Let shapes meet by tone. Outline only where coral or lettering needs it.
- Bent, tired poses. No heroics.

## 7. Vertical Shorts
- Draw for the area between the hook band and the captions (y 600 to about 1330) and left of the app buttons (x 910).
- Never move, rock, bob, mirror or slide a cut-out person. A person is one finished drawing that holds still. Tell walking by cutting between poses and sizes.
- What moves: the camera, easing through 3 or more separate layers, and the weather (snow at many distances, breath, a small ripple at one edge of cloth). Full 24 frames a second, never 12.
- Cut on the narration's phrases, about every 2 to 3 seconds. Hold the loneliest wide picture longest.
- The glow may swell by about 5% with each breath (3.2 seconds), no more.
- Give each picture its own camera move, 8 to 15% or a like distance, and vary the direction.
- One wind in each picture. Snow, hems, hair and loose grains share its gusts.
- Paint every layer larger than the frame so no edge shows. Check 12 frames in a row from every shot.
- Keep one person's clothes and hood the same in every picture.
- Working code: `daystorescue/heat.py` and `heat_ep11_walk.py`.

## 8. People who walk (second Short, 24 Jan 2027)
Approved by the owner on 24 Dec as the one exception to "a person holds still".
- One new drawing for every frame (24 a second), made from a posed 3D figure and flattened to our inks. Never a cut-out that slides or rocks.
- A planted foot does not move. The ground, the footprints and the sled take their timing from the same `gait.Take`.
- Weight first: sag, push, sag. Hips lead, chest a little later, head last. Coat hem and hair follow late.
- One thing goes wrong in a walk (the snow gives way once). Never an even loop.
- The baby is never shown while they walk: only the bag and its warmth.
- The 3D script stays out of this repository (Blender is GPL); the drawings in `assets/heat/ep11-sled/` are ours.
- Working code: `daystorescue/gait.py` and `heat_ep11_sled.py`.
