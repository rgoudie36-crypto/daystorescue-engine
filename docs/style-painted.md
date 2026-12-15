# Painted documentary style (episode 6 on)

Decided 2026-12-03 (docs/decisions.md): the channel drops the stick figures. An episode is a sequence of
AI-painted cinematic frames with camera moves, particles, fact labels, maps and the day counter. Reference
test approved by the council: the Andes opening rendered as "style B". Episodes 4-5 stay in the old style
as the control.

## Pipeline

1. Script: `episodes/<ep>-script.md`, narration lines `> ...` under `## N. Chapter — DAY n` headings.
2. Plan: `python scripts/painted.py plan <script> [--lines a-b] [--voiced]` prints each line's shot
   length and how many frames it needs (3-6 s each), with the image count and cost.
3. Shot list: `episodes/<ep>-shots.yaml`, one entry per frame (format in the `scripts/painted.py`
   docstring; example: `episodes/ep06-shots.yaml`). The episode's `dashboard:` block goes in the shot list and
   is copied into the build; `pauses:` adds a silent hold after a line (the decision point's options on screen,
   example: `episodes/ep09-baalsrud-shots.yaml`).
4. Prompts: `python scripts/painted.py prompts <shot list>` prints each full prompt (scene + beat policy
   line + style suffix). Generate them (below), download each image within the hour.
5. Import and QA: `python scripts/plate_qa.py <downloads> --episode <ep> --shotlist <shot list>` trims
   letterbox bars, fits to 1280x720 JPEG q90 under `plates/<ep>/`, flags near-duplicates and writes one
   contact sheet per chapter to `out/qa/<ep>/`. A person or model then looks at every sheet (checklist
   below) and failed frames are regenerated.
6. Build: `python scripts/painted.py build <shot list> --voiced --out episodes/<ep>.yaml`; it reports
   frames outside 3-6 s, policy problems and missing plates.
7. Render: `python -m daystorescue render episodes/<ep>.yaml [--limit 45] [--stills]`.
8. ElevenLabs episodes: once the narration is final, run `python scripts/voice_pack.py pack
   episodes/<ep>.yaml` and commit `voice/<ep>/`. The publish workflow unpacks it into the cache, so CI
   renders the same narration with no key and no characters billed. Re-pack after any line changes.

## Generation

- Model: Gemini `gemini-2.5-flash-image` through Composio `GEMINI_GENERATE_IMAGE`, `aspect_ratio: 16:9`
  (returns 1344x768 PNG, often with black or white bars baked in: the importer removes them).
- Cost: about $0.04 per image. Budget a retry rate of 15-25%.
- Prompts stay under 1,000 characters. One frame per call; batch the calls in parallel.
- The download link is a presigned URL that expires after an hour: download as soon as the batch returns.

## Prompt template

    <scene: place, light, what is in frame, who (if anyone) and how they are seen>. <beat policy line>.
    Cinematic digital painting, graphic-novel documentary style, painterly brushwork, dramatic lighting,
    full-bleed widescreen frame, no text, no letters, no logos, no borders, no watermark.

The style suffix is `STYLE_SUFFIX` in `scripts/painted.py`; the beat policy lines are `BEAT_SUFFIX`. Name
real places and their look ("red-orange Navajo sandstone, layered near-vertical walls, chockstones"),
period details ("2000s handheld camcorder"), counts ("exactly one hand", "two burritos"), and say what
must not be there ("no people", "no vehicles", "no blood").

## Shot grammar

| Beat | What it shows | Default camera | Use for |
|---|---|---|---|
| `establishing` | wide landscape, people tiny or absent | `slow_push` | a new place, chapter openings, time and date |
| `environment` | the place in detail, no people | `push_in` | mood, conditions, the passing of time |
| `hands` | hands and objects only | `slow_push` | gear, food, water, tools, what someone does |
| `behind` | one figure from behind, face hidden | `push_in` | the person on the move, alone |
| `silhouette` | one figure dark against light | `tilt_up` | the hard moments, the decision |
| `map` | a real map drawn by the engine from Natural Earth (`map:`, below); painted relief maps only for old episodes | `slow_push` | where, how far |
| `title` | a dark frame behind a title card (dimmed to ~0.45) | `hold` | the hook, numbers, chapter breaks |

