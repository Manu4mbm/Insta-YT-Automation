# h0103-naksha: source of the real result
`plan.js` (original 30 x 30 ft 2BHK), `ghar.js` + `ghar.html` (the live 3D home: drag to turn, Din/Raat, sofa colours), `clips.mjs` (camera moves), `cap2.mjs` (frame capture), `music.py` (original track).
Serve this folder with `three` and `archivo-var.woff2` beside it; `node cap2.mjs hook,build,night,sofa,top 14` writes frames, about 7 s each; two processes at once halve the time. Frames go to `public/h0103-naksha/<clip>/`, `plan.png` and `music.wav` beside them (not in git).
Music: `python3 music.py m0.wav`, then ffmpeg highpass 32, compressor, +1.2 dB, limiter 0.76 = -14 LUFS.
Built by Claude Opus 5.6 over several rounds, not from a single prompt; the reel and caption say so.
