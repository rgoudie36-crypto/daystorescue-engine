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
