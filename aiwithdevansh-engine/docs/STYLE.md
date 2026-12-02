# @aiwithdevansh — visual reference and scheme

Audience: young learners (students, first-jobbers) who want practical everyday uses of AI tools. Tone: Hinglish, friendly, one trick per reel.
This channel is separate from India by Bharat. Its engine, theme, voice and folders are separate too. Never copy India by Bharat's palette, historical scenes or voice.

## Reference
- `docs/reference/claude-reel-howto-contact-sheet.png`: 7 frames from the posted reel `claude-reel-howto` (26 Nov 2026). 32.1 s, 1080×1920, 30 fps, H.264 + AAC.
- Copy the format and motion, never the video, script or artwork of other creators.

## Colour scheme v2 (vibrant, src/theme.ts)
| Token | Hex | Use |
|---|---|---|
| bg | #0B0614 | deep violet-black ground |
| sun1 / sun2 | #FF4D2E / #FFB020 | hot sunburst rays and glow |
| key | #FFD23F | headline key word, handle, keyword |
| cyan | #22D3EE | UI accent, active borders, progress bars |
| magenta | #FF3D8B | caption pill glow |
| lime | #A3E635 | checkmarks, "Following" |
| panel | #16102A | fake app windows |
| tiles | magenta→orange, cyan→indigo, lime→teal, yellow→red | illustration card gradients (no copied artwork) |

## Typography
- Inter 900 for headlines (about 118 px, two lines max, key word in coral).
- Inter 800 for captions (about 60 px in a dark pill, word-pop in).
- Handle `@aiwithdevansh` at the top, coral, letter-spaced.

## Scene library (src/Reel.tsx, src/scenes.tsx)
| kind | Look | Use |
|---|---|---|
| hook | 3 tilted phone cards + headline | first 3 s |
| steps | glass checklist, checks pop in | 3 benefits |
| prompt | phone card, typing "/ skill-name" | show the trick |
| reuse | phone cards again | "ek baar banao, baar baar use" |
| compare | two glass panels (old vs new) | before vs after |
| result | glass checklist | outcomes |
| cta | DM mockup, keyword field, Following button | comment-to-DM ask |
| end | big "Follow" + keyword line | final 3 s |
| type | fake Gemini window typing "/ skill-name", chip appears | show the trick |
| chat | fake chat window, bubble + reply | show the output |
| progress | checklist + gradient bar | outcomes |
| follow | big "Follow karo" pop | last 2 s |

## Motion rules
- Sunburst rays rotate slowly behind everything; sparkles twinkle.
- Headline scales in (0.3 s). Checks pop with a small overshoot. Fake windows are illustrations drawn in code, labelled as mocks, never real screenshots of private data.
- Shots change every 2–3 s (the reference cuts at this pace), so the reel does not feel monotonous.
- One scene per shot; a headline change at every shot boundary.
- Captions are the approved script, one phrase at a time.
