# Relief-map engine (made for the "अगर हिमालय ग़ायब हो जाए तो?" Short, Dec 2026)

Real 3D terrain of India and its neighbours (1 km grid, 3500 x 4100 km) with animated mountains, water, clouds, wind ribbons, glowing rivers and a cut-open side view.
About 2.4 s per 1080x1920 frame on 2 cores: a 45 s Short renders in under an hour.

## Pipeline (run inside a work folder with data/ out/ scenes/ audio/ titles/)
1. `src/fetch.py`, `src/bm.py`: elevation (AWS Terrain Tiles), Sentinel-2 2016 (detail only) and NASA Blue Marble (colour) tiles. Natural Earth 10m rivers + India-view countries from GitHub.
2. `src/prep.py` (projection, official India outline), `src/layers.py` (colour, sink mask, soil wedge), `src/smooth.py` (gentler relief), `src/rivers.py` (flow distance), `src/flows.py` (cloud maps, wind paths).
3. `src/relief.cpp`: renderer. `g++ -Ofast -march=native -fopenmp -o relief src/relief.cpp`. Usage: `./relief params.txt W H f0 f1 step data/paths.bin <- | prefix> [frame,list]`.
4. `src/tl.py`: timeline (camera keys + every animated setting) -> `out/tl.txt`. `sheet.sh` = contact sheet. `render.sh` = full render in 150-frame parts.
5. `src/tight.py`, `src/caps.py` (word timings), `titles/mk.py` (Hindi sprites), `src/mix.py` (sound), `src/comp.py` (overlays + encode), `src/cover.py` + `titles/cv.html` (cover).

## Settings worth knowing
sink 0..3 (range collapses west to east), frostT/frostA, dry, cloud/cmix/rain, r1-r4 + g1-g3 (Indus, Ganga, Brahmaputra, others), rdry, cut/aon/ax/ay/az (cake cut), sed (soil layers), plate (arrows), ind (outline), dim (dim neighbours).

## Credits the description must carry
Elevation: AWS Terrain Tiles. Imagery: NASA Blue Marble; Sentinel-2 cloudless 2016 by EOX (CC BY 4.0). Borders and rivers: Natural Earth (India view).
