# Fort engine: photoreal 3D forts from code (made for Amer Fort, Dec 2026)

Reference: a 33 s Mehrangarh "every stone is code" video. Result: `public/media/amer-fort.mp4` (39.2 s, 1080x1920).

## Pipeline
1. `data/plot.py`: parses an OSM extract (`curl api.openstreetmap.org/api/0.6/map?bbox=...` -> `map.osm`) to local metres (`osm_xy.json`). `data/terr.py`: AWS Terrarium tiles -> 5 m height grid.
2. `src/mesh.py`: building kit: facade with arched openings, octagonal towers, domes, chhatris, kangura walls, eaves, bangla roof.
   `src/build.py`: Amer model on the real footprint (palace frame: s = along the palace, d = towards the lake), draped walls, town, trees, rocks, lamps -> `bin/`.
3. `src/rt.cpp`: Embree 4 ray tracer (CPU): sun shadows, baked sky light + lamp light, water reflections, sky, fog, blueprint mode, era growth, fireworks, bloom. Needs embree 4.3.3 release from GitHub.
4. `src/shots.py`: camera paths, light keyframes, eras per frame -> `bin/shots.f32`. ALWAYS check min camera z against the water (splines can undershoot).
5. `prev.sh STEP COLS F0 F1`: fast contact sheet. `render.sh`: full render per scene (about 4.5 s/frame on 2 cores, ~90 min).
6. `audio/mix.py`: cuts the ElevenLabs track on 96 BPM bars; cuts at 2.5 / 5 / 15 / 22.5 / 30 s, final hit 37.5 s.
7. `titles/mk.py` + `comp.py`: Hindi titles (Rozha One, Mukta), loop wipe, final encode.

## Attribution to keep in captions
Map (c) OpenStreetMap contributors (ODbL). Elevation: AWS Terrain Tiles.

## Known limits
Footprint and hill heights are real data; building heights and details are modelled from photo study, not a survey.
