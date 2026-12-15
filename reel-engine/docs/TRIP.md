# Trip composition (itinerary reel, "Europe by train" formula)
Spec: specs/trip-<slug>.json -> `bash tools/render-trip.sh specs/trip-<slug>.json` -> out/<slug>.mp4
1. Facts: train numbers/timings from erail.in (date-stamp them), opening hours from official sites.
2. Voice: ElevenLabs eleven_v4, one line per stop, calm voice (raj-train used "Devika – Warm Hindi Narrator").
   Line starts from `ffmpeg silencedetect` -> scene `t` values.
3. Scenes: gpt-image-2.5-sunburst 9:16 "tilt-shift miniature diorama" stills (95 cr each) -> public/trip/<slug>/img (upscaled 1080x1920),
   stamps (220px squares) -> stamp/, 3-4 Kling 2.5 turbo 5 s clips (2,121 cr each) -> clip/<id>.mp4.
4. Mini maps: specs/<slug>.maps.json -> `python3 tools/trip_maps.py` (EOX osm_3857, max z14 outside big metros; z15 Jaipur ok).
   Paste maps.out.json into spec.mapsOut. Credit "© OpenStreetMap contributors · EOX" is drawn on every card.
5. Route map scenes: type "map", cams [{t,c:[lon,lat],k}], leg [i0,i1] over RAIL in Trip.tsx (edit RAIL/C/NAMES for a new region),
   region polygons in src/engine/raj-region.json (Natural Earth admin-1 + _ind countries).
6. Music: ElevenLabs music v2.5 instrumental (~500 cr / 66 s) -> spec.music, ducked under voice.
7. Cover: public/_cover_raj.html (3-city diagonal collage) via headless Chrome.