Camera moves (`CAMERA_MOVES` in `daystorescue/render.py`): `hold`, `slow_push`, `push_in`, `pull_out`,
`pan_left`, `pan_right`, `tilt_up`, `tilt_down`, `push_left`, `push_right`, `push_up`, `push_down`. A
shot list can also give a dict: `{push: 0.1, drift: [-60, 0]}` (zoom gained, centre travel in layout px;
negative push pulls out), plus keyed `zoom`, `cx`, `cy`, `shake`. Alternate directions between
neighbouring frames so the cut never feels like one long zoom.

Transitions: `dissolve` (0.5 s, the default between frames of a line), `cut` (hard beats: the boulder
shifts, the hand is caught, the decision), `time` (1.2 s dissolve for a time jump: night, the next day).
The first frame of a line dissolves from the last frame of the line before.

## Evidence frames: source cards and real maps (episode 9 on)

YouTube's "mass-produced or repetitive content" policy is the monetisation risk for a channel of painted
frames. Two frame types make an episode read as researched: the source on screen, and real geography. Both are
drawn by the engine (no generation, no prompt, nothing to QA) and take the place of a plate in the shot list.

**Source card** (`daystorescue/cards.py`): the real source as clean typography on an index card. Never a scan or
screenshot of anyone's page (their layout and photos are their copyright); we set the facts in our own type.

    - line: 41
      plate: ep09/030_sea        # optional: dimmed to 0.4 and blurred behind the card; without it, a dark desk
      card:
        source: Reuters          # publication, agency, court or agency report (required)
        date: 12 Jun 2013        # as published
        title: After two days trapped in freezing cold water...   # the real headline or document title (required)
        quote: "..."             # optional, verbatim, under 25 words (the builder and the renderer refuse more)
        kind: News report        # optional tag: News report, Inquiry report, Court record, Press release
        ref: reuters.com         # optional foot line: site, report number, "quoting DCN Diving's statement"

- About one per chapter, at the chapter's main claim, held 3-6 s (it fades and rises in over 0.7 s, then drifts).
- The source must be in the script's `## Sources` with its link; title, date and quote copied exactly. Shorten a
  long headline with "..." rather than rewording it. No logos or mastheads, only the name in our type.
- Over a plate it follows the frame's camera move (default `slow_push`); fact labels still sit bottom left.

**Real map** (`daystorescue/maps.py`): coastline, lakes, rivers and borders from Natural Earth, drawn in the
muted palette (slate sea with lighter shallows, ochre land, inked coast, faint graticule, paper grain), with a
scale bar and a small "Map data: Natural Earth (public domain)" credit top right.

    - line: 12
      beat: map
      map:
        center: [4.9, 6.1]       # [lat, lon] at the frame centre
        zoom_km: 600             # km across the frame width (1:10m data up to 2,500 km, 1:50m beyond)
        pins:                    # gold pin with a label panel (sub: a gold second line); appear 0.45 s apart
        - {at: [4.4, 5.6], label: Jascon-4, sub: About 30 m down}
        - {at: [5.52, 5.75], label: Warri, kind: place}     # small white dot + plain name
        route: [[5.52, 5.75], [4.4, 5.6]]                  # drawn in over route_dur (1.8 s) from route_start (0.6 s)
        distance: both           # km | mi | both | true | your own text: great-circle length at the route's middle
        distance_at: [5.0, 6.4]  # optional: put that label here when the route's middle is crowded
        labels: [{at: [5.75, 6.75], text: Niger Delta}, {at: [3.95, 4.8], text: Gulf of Guinea, kind: sea}]
        # borders, rivers, graticule, scale, credit: true by default; pin `side: left|right`; label `size`

