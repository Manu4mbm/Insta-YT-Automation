# Atlas — vintage map explainer reels (Vox-style)

Composition `Atlas` (src/Atlas.tsx), 1080×1920. Render: `bash tools/render-atlas.sh specs/atlas-<slug>.json` → `out/<slug>.mp4`.

## The style
- Cream paper texture, sea drawn as horizontal hatching, land as light cross-hatching, contour rings around every coastline,
  dashed graticule and borders, spaced serif labels.
- One continuous map: the camera flies (Mercator, great-circle pan + log zoom) from place to place on each beat.
- The subject region fills with mustard hatching as a left-to-right wipe on the spoken word.
- Torn-paper caption card at the top left (typewriter text, "FIG. 01" tag counts up per beat).
- Cut-out ransom-note letters for the key number/phrase, yellow tape labels, marker scribbles, hand-drawn routes and circles,
  grey paper-cut icons (AI-generated, white background keyed out).
- Pace: a new visual beat every 2–3 s; 35–47 s total.

## Spec
```json
{ "slug": "...", "voice": "<slug>.wav", "voiceEnd": 46.9, "endCard": 1.5, "impacts": [..],
  "cams":  [{ "t": 0, "c": [lon, lat], "z": 1700, "d": 1.4 }],      // z = Mercator scale (520 continent pair, 2300 Europe, 12000 a coast, 78000 a city)
  "cards": [{ "t": 0, "text": "line1\nline2" }],
  "els": [
    { "k": "label",   "t": 0, "at": [lon,lat], "text": "INDIA", "size": 70, "italic": false, "dot": false, "dx": 0, "dy": 0, "out": 4 },
    { "k": "fill",    "t": 4.9, "country": "India" | "poly": [[lon,lat]...clockwise], "d": 0.7 },
    { "k": "route",   "t": 10.6, "d": 2.2, "pts": [[lon,lat]...], "arrow": true },
    { "k": "circle",  "t": 5, "at": [lon,lat] | "xy": [x,y], "r": 70 },
    { "k": "icon",    "t": 6.3, "src": "atlas/<slug>/x.png", "at": [lon,lat] | "xy": [x,y], "size": 330, "move": { "t":..,"d":..,"pts":[..] } },
    { "k": "tape",    "t": 6.5, "at"|"xy": .., "text": "LISBON", "dx": 0, "dy": -200, "rot": -2 },
    { "k": "scribble","t": 8.2, "xy": [x,y], "text": "शादी!", "size": 96, "rot": -6 },
    { "k": "ransom",  "t": 0.15, "xy": [540,1150], "text": "1661", "size": 170, "stagger": 0.09, "seed": 3, "w": 1000 },
    { "k": "counter", "t": 30.5, "d": 2, "from": 10000, "to": 60000, "xy": [540,1250], "pre": "", "post": "" }
  ] }
```
Every element takes optional `out` (fade-out time). Safe zones: keep text between y 180 and y 1650 and away from the right 140 px.

## Data and assets
- `src/engine/atlas-land.json`: Natural Earth 50m land, with 10m detail for the box lon 66–78, lat 14–25 (west coast of India).
  For another close-up region, rebuild it with /home/claude/geo (shapely; see the STATUS note).
- `src/engine/atlas-countries.json`: Natural Earth 50m countries (borders and `fill.country`).
- Fonts in public/atlas: Lora (labels), Special Elite (tape/tags), Permanent Marker + Kalam (scribbles), Tiro Devanagari Hindi (cards).
- Icons: gpt-image "paper cut-out sticker … muted grayscale … thick white border … pure white background", then flood-fill key to PNG.
  Avoid recognisable modern landmarks/brands; generic figures only.
