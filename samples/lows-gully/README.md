# Low's Gully look sample (28 Dec 2026)

A 21-second, 16:9 test of "real evidence plus drawings" in the Body heat colours: a map, the real Mount Kinabalu drawn as
flat inks, a route line, and a board of ten figures that shows who is out and who is missing. Not published.

- Terrain: Copernicus DEM GLO-30, free for commercial use with this credit: "Produced using Copernicus WorldDEM-30 (c) DLR
  e.V. 2010-2014 and (c) Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA;
  all rights reserved." The older SRTM data has holes at the gorge: don't use it here.
- To rebuild: save tile `Copernicus_DSM_COG_10_N06_00_E116_00_DEM` (bucket copernicus-dem-30m) as `cop.npy` here, run
  `python -m daystorescue.maps fetch`, `mkdir fr`, then `python scene.py K 4` for K = 0 to 3 from this folder.
- The route south of the summit and the five lights are approximate. Check both against the books before any real use.
- Figures: drawn by the image model as plain silhouettes, nobody's likeness. The code removes a rifle no source mentions.
- `v2.py` is the 31-second version with scale: the summit height as a skydiver's jump height, then the drop measured in
  Empire State Buildings (1,250 ft to the roof) drawn at true size for that distance. Run `scene.py` first, then
  `mkdir fr2` and `python v2.py K 4` for K = 0 to 3; the last two shots reuse the frames in `fr`, 9.9 seconds later.
  The 5,600 ft drop is measured from the terrain data to where we placed the lights, so it is approximate too.
- **Do not reuse the 5,600 ft or 4½ towers.** They rest on our guess of where the group stopped. See docs/decisions.md, 29 Dec.
- `v4.py` (29 Dec) is the version made after the council: 33 seconds, opens on "10 went in, 5 got out", drawn scenes with
  people between the map and the mountain, forest on the slopes. Needs `cop.npy` and `scene.py` as above. "Over 4 Empire
  State Buildings" now rests on a reported gorge depth of 1,800 m (KajoMag, 2019), not on our guess; "between two giant
  waterfalls", no radio and no finishing date are from the same article. Check all of it in the books before real use.
- `v7.py` and `mix7.py` (29 Dec) are the draft after the council debate: 40 seconds, painted scenes (`p6/`) with the flat map,
  route line, towers, line-up and day counter. It reads `v4.py` and `p4/`; the voice clips are not in git. Source for the words
  is KajoMag (2019): SOS in pebbles on a boulder in a river, two giant waterfalls, "a point of no return", a ten-day trip, no
  radio or flares, no finishing date given. Day 33 (found 25 Mar, started 21 Feb) comes from our earlier notes. The pictures
  are our own illustrations. Check everything in the books first.
