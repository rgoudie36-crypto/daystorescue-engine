#!/bin/bash
# The Shorts cut so far: episode, segments (whole sentences, inside one scene), hook, output, crop_x.
set -e
cd "$(dirname "$0")/.."
s() { python3 scripts/shorts.py "$@"; }
s ep01-chile-mine "159.84-192.61" "THE NOTE CAME UP ON DAY 17" out/shorts/ep01-note.mp4 0.5
s ep01-chile-mine "105.95-139.30" "FOOD FOR 2 DAYS. 33 MEN." out/shorts/ep01-ration.mp4 0.5
s ep01-chile-mine "305.52-340.71" "33 MEN. ONE CAPSULE." out/shorts/ep01-capsule.mp4 0.5
s ep02-adrift "0.6-20.49" "ALONE ON A RAFT FOR 76 DAYS" out/shorts/ep02-coldopen.mp4 0.5
s ep02-adrift "119.01-155.95" "HE LIVED ON WHAT SWAM BELOW HIM" out/shorts/ep02-fish.mp4 0.5
s ep02-adrift "197.74-232.42" "THE BIRDS THAT SAVED HIM" out/shorts/ep02-birds.mp4 0.5
s ep03-amazon "0.6-16.71,200.46-215.40" "LOST IN THE AMAZON AT 13" out/shorts/ep03-lostfound.mp4 0.5
s ep03-amazon "102.22-116.97,132.12-150.67" "4 KIDS. 16 DAYS. JUST FOOTPRINTS." out/shorts/ep03-search.mp4 0.5