- Use one whenever geography matters (where it happened, how far from help, the route), in place of a painted
  map. Pin positions come from a source (a report's coordinates, a named place); write "ABOUT" in any label for a
  position the sources only give roughly. Keep text out of the top-left corner (the day badge).
- Data: Natural Earth 1:10m and 1:50m vector layers (land, lakes, rivers, country borders), version 5.1.2, public
  domain (naturalearthdata.com/about/terms-of-use: no permission or credit needed; we credit it anyway).
  `make maps` fetches the GeoJSON once into `cache/maps/` (about 29 MB, gitignored, no API key); the publish
  workflow fetches it before rendering. A map frame with no data fails loudly rather than drawing empty sea.
- Tests read a tiny clipped copy in `tests/fixtures/maps/` (`python -m daystorescue.maps fixture` rebuilds it).

Demo: `episodes/demo-cards-maps.yaml` (20 s: one card, a wide and a close map of the Niger Delta);
`python -m daystorescue render episodes/demo-cards-maps.yaml`.

## Survival dashboard (the channel's signature, December 2026 on)

A compact HUD in the same place on every episode and Short: the running counter ("DAY 17", "HOUR 43") with the
date under it in gold, and one to three resource gauges (WATER, FOOD, AIR, LIGHT, HEAT, SHELTER, RATIONS ...) as
five pips each. It makes the format recognisable at a glance, and it shows research on screen: every value on it
rests on a sourced fact, written next to it in the data. Drawn by the engine (`daystorescue/dashboard.py`), so
nothing to generate or QA.

    dashboard:                  # top level of the episode YAML; off when absent (the day badge stays as before)
      strict: true              # sourced or "est." gauge values only (implied for ep09 on; see below)
      counter: DAY              # DAY or HOUR
      day1: 1972-10-13          # the date of DAY 1: each key's date is worked out (or give `date:` by hand)
      gauges: [RATIONS, SHELTER]   # at most three, capitals, eight letters or fewer, in display order
      keys:
      - at: 0                   # seconds into the episode, or words of the narration ("Day seventeen"):
        day: 11                 #   the moment the voice reaches them
        levels:
          RATIONS: {level: 0, says: "food gone within a week"}   # a quantity or state a source gives
          SHELTER: {level: 0.6, est: true}                        # our estimate: drawn with an "est." tag
        fact: "The radio news on the eleventh day [3][4]; food on board gone within about a week [10][3]"
      - {at: "Day seventeen", day: 17, fact: "Sunday night, 29 October, day 17 [1][3]"}
      - at: "pours into the plane"
        levels: {SHELTER: {level: 0.2, says: "snow fills the fuselage"}}
        fact: "An avalanche pours into the plane [1]"

Rules (`dashboard.check` refuses a block that breaks them; the publisher checks Shorts the same way):
- Every key has a `fact`: the sourced reason for what it sets, with the script's source numbers.
- The dashboard shows only quantities or states a source gives; anything else is labelled "est." or left out;
  never an unsourced percentage (decision of 15 Dec 2026). Each gauge value is one of:
  - `{level: x, says: "half a cup left"}`: x stands for what the source gives, quoted short in `says`
    (at most 40 characters and 300 px wide at panel scale 1.0: about 28 characters of ordinary text). The panel shows
    it in gold under that gauge for 2 s when the key sets it (it eases in and out; the panel grows a line).
  - `{level: x, est: true}`: our own reading. A small "est." sits right of the pips for as long as it shows.
    `says` and `est` together are allowed (a sourced state turned into a level by judgement): both are drawn.
  - `null`: hide the gauge. Leave a gauge out when the record says nothing.
  - a bare number 0-1: the old form. Episodes 1-8, the demos and the Andes Shorts keep it and still load, but
    it is refused in strict mode, which is on for a block with `strict: true`, for any episode file named ep09 or
    later (`dashboard.strict_for`), and for any Short whose `parent` is ep09 or later. Set `strict: true` anyway
    in new blocks so the rule is visible in the file.
- Gauges are qualitative levels 0-1, clamped, shown as five pips (rounded, so nothing reads more precise than the
  record). They change only at keys and hold in between; nothing drains on its own. A gauge appears only once a key
  gives it a level and `null` removes it. One pip or none turns red.
- `about: true` on a key whose day is only roughly known: the date line reads "ABOUT 3 MAR 1943".
- `hide: true` takes the panel off (cold open, aftermath); the next key with a value brings it back (0.3 s fade).
- Each key keeps what earlier keys set. No constant motion: when the counter changes it pops once (a brief scale
  and a gold flash, 0.5 s); a changing gauge slides its pips and flashes its label.
- Never a gauge that hints at what the story keeps off screen (the Andes Shorts use RATIONS, the food on board,
  which ran out within a week, and never show it refilling).

Placement on 16:9: top left at (28, 24) layout px, where the day badge sat; with a dashboard the badge is not drawn.
It stays clear of source cards (centred, from x 260), fact labels (y 556 and 612), burned captions and the map
credit (top right); `tests/test_dashboard.py` checks the largest valid panel (three "est." gauges, each with the
widest caption allowed) against all of them, on 16:9 and on Shorts. Look: dark translucent
panel, gold rule on the left, counter in white Inter Tight 900, date in gold, gauge labels in white.

Demo: `episodes/demo-dashboard.yaml` (about 24 s, no voice, Andes plates): DAY 11, the tick to DAY 17, SHELTER
falling at the avalanche, then a source card beside the panel. `python -m daystorescue render
episodes/demo-dashboard.yaml --stills`. Shorts take the same block on their queue item (docs/shorts-plan.md).

## Pace

- One new image every 3-6 seconds: 12-15 images a minute, about 200-250 for a 17-minute episode
  (about $8-10 at $0.04, plus retries). The builder warns outside 3-6 s.
- Frames per line come from the line's spoken length (`frames_for`); frame start times are fractions of
  the shot, so they follow the real voice whatever its speed.
- A few recurring images may come back (the boulder, the crack of sky) but not two in a row and never
  as the same framing: the QA hash flags near-duplicates.

## Particles per setting

| Setting | Particles |
|---|---|
| `canyon` | `dust` (motes hanging in reflected light) |
| `desert` | `haze` + `dust` |
| `snow` | `snow`; `blizzard` for storms |
| `storm` | `rain` + `flicker` |
| `fire` | `firelight` (warm, unsteady flicker) |
| `night`, `interior`, `map` | none |

Shafts of sunlight get `motes` + a light `flicker`. Particles are drawn in screen space, over the camera
move, so they read as being in front of the lens.

## Text on screen

- No text inside the paintings, ever. Every word on screen is drawn by the engine (including source cards and maps).
- Fact labels (`label`, `label2`): bottom left (y 612 and 556), gold for the main fact, appear 0.3 s into
  the frame. Short, numeric where possible ("ABOUT 1 LITRE OF WATER · 2 BURRITOS"); hedged figures keep
  "ABOUT".
- Day counter: the badge top left on every shot of a chapter with a day; the first shot of a day can
  carry `day_sub` ("SATURDAY 26 APRIL 2003"). The cold open has no day.
  An episode with a `dashboard:` block shows the survival dashboard there instead (above).
- Title cards (`title`, `subtitle`): one per chapter break at most, on a dimmed `title` frame.
- Disclosure: a small "Dramatized illustrations" note (`note` prop) bottom right for the first ~6 seconds
  of every episode. In YouTube Studio, altered or synthetic content is ticked Yes.
- Captions are not burned in; the render writes an .srt and chapters (from the `chapters` map).

## Policy (reject the frame if any fails)

1. Never several faces in close-up. Groups are wide, from behind or in shadow.
2. Real people, living or dead, are never shown with a recognisable face: hands, backs, silhouettes,
   wide shots. No likeness of the real person and no actor's likeness from a film about them.
3. Reject frames with duplicated faces or people, extra or missing fingers, extra hands, or hands that
   belong to no one.
4. Vehicles, gear and places match the references in the shot list header (the canyon's rock and shape,
   the aircraft type, the period of the equipment). Mirror a frame if that is all it takes (record it).
5. Nothing graphic: injuries are told, not shown.
6. No text, logos, signs or watermarks in the image.
7. Painted frames never carry the old stick-figure actors or crowds (`check_policy` enforces this).

## QA checklist (scripts/plate_qa.py)

Automatic: letterbox bars found and trimmed; 1280x720 JPEG; near-duplicate pairs (difference hash,
10/64 bits); every plate the shot list names exists. Manual, on each chapter's contact sheet: faces,
hands, duplicates, references, stray text. A failed frame is regenerated with a sharper prompt; two
failures of the same frame means a different beat (hands or environment instead of a figure).
