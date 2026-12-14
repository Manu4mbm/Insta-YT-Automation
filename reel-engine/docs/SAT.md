# Sat — satellite map-story reels (hazem / "AI map animation" style)
Composition `Sat` (src/Sat.tsx), 1080×1920.
1. Voice: `python3 tools/voice.py <mp3> <slug> 1.1`
2. Spec: `specs/sat-<slug>.json` — cams [{t,c:[lon,lat],z (web-mercator zoom),d}], caps [{t,text,hl}], els:
   fill{country,color red|blue|grey,until,thenColor} · route{pts,d} · icon{src,at|xy,size,move} · pill{at,text} · ring{at,r,color}
   · stamp{at,text} · badge{at|xy,dx,dy,icon,num,label}; every element takes `out`. Countries: src/engine/sea-countries.json (Natural Earth 10m, India POV).
3. Tiles: `python3 tools/sat_tiles.py specs/sat-<slug>.json` (EOX Sentinel-2 cloudless **2016** only — CC BY 4.0; later years are non-commercial).
   Keep the on-screen credit line and add it to captions.
4. Render: `COMP=Sat bash tools/render-atlas.sh specs/sat-<slug>.json` → out/<slug>.mp4 (~5 min for 70 s).
Style: 1–3 word bold captions at y≈1240 with one yellow keyword; badges with leader lines; glossy 3D icons (gpt-image, white bg keyed out).
Low zoom (<6) over 18–25°N shows 2016 cloud patches — a top gradient hides most of it; frame regions south of that where possible.
