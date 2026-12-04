# Thumbnail candidates, episodes 6-8

Three thumbnails per episode for YouTube Studio's **Test & Compare**. A is the original; B and C are
cropped hard from the episode's own painted plates (no new images) so one subject fills the frame and
still reads at feed size. Living people appear only as a silhouette or from behind; nothing graphic.

Rebuild everything here, the contact sheet included: `python scripts/thumbnail.py variants`
(320x180 phone-size checks go to `out/<ep>-<v>-320.png`). The chosen one is copied to
`episodes/<ep>-thumbnail.jpg`, which is the file the publisher uploads. To run a test, upload the other
two in Studio next to it.

`sheet.jpg` shows all nine at 320x180.

title.py scores each title and thumbnail-text pairing; all nine score 100/100 (no repeated words,
three words or fewer).

## ep06: "Trapped by a Boulder for 6 Days"

| | Plate | Text | Notes |
|---|---|---|---|
| A | `ep06/35_boulder` | NOBODY KNEW | Boulder close up from below. No person, so no scale. |
| **B (chosen)** | `ep06/51_head_bowed` | TOLD NO ONE | Black silhouette, head bowed, against the bright gap beside the wedged boulders. |
| C | `ep06/117_dark_figure` | 800 LB + red arrow | Night: the boulder overhead, a moon, a dark figure in shadow. The weight is the reported figure ([LAT][CMU][NG04] in the script). |

**Why B:** it is the only one where you see a person and the boulder together, and that reads as
"trapped" at 320 px. The lit gap behind the silhouette gives the strongest contrast of the three.
"TOLD NO ONE" raises a question the title does not answer.

## ep07: "Alone on a Broken Boat for 41 Days"

| | Plate | Text | Notes |
|---|---|---|---|
| A | `ep07/120_vast` | NO MAST. NO RADIO. | Open sea; the boat is a speck. |
| **B (chosen)** | `ep07/103_tshirt_oar` | NOBODY SAW HER + red ring on the ship | From behind: she waves a red shirt on an oar at a ship on the horizon, mast stumps either side. |
| C | `ep07/076_pole_hold` | 1,500 MILES OUT | From behind: she raises the jury-rig pole between the snapped stumps. |

**Why B:** it has one clear figure, a red accent where the eye lands, and a ship that is ringed and
leaving. That makes the story a question: did they see her? ([NZH]: the ships and planes never did.)
In C the left mast stump sits under the words, so "broken boat" reads less well.

## ep08: "60 Hours Inside a Sunken Tugboat"

| | Plate | Text | Notes |
|---|---|---|---|
| A | `ep08/007_divers_descend` | THEY CAME FOR BODIES | Divers' hoses and one small lamp; no subject. |
| B | `ep08/005_back_waterline` | 4 FT OF AIR | From behind: one man up to his shoulders in a steel room, the ceiling just above. |
| **C (chosen)** | `ep08/065_curled_dark` | AIR RUNNING OUT | A curled black silhouette on a raft of mattresses, lit from above. |

**Why C:** the silhouette is the biggest, clearest shape of the three at phone size, with the
strongest light and dark contrast, and "AIR RUNNING OUT" adds a clock to the title's 60 hours. B is
the best challenger in Test & Compare. It has the more concrete number ([REU]: a bubble about four
feet high), but the figure is smaller and darker.

Note: the "Thumbnail text" line in each `episodes/<ep>-description.md` still names the A text.
