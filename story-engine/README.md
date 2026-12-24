# Story engine (Dec 2026): AI stills brought to life in code

Used for: old-India luxury ad, Delhi, Jhansi and Bikaner name stories, Chola navy voyage.
About 0.2 s per 1080x1920 frame for painted scenes and 2.3 s for the 3D sea map, on 2 CPU cores.

## Steps (one work folder per video: src/ audio/ img/ hi/ dep/ msk/ titles/ out/seg/)
1. Stills: ElevenLabs `gpt-image-2.5-sunburst`, 9:16, "Still frame from an original stylised 3D animated film ... no text". Voice: `eleven_v4`, Ajay. Music: `eleven_music_v2_5`, instrumental. `fetch.py` downloads, `words.py` saves word times.
2. `vo.py` with `cfg.py` (speed, pauses, cuts): voice track and word times (`audio/w.json`).
3. `prep.py names...`: 2x enlargement, depth map, cut-out mask. Models (not in the repo): SPAN x4, Depth-Anything V2 small, ISNet, in `models/`.
4. `cap_cfg.py` + `titles/mk.py`: captions and Hindi titles as sprites (Chrome headless; Rozha One and Mukta fonts from npm @fontsource).
5. `scenes.py`: timeline `TL` and one class per scene (`Puppet`, `Wave`, `Flame`, `Fog`, `Dust`, `Map`, `Sdf` from `eng.py` / `common.py`). `still.py out.jpg .3 scene:t1,t2` checks frames.
6. `render.py scene...` (two processes side by side), `mix.py` (sound, -14 LUFS), `join.py out/x.mp4`, `cover.py`.

## 3D sea map (chola/)
`fetch_map.py` (AWS Terrain Tiles + NASA Blue Marble), `bake.py` (relief texture, needs ~4 GB RAM), `sea.cpp` (renderer: `g++ -Ofast -march=native -shared -fPIC -o src/sea.so src/sea.cpp`), `seamap.py` (camera, routes, places), `spr_prep.py` (cut-out ships and buildings).
Credits for the description: Terrain Tiles (AWS), NASA Blue Marble, Natural Earth.

## Lessons
- Camera focus must stay inside the picture; dark bands behind titles turn bright yellow skies green, so keep them under 15 % there.
- Titles that replace a caption must be gone before the next caption starts.
- Keep the music 4 to 6 dB under the voice; a gap in the music works well right before a reveal.

## Finger-drawn sand map (finger-sand-map/)
`prep.py` (official India outline, finger path, real heights, rivers), `sand.cpp` (sand, relief, sea, rivers, greenery in one pass; about 0.4 s a frame), `scenes.py` (hand cut-out, camera, titles). No voice: scraping, sand and wave sounds with music.
Sand grain makes huge files: always finish with `shared/squeeze.sh in.mp4 out.mp4 17500k` (GitHub limit 100 MB).
