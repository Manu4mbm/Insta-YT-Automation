# @aiwithdevansh — "Code Sketchbook" style (v1, 3 Dec 2026)

Owner asked to study 3 reference reels (all made with Claude Code + MCPs, music only, ~35–40 s, 4:5) and blend them into one unique house style for showcase reels.

## References (contact sheets in docs/reference/)
| File | What it does | What we take |
|---|---|---|
| ref-wire-notebook.png | Blue wire 3D objects (red accents) on a lined maths notebook, warm window-light shadows, outlined stamp title + yellow sticky URL + handwritten line; ~2 s per tool; ends on an index page | Wire objects, paper, stamp title, sticky label, 2 s rhythm, index-page ending |
| ref-night-sketchbook.png | Open sketchbooks on a dark desk at night, coloured tape tabs, UI mock pops out above each page | Night desk mood, page-flip between tools, UI card popping out of the page |
| ref-code-particles.png | Dark scene, lines of code fly and form glowing shapes (whale, sphere, cathedral), bookended by a code editor | Code characters that fly in and assemble the object; editor bookends |

## The blend: Code Sketchbook
1. **Open:** a Claude Code terminal; the prompt types itself. Code lines lift off the screen as glowing characters.
2. **Each beat (~2.5 s):** the characters rain onto a lined notebook page on a dark wooden desk and assemble into a **blue wire 3D object** (red accents) that casts a real shadow under warm window light. Stamp title (Bungee, lavender fill, ink outline), handwritten line (Caveat), yellow sticky with the repo/URL (JetBrains Mono).
3. **Transition:** page turns / camera glides to the next page; washi-tape colour tab marks the topic.
4. **Close:** index page "N tools, one sketchbook" + "Save kar lo" (no follow / comment / DM CTA — owner rule since 29 Nov).

## Palette & type
- Ink #2A2E9E, accent red #D2332F, paper #F6F0E1, desk #4A2C14, sticky #F7D84A, stamp fill #B9B6F0.
- Fonts (public/fonts): Bungee (stamp), Caveat 700 (handwriting), JetBrains Mono 500 (code/URLs), Inter (captions).

## Engine (src/Sketch.tsx)
- `PageScene` (three.js page + desk + warm directional light with soft shadows, eased camera via `CamRig`), `usePaper(title, sub, url)` canvas texture, `Wire` tube helper with hand wobble, `WireRocket` sample, `Beams` window-light overlay.
- Render with `--gl=swangle` (software WebGL; ~7–8 s per second of video at concurrency 2).
- Limits: no photoreal/GPU effects (bloom, ray-traced light); keep objects simple wire forms.
- Owner found plain neon 3D "cringe" (30 Nov). This style is different (paper + wire + light) and was requested on 3 Dec; show a test before a full render.
- Only our own wording, objects and layouts — copy the formula, never a reference's video, script or artwork.

## Mascot "Devu" + transitions (added 14 Dec 2026)
Inspired by the *format* of a style-hopping character video (one consistent character, many looks); nothing copied from it.
- `src/Mascot.tsx` — Devu: original 2D SVG mascot (violet squircle body, dark visor face with cyan eyes, yellow spark antenna, hover arms, "AI" badge; no wheels, no 3D). Moods: happy, wow, think, wink, point, sad. Optional speech bubble.
  Use in a Reel spec: `"mascot": true` and per shot `"bot": "<mood>"`, optional `"botSay"`, `"botX"`, `"botY"`, `"botSize"`. End card shows Devu winking.
- `src/Transitions.tsx` — code transitions on every cut: `"trans": ["pixel", "vhs"]` (cycles). Pixel = coloured block mosaic that covers the cut; VHS = colour bands, scanlines, jitter + "▶ PLAY". `"grain": true` adds light film grain.
- All off by default, so older specs render unchanged.

## "Pop" theme (added 14 Dec 2026) — sharp, crisp, vibrant
Spec: `"theme": "pop"`, `"trans": ["slab","iris","slab","vhs"]`, `"mascot": true`.
- `src/Pop.tsx`: bright saturated gradient per shot (6 pairs), moving diagonal stripes, halftone, drifting outline shapes; headline words slam in with overshoot, key words on black sticker; crash-zoom punch at each shot start.
- Kit cards become solid with black keylines + hard offset shadow; captions become white pill with black keyline.
- `src/Transitions.tsx`: + `slab` (diagonal colour slab wipe) and `iris` (circle iris in next shot colour).
- Built from guidance in open-source repos (read, not copied): iart-ai/motion-skills (MIT; "Energetic" motion preset), Vincentwei1021/video-shotcraft (Apache-2.0; crash-zoom-punch, iris/wipe transition cards), remotion-dev/skills (official Remotion agent skills), charlie947/motion-graphics-skills (MIT).
- **Default since 14 Dec 2026:** a Reel spec with no `theme` renders in pop, with Devu and slab/iris/VHS transitions. Set `"theme": "classic"` for the old dark look (all reels made before 14 Dec are pinned to classic). Motion skills now live in `aiwithdevansh-engine/.claude/skills` (see SOURCES.md there).
