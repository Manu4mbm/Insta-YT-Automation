# Clockwork-city engine (made for "Jaipur", Dec 2026)

Format: monuments unfold like clockwork from enamel-and-brass discs, linked by a light that runs across a miniature map. Original art; only the format was inspired by a Hyderabad reel the owner shared.
Result: 55 s, 1080x1920, 30 fps, only monument names on screen, no narration.

## Pipeline
1. `src/kit.py` geometry kit (gears, petals, inlay, lathe), animation ops (Rise, Hinge, Grow, Spin), scene writer, camera track.
2. Models: `hawa.py` (Hawa Mahal), `mon.py` (Samrat Yantra, City Palace, Albert Hall, Jal Mahal), `hillf.py` (Nahargarh; Amer re-used from fort-engine data), `city.py` (houses, roads, hills), `dio.py` (whole-city map from OSM roads, Man Sagar outline, AWS terrain), `text3d.py` (extruded letters, Devanagari shaped with HarfBuzz).
3. `src/scenes.py s1 .. s7 gm` writes `bin/<scene>.*`; `src/tl.py` holds the cut times (96 BPM, bar 2.5 s).
4. `src/rt.cpp` Embree 4 ray tracer: animated instances, brass and enamel, guided filter, post depth of field, motion blur, bokeh lamps. Build with `mk.sh`.
5. `sheet.sh scene W H spp cols frames...` quick contact sheet. `render.sh` full render (about 7 s a frame on 2 cores, about 3 h).
6. `audio/mix.py` cuts the ElevenLabs track on bars and adds effects. `titles/mk.py` + `comp.py` add names and encode.

## Notes
- Map flights live in one scene (`gm`), each padded by one frame at both ends so motion blur never crosses a cut.
- Map is stylised: the walled city is opened up and the far north compressed, so it is not to scale.
- Caption must carry: Map (c) OpenStreetMap contributors. Elevation: AWS Terrain Tiles.
