# STATUS — update at the end of every session

## Setup checklist
- [ ] 1. Brand details filled (CLAUDE.md "Brand" section + public/*.html placeholders)
- [x] 2. Supabase project created, `supabase/schema.sql` run
- [x] 3. GitHub repo created and pushed
- [x] 4. Vercel project deployed, env vars added (see .env.example)
- [x] 5. Meta app (Unified login, main = @indiabybharat; webhook verify pending): Instagram API with Instagram Login, token in env, webhook verified (docs/META-SETUP.md)
- [x] 6. `supabase/cron.sql` run (Vault secrets + pg_cron jobs)
- [ ] 7. Test: /api/health OK, test comment on a reel → DM arrives
- [ ] 8. Optional: YouTube Shorts connected (docs/YOUTUBE.md)
- [ ] 9. Optional: paid guides (Razorpay) configured
- [x] 10. Video studio: `video-studio/engine` npm install + one test render

## Done
- 2026-11-14: Supabase project jfhwzjfaefywfktzerlp — schema.sql applied, public bucket `reels`, Vault `app_url`, pg_cron jobs (publish 15m, poll 1m, youtube 10m, purge daily).
- 2026-11-14: GitHub Manu4mbm/insta-yt-automation (main) pushed; Vercel project insta-yt-automation linked, live at https://insta-yt-automation-smoky.vercel.app
- 2026-11-14: Meta app 2167109920843634 (Unified login, SUAT config 1494606345938240); code supports IG_API_HOST=graph.facebook.com; /api/health all green for @indiabybharat (17841480386963690). Windows setup done on owner laptop.
- 2026-11-16: Multi-account code live (main=@indiabybharat, protech, visionguider; extra accounts need IG_ACCESS_TOKEN_<SLUG>). YouTube connected: Google Cloud project indiabybharat-reels-automation (owner mankdixit@gmail.com, consent published), channel IndiabyBharat UCPpOUfozU2n9TKU3rFN6lRg authorised via indiabybharat@gmail.com. Uploads stay private until YouTube API audit.
- 2026-11-23: X (Twitter) connected: app IndiaByBharat-AutoPost (console.x.com, pay-per-use credits), OAuth 2.0 as @indiabybharat; code lib/x.ts + api/x/[op] (auth|callback|cron); queue table `x_posts` (text ≤280, no links — link posts cost ~13x); pg_cron `post-due-x` every 10 min. Pending owner: add card in X Billing → Credits.
- 2026-11-23: Pro Tech Synergy social: X is now multi-account (`x_posts.account`, token `x_refresh_token:<slug>`, connect via /api/x/auth?account=protech; also `image_url` + `thread` columns). LinkedIn module added (lib/linkedin.ts; routes /api/x/linkedin-auth|linkedin-callback|linkedin-cron inside the X function to stay at 12 functions; queue `linkedin_posts`: text / image / PDF document / video + first comment; supabase/linkedin.sql). Pending owner: LinkedIn developer app + Vercel env LINKEDIN_CLIENT_ID/SECRET, connect /api/x/linkedin-auth?account=protech, connect Pro Tech X account; pg_cron `post-due-linkedin`. Member tokens last 60 days: reconnect when the cron log warns. Voice guide: protech-voice-writer skill.
- 2026-12-22: Fort engine added (`fort-engine/README.md`): code-built 3D fort reels from OSM footprint + terrain, own Embree ray tracer. First output amer-fort (39 s): hosted at public/media/amer-fort.mp4 + cover; approved by owner, queued for 22 Dec 19:00 IST on Instagram, YouTube Shorts and X.
- **jaipur (clockwork-city reel, 55 s)**: made 23 Dec 2026 with `clock-engine/`, approved by owner; hosted at public/media/jaipur-miniature.mp4 + cover; queued as slug `jaipur-miniature` for Sun 27 Dec 14:00 IST on Instagram, YouTube Shorts and X. Do not mention code in the caption (owner's instruction). Caption needs the OpenStreetMap / AWS terrain credit.
- **Six extra posts, 25 to 28 Dec (all three platforms)**: made 24 Dec 2026 with `story-engine/`; approved by the owner 24 Dec 23:10, hosted in public/media and queued on Instagram, YouTube Shorts and X. Titles, captions, times and source files: `story-engine/extra_posts_dec2026.py` (purana-bharat-ad 25 Dec 19:00, dilli-naam 26 Dec 19:00, jhansi-naam 27 Dec 11:00, chola-nausena 27 Dec 19:00, bikaner-naam 28 Dec 15:30, ungli-bharat 28 Dec 19:00 IST).
- **31 Dec 2026 review and plan for 1 to 10 Jan 2027**: `docs/plans/indiabybharat-2027-01-week1.md` (also in the claude.ai project as claude/indiabybharat-plan-jan-2027.md). Accepted by the owner 31 Dec; every item still needs his yes before it is queued. All 30 and 31 Dec posts went out. Main change: one reel a day at 15:30 (no 19:00 second post) and 12 to 14 minute 3D-map long videos on YouTube at 19:00 (Andaman 6 Jan, Himalaya 10 Jan). For files over 100 MB use `/api/admin/yt-direct` (step=session, PUT to googleapis, step=finish); googleapis is reachable from the workspace, route not yet tested end to end.
- **Brahmaputra thumbnail replaced 31 Dec 19:06 IST** (owner's yes): public/media/brahmaputra-u-turn-yt-thumb-v2.jpg, applied with /api/admin/yt-thumbnail?slug=brahmaputra-u-turn; the first one is still in public/media.
- **ghats-na-hote (पश्चिमी घाट what-if, 47.6 s)**: made 31 Dec with the relief engine on a 500 m grid of southern India (`story-engine/ghats/`); meant for Fri 1 Jan 15:30 IST on all three; texts in story-engine/ghats/post.py. Approved by the owner 31 Dec 20:10 and queued on Instagram, YouTube Shorts and X.
- **bharat-tapu (भारत एक टापू what-if, 44.8 s)**: made 31 Dec with the moving-continent engine (`story-engine/tapu/`, drift.cpp; Everest scene uses ever.cpp); texts in story-engine/tapu/post.py. Approved by the owner 31 Dec 22:05 and queued for Sat 2 Jan 15:30 IST on Instagram, YouTube Shorts and X.
- **Andaman long video (Wed 6 Jan 19:00 IST, YouTube only)**: script approved 1 Jan 11:26 (chapters 10 and 12 kept). **Approved 2 Jan 08:23. Uploaded 2 Jan as YouTube video YIaZKVyZV3k, private, publishes by itself Wed 6 Jan 19:00 IST**, thumbnail set; first real use of `/api/admin/yt-direct` (session and finish called from Supabase with the Vault secret, file sent in 32 MB pieces), works end to end. Master 1080p file (750 MB, 12:12) is in the workspace at `/home/claude/andl/out/andaman-long.mp4`, so it must go up with `/api/admin/yt-direct`; thumbnail `out/andaman-long-thumb.jpg`; title, chapters, description, tags in `story-engine/andaman-long/post.py`. The narration names the Himalaya video for Sunday 10 Jan.
- **Short from it, `andaman-1947`** (66 s, proposed Wed 6 Jan 15:30 IST, Instagram, YouTube, X): approved 2 Jan 08:23 after one caption fix ("1947।" read as 19471: never put the danda after a number), **queued**, hosted as `andaman-1947.mp4`. Files `/home/claude/andl/out/andaman-1947-short.mp4`, `-cover.jpg`.
- **`arab-sagar` reel** (46 s, proposed Sun 3 Jan 15:30 IST, Instagram, YouTube, X): approved 2 Jan 08:23, **queued**. Files `/home/claude/arab/out/arab-sagar.mp4`, `-cover.jpg`. Code `story-engine/arab/`.
- New in the map renderer (`story-engine/andaman-long/long.cpp`): STEP=10 draws one key frame in ten and re-projects the rest by depth, with the sharpness kept even (about 4 times faster). `comp.py` and `draw.py` join map shots, moving pictures and labels for landscape films; `short.py` cuts a vertical Short. A background command stops after 2 hours: render long jobs in parts.
- Next: webhook verify + comments field; add @protechsynergy & @visionguidersofficial (multi-account code); test post; brand placeholders; YouTube; App Review.
- (old) Pending owner: Vercel secrets (CRON_SECRET, WEBHOOK_VERIFY_TOKEN, SUPABASE_SERVICE_ROLE_KEY, Meta vars), Vault `cron_secret`, brand placeholders.

## Next
(first reel)

## Posting log
| Date | Reel | Slot (IST) | Trial? | 6h views | Notes |
|---|---|---|---|---|---|

## 2026-11-16 — kit pushed to repo
- `kit/` = laptop AI-Reels-Automation-Kit (skills, video-studio/animo-kit incl. india-unification project, tools/voicestudio-mcp, .mcp.json for VoiceStudio). Excluded: .env, node_modules, renders, zip, laptop copy of automation (repo root is canonical). `.vercelignore` keeps kit/ out of Vercel deploys.
- VoiceStudio: built-in MCP at http://127.0.0.1:3900/mcp/ (Claude Code via .mcp.json). Cloud chat needs desktop-config bridge (mcp-remote) — not yet connected.
- Pending: india-unification vo.wav → map reel render → schedule IG/YT (CTA PATEL, DM rule needed).

## 2026-11-17 — session log
- Published: india-unification (16 Nov 20:00), asean-manila (17 Nov 09:00), ind-pak-rivalry IG (17 Nov 16:30, owner-supplied video).
- Queued: jaipur-300 IG + YT long (18 Nov 13:00 IST); sixgen-race IG + YT Short (19 Nov 13:30 IST, English, 62 s).
- Added admin ops: yt-reschedule, yt-channel now returns per-video stats.
- Learnings: 30–40 s shorts get ~1.2k views; >70 s and "giant hand" style underperform. IG insights blocked (no insights permission) — likes only.
- Project sources: /home/claude/work/{jaipur,asean,sixgen} (Remotion). sixgen = dark radar world-map template, reusable for defence topics.

## 2026-11-23 — session handoff (India by Bharat)
**Strategy (approved):** plan doc "IndiabyBharat — 90-Day Growth & Monetisation Plan" (claude.ai/artifact/LqVthcHxeJMLrYGVEyhRWx).
- One upload/day, 13:30 IST, both platforms; Sunday long video (8–12 min) on YouTube.
- Series: इतिहास का Twist (indigo/gold), भारत के योद्धा (crimson/bronze, two-part stories), Rajasthan; IG-only defence/nostalgia (text+music, no voice); This Is India = YouTube only.
- Stop: politics/event coverage, meme trends, gimmicks, stock montages on IG, Alexander topics, reposts.
- Workflow per piece, made the DAY BEFORE: script + cited facts → approval → ONE ElevenLabs take (Ajay YBBkra773die41zqs6qu, eleven_v4) → render → approval → schedule.
- Style: "dynamic v2" (cuts every 1.5–3 s, moving camera, slam type, word-pop captions, grain, impact drums, no whoosh). Reference project: /home/claude/work/lachit (src/Reel.tsx). Skill proposed: dynamic-history-reel.

**Posted/queued:**
- 23 Nov 13:30 — itihas-twist-ep1-zero (IG + YT cjK2yk_3WxU) — live.
- 24 Nov 13:30 — yoddha-ep1-lachit-part1 (v2) — IG + YT live; X at 15:00.
- 25 Nov 13:30 — yoddha-ep1-lachit-part2 — IG + YT + X.
- RULE: every India by Bharat reel goes to IG + YT + X (x_posts, account main, short Hindi text + hashtags).

**Next:**
- 25 Nov: Lachit Part 2 — Saraighat 1671 (Lachit gravely ill, carried to war-boat, Mughals pushed back; Ram Singh retreats). Sources: kamrup.assam.gov.in, nvli.in, theprint.in excerpt, indianculture.gov.in. Script to owner by 16:00 IST 24 Nov.
- Then per calendar in plan doc (26 Nov Constitution handwritten / IG BrahMos; 27–28 Kuldhara Pt 1–2; 29 long video #1).
- Pending owner action: regenerate IG system-user token with instagram_manage_insights and put it in Vercel IG_ACCESS_TOKEN (insights still error #10).
- Lesson: copy only fully-encoded mp4s to public/media and verify with ffprobe after deploy (truncated repost files on 19 Nov).

## 2026-11-24 — reel engine (options A + B)
- `reel-engine/`: reusable Remotion engine, 33 scene types, 5 themes, spec-driven (`specs/<slug>.json`). Tools: voice.py (tighten + word timings), music.py, render.sh, cover.py. Demo of every scene: `specs/_demo.json`.
- From now on reels are made by writing a spec, not new code (target: about half the Claude usage per reel).
- `AGENTS.md` (rules for any AI) and `docs/ANTIGRAVITY-SETUP.md` (backup builder on owner's PC) added.
- Posted/queued: Lachit Part 1 live 24 Nov (IG/YT 13:30, X 15:00); Lachit Part 2 queued 25 Nov 13:30 IG+YT+X.

## 2026-11-26 handoff
- Kuldhara Part 1 (`rajasthan-kuldhara-part1`, 38.4 s) rendered and queued for IG, YT and X on 27 Nov 08:00 UTC (13:30 IST). Media verified live.
- New engine scenes: `village` (mode day|night|out|ruins, build), `caravan`, `stepwell` (from/to water level), `curse`. Cover tool: `cleanShot`/`cleanAt` renders a text-free background.
- Next: Kuldhara Part 2 (28 Nov), evidence: wells dry by 1815, earthquake study (Roy et al., Current Science), Salim Singh taxes. Script needs approval first.

## 2026-11-26 — aiwithdevansh (separate pipeline)
- Account setup done: Supabase settings row, Vercel token env, Meta tester role. Webhook OFF on purpose. Details: `aiwithdevansh-engine/STATUS.md`.
- Its own engine lives in `aiwithdevansh-engine/` (theme, scenes, voice, docs). India by Bharat's `reel-engine/` is not used for it.
- Gemini Skills reel (v4) approved. Uploaded 26 Nov to `reels/aiwithdevansh/gemini-skills-devansh.mp4` + `-cover.jpg` (verified). Queued 26 Nov: posts id 17a0206c-8aed-4cee-945a-24b4a3e44597, 27 Nov 13:30 IST, keyword SKILL. Owner decision: DMs via ReplyKaro only, NO built-in dm_rules for aiwithdevansh (no global/SKILL rules exist, checked). Guide live: https://insta-yt-automation-smoky.vercel.app/guides/gemini-skills. ReplyKaro automation created 26 Nov: Next Post, keywords SKILL/skill/Skill/SKILLS/skills/Skills, follow gate on, final button 'Open the guide' → guide URL (2 of 3 free automations used). Test: comment SKILL from another account after 13:30 IST 27 Nov. Note: built-in gate text defaults to IG_HANDLE (@indiabybharat); set `gate_text` with @aiwithdevansh in its dm_rules row.
- Cloud upload method (owner approved 26 Nov): pg_net call to /api/admin/upload-url using Vault `cron_secret` inside SQL, then curl PUT to the signed URL. Details: aiwithdevansh-engine/docs/PIPELINE.md step 10.

## 2026-11-27 handoff
- Kuldhara Part 2 (`rajasthan-kuldhara-part2`, 44.9 s) v2 queued for IG, YT and X on 28 Nov 08:00 UTC (13:30 IST). Media verified (byte-identical).
- Owner feedback: v1 visuals "monotonous". v2 uses new `src/engine/dossier.tsx` scenes: `board` (corkboard, polaroids, red string; focus/cross/tag), `polaroid` (hero photo + tape + note), `casefile` (folder opens, typed lines, stamp), `newspaper` (spin-in front page). Polaroid art kinds: village, night, well, river, coin, crack, people, curse, question. Prefer these for mystery/evidence reels.
- Also added: `harvest` scene, village `mode:"quake"`, counter `from`.
- Rule: never show invented numbers in graphics (removed % labels from harvest bars).
- git: shell glob `slug.*` misses `slug-cover.jpg`; add both files explicitly.
- Next: 29 Nov long video #1; 1 Dec Rani Abbakka Part 1 (promised on end cards). Script needs approval first.

## 2026-11-27 — aiwithdevansh: Claude Code Mods reel
- Source: YouTube yMJrEGyl_lw (formula only; own script/visuals). Facts checked vs code.claude.com mods docs + claude.com blog.
- Voice: Vikram, eleven_v3, 1 take (790 credits). Reel 54.4 s, uploaded `reels/aiwithdevansh/claude-code-mods.mp4` + `-cover.jpg` (verified).
- Queued: posts id 76fb83de-bb8d-4183-8dab-d3b2b64fc247, 28 Nov 13:30 IST, keyword MOD.
- Guide live: https://insta-yt-automation-smoky.vercel.app/guides/claude-code-mods
- Engine: new data-driven scene kinds (term/backup/meter/lock/warn/addon); tools/render.sh now wraps spec as {spec} (previous renders silently fell back to the default spec).
- ReplyKaro MOD automation created 27 Nov: Next Post, MOD/mod/Mod/MODS/mods/Mods, follow gate, "Open the guide" → Mods guide. Free plan now 3 of 3 used: next reel needs a paused/deleted automation or an upgrade.

## 2026-11-27 — aiwithdevansh: claude-video (Watch) reel (owner-made video)
- Owner supplied video (32.5 s) + thumbnail. Uploaded `reels/aiwithdevansh/claude-video-watch.mp4` + `-cover.jpg` (verified).
- Queued: posts id 7b9e4219-ea6e-4438-9861-60d1a57a183e, 29 Nov 13:30 IST, keyword SKILL. DM link: https://github.com/bradautomates/claude-video (checked: MIT, ~21.8k stars, Claude Code only).
- ReplyKaro: owner deleted REEL automation (2 of 3 used). New SKILL "Next Post" automation must be created AFTER the 28 Nov Mods reel publishes (else it attaches to the Mods reel). Reminder set in session for 28 Nov 14:00 IST.

## 2026-11-30 — aiwithdevansh: Gemini 4 Neon reel
- Owner rules from now on: NO ReplyKaro / comment-to-DM / follow CTA; end with "Save kar lo". No 3D (owner found it cringe); 2D app-style mockups in code.
- Voice: Vikram eleven_v3, 1 take (750 credits). Reel 53.3 s, uploaded `reels/aiwithdevansh/gemini-4-neon.mp4` + `-cover.jpg` (verified identical).
- Queued: posts id 1e2e7517-cfe4-475b-bcc0-807c7bbe17c3, 30 Nov 15:00 IST, keyword null.
- Engine: new `src/Flat.tsx` scenes (intro/five/merge/speed/memory/dial/clean/files), `picker`, `save`, `spec.endStyle="save"`; three.js test kept (`src/Neon3D.tsx`, `Test3D`), render.sh uses --gl=swangle.
- Open: claude-video reel (29 Nov) caption still says "Comment SKILL… link DM mein" but no ReplyKaro rule was set.

## 2026-11-30 handoff
- Abbakka Part 1 posted 30 Nov; Part 2 (`yoddha-ep2-abbakka-part2`, 51.5 s) queued IG/YT/X 1 Dec 08:00 UTC.
- Bharat Decoded Ep 2 (owner-supplied, AI) queued 3 Dec 09:00 UTC: YT long + IG/X reel (cover `bharat-decoded-ep02-cover-alt.jpg`; owner's map cover rejected for wrong labels).
- Owner long videos >100 MB: 2-pass x264 to ~90 MB before committing (GitHub limit).
- New scenes: `port`, `armada` (calm/n), `queen`, `escape`, `nightraid`, `firefleet`, `coastguard` (hull), `stamp` (original art only). cover.py: cleanAt must be < 4 s.
- Plan: 2 Dec Rajendra Prasad (twist) · 3 Dec BD Ep2 · 4 Dec Navy Day / Op Trident · 5–6 Dec Bhangarh 1–2. Scripts need approval.

## 2026-12-02 — aiwithdevansh: Google account lock / Antigravity quota reel
- Facts checked: Pichai X reply (29–30 Nov), Google statement (service-only ban with warning), SMS verification expansion, 1 Dec Antigravity quota reset + Gemini 3.8 Flash / 4 Argon removed. "3x weekly quota" claims this week are a May 2026 post re-reported — NOT used.
- Voice: Vikram eleven_v3, 1 take (702 credits). Reel 51.4 s; uploaded `reels/aiwithdevansh/google-account-lock.mp4` + `-cover.jpg` (verified identical).
- Queued: posts id 508304a2-308c-45b9-96cb-7618bd2c7222, 2 Dec 18:00 IST, no keyword. New Flat scenes: locked/viral/mistake/sms/scope/models/secure.

## 2026-12-03 — @aiwithdevansh "Claude Code pipeline" (Code Sketchbook style, first reel)
- New composition `SketchReel` (src/SketchReel.tsx, src/WireObjs.tsx, src/Sketch.tsx); spec specs/claude-code-pipeline.json; render: `COMP=SketchReel bash tools/render.sh specs/<slug>.json`.
- Vikram voice, one take (~514 credits). 40 s. Uploaded to Storage (verified by cmp); posts id 199678cb… scheduled 3 Dec 13:30 IST. No follow/DM CTA.

## 2026-12-07 — @aiwithdevansh "Repo TV" (channel-surfing CRT; each channel in a repo's look)
- Composition `RepoTV` (aiwithdevansh-engine/src/RepoTV.tsx), spec specs/repo-tv.json; `COMP=RepoTV bash tools/render.sh specs/repo-tv.json`. Vikram voice, 506 credits, 40.5 s.
- Uploaded + verified; posts id 9d132c1d… status `queued`, 8 Dec 13:30 IST.
- BUG FOUND: the publisher only picks status `queued`. claude-code-pipeline (id 199678cb…) was inserted as `scheduled` on 3 Dec → never posted (0 attempts). Awaiting owner decision on a new time. Always insert posts with status 'queued'.

## Handoff 8 Dec 2026
- First hybrid reels (ElevenLabs voice + AI stills on the engine `photo` scene): about 1,760 credits per 45–50 s reel.
- Bhangarh Part 1: posted 8 Dec, late (about 14:50 IST). The rows had been inserted with status 'scheduled'. **Cron jobs only pick up `status='queued'`** (posts, yt_posts, x_posts, linkedin_posts).
- Bhangarh Part 2 (`rajasthan-bhangarh-part2`, 51 s) is queued for IG/YT Short/X at 9 Dec 08:00 UTC.

## Handoff — 13 Dec 2026 (India by Bharat, week 14–19 Dec pre-approved by owner)
- Queued (status 'queued', 13:30 IST = 08:00 UTC, IG + YT short + X): Mon great-hedge-of-india, Tue operation-polo-1948,
  Wed vijay-diwas-1971 (IG trial), Thu saragarhi-1897, Fri roopkund-skeleton-lake (IG trial), Sat goa-liberation-1961.
- Sat 19 Dec 14:30 IST (09:00 UTC): yt_posts long `goa-liberation-long` (4:55, 16:9, ASS Hindi captions + chapter cards, AI visuals flagged synthetic).
- Sun 20 Dec: owner's own content (not built here).
- Trend upgrades applied: hook text at frame 0, 36–43 s single-story shorts, Kling cinematic clips + `clip` scene type, map routes/counters.
- Long-video pipeline (no Remotion): work/goalong/build — build.py (ffmpeg Ken Burns + clip segments), subs.py (ASS via libass;
  Devanagari needs Spacing 0 or shaping breaks), music.py reused with minimal spec. Whisper: use vad_filter + condition_on_previous_text=False.
- Still open: IG insights permission (instagram_business_manage_insights) missing — owner must re-authorise.

## 2026-12-13/14 — @aiwithdevansh week 14–20 Dec (7 reels, Instagram only)
- New `src/Kit.tsx` app-style scene kit (layers, fill, sticker, edit, where, date, speaker, path, retire, orb, button, money, stat, pairs, prompt, sim, grid, note) used via shot kind "kit"; RepoTV gained "card" channels + configurable titles; SketchReel index title configurable.
- Specs specs/w-*.json; voices ~1,980 credits (Fri retaken: first take misread 27 as 87).
- All 14 files uploaded + verified; 7 posts status `queued`, 13:30 IST daily 14–20 Dec.
- Calendar sheet: https://claude.ai/artifact/Tefy7HTVp12KsD5MmaodbB. YouTube channel for aiwithdevansh still not linked (Shorts not automatic).

- 2026-12-23: LinkedIn personal post `pers-w4-wed-oil-two-warnings` (Brent 83.17 to 93.90, US SPR 259.4 mb, India Nov imports -16%) approved by Mr. Dixit and queued for 23 Dec 09:00 IST (03:30 UTC); graphic public/media/linkedin/oil_week_two_warnings_2026-12-23.png. Thu 24 Dec slot now open. Mr. Dixit wants posts built on news from the last few days, not older monthly reports.

## 2026-12-24: Himalaya Short (approved, scheduled)
- "अगर हिमालय ग़ायब हो जाए तो?" 45 s, made with `relief-engine/` (new). Voice Ajay eleven_v4 (330 credits), music 375, effects 96.
- Facts: NCERT geography (cold winds, plains soil), Boos & Kuang Nature 2010 (monsoon), ICIMOD 2024 (snowmelt), USGS and AMNH (still rising, about 5 cm a year north).
- Slug `himalaya-gayab`, queued for Sat 26 Dec 15:30 IST on YouTube, Instagram and X. Veer Bal Diwas dropped by the owner.
- Jaipur YouTube title stays as it is (quiz title was offered, not approved).

## 2026-12-26: LinkedIn personal page, system rebuilt
- Old system (weekly news summaries): 12 posts averaged 3.75 reactions; page has 435 followers. Mr. Dixit asked for an overhaul.
- New system: Tue explainer, Thu toolkit, Sat field lesson (first person allowed, employer never named). Rules, evidence and calendar live in the claude.ai Project doc `claude/linkedin-system.md`; his answers in `claude/linkedin-story-bank.md`. The scheduled task "Weekly LinkedIn personal posts" follows them.
- Supabase: `linkedin_posts.pillar`, table `linkedin_metrics`, view `linkedin_scorecard` (supabase/linkedin_metrics.sql, applied). 12 old posts loaded as the baseline.
- Tue 29 Dec post `pers-w5-tue-same-barrel` (diesel surplus, LPG shortage) approved by Mr. Dixit on 26 Dec and queued for 08:00 IST; graphic source docs/linkedin/same_barrel_graphic.py. Review of the three types due 30 Jan 2027.
- LinkedIn tokens expire: protech 22 Jan 2027, personal 24 Jan 2027. Owner must reconnect both.

## 2026-12-27: "सारी बर्फ़ पिघल जाए तो?" reel (approved, scheduled)
- 45.5 s, same 3D map look as the Himalaya reel, new water renderer in `story-engine/samandar/`. Texts in `story-engine/samandar/post.py`.
- Slug `barf-pighli-samandar`, queued for Tue 29 Dec 15:30 IST on Instagram, YouTube and X.

## 2026-12-29: two "अगर… तो?" reels for 30 and 31 Dec (approved and QUEUED)
- The owner wants the Himalaya "what if" type from now on: it got the best views (about 25K on Instagram).
- `andaman-na-hota` (45.9 s, proposed Wed 30 Dec 15:30 IST) and `angrez-na-aate` (48.3 s, proposed Thu 31 Dec 15:30 IST), Instagram, YouTube and X. Approved by the owner 29 Dec 14:59 IST; six rows queued, hosted files checked byte for byte.
- Code, scenes and post texts: `story-engine/andaman/`, `story-engine/company/`. New in the map renderer: land that sinks (vn), a sea that drains to the real sea floor (dr), coloured zones that spread by date (za, zt), painted layers (ova).

## 2026-12-29: ISRO Mars video (YouTube only)
- Slug `isro-mars-budget`, kind long, 2:19, English, owner's own video, title, description and thumbnail. Queued for Wed 30 Dec 15:00 IST on YouTube only, as he asked. Not on Instagram or X.
- Original 362 MB, hosted copy 95 MB at the same 1080p size (GitHub limit is 100 MB per file).

## 2026-12-30: Brahmaputra video (YouTube only)
- Slug `brahmaputra-u-turn`, kind long, 3:34, Hindi, owner's own video, title and thumbnail. Queued for Thu 31 Dec 13:30 IST on YouTube only. Not on Instagram or X.
- Three wordings in his description were corrected (river age, 19,800 m³/s is the yearly mean, no SOURCES.md for viewers) and shown to him.
- Told him: the maps draw the Assam foothill state border but not the India-Tibet border north of Arunachal.
- Original 267 MB, hosted copy 99.8 MB (GitHub limit 100 MiB per file).
- 30 Dec 17:41 IST: owner said "wait, will clear on this by tomorrow morning". Row set to status `hold` (the uploader only takes `queued`). When he clears it: apply his map/description answer, set status back to `queued`; upload starts 30 minutes before the slot, so by 12:45 IST for 13:30.
- 30 Dec 18:59 IST: owner sent a corrected video. Checked: foothill line gone, outer border now follows India's official boundary (all of J&K, Ladakh, Arunachal). A leftover Line of Control showed in the three widest shots (0:00-0:06, 0:35-0:43, 3:19-3:33); retouched out here. Hosted as `brahmaputra-u-turn-v2.mp4`, first version removed. Row still on `hold` until he says go ahead.
- 30 Dec 19:52 IST: owner approved the corrected video. `brahmaputra-u-turn` is QUEUED for Thu 31 Dec 13:30 IST, YouTube only.

## 2027-01-02 evening: reels for 4 and 5 January, long video for 13 January (APPROVED 16:36, scheduled)
- `shaadi-kharch` (52.6 s, Mon 4 Jan 15:30 IST) and `jodhpur-khali-kagaz` (55.6 s, Tue 5 Jan 15:30 IST): **queued** on Instagram, YouTube Short and X. Media in public/media under those names. Code `story-engine/shaadi`, `story-engine/faisla`. Texts in `docs/plans/posts-2027-01-04-05-13.md`.
- The first copy of the wedding reel said 669 for the groom's side (one bad scan). Corrected to 569, total 1,042, 6.5 years of wages, 49 tola, about 71 lakh; voice remade. Only the corrected file is hosted.
- `mohan-ki-shaadi` (his own long video, 14:45): **uploaded as YouTube video alDQB8-7cco, private, publishes by itself Wed 13 Jan 19:00 IST**, thumbnail public/media/mohan-ki-shaadi-thumb.jpg. This is the 720p preview file. If he sends 1080p: upload it as a new video (yt-direct) and have the 720p one removed before 13 January. Afterwards he sets it as Related video on the 4 January Short.

## 2027-01-02: four content types (ACCEPTED 15:46)
- Mr. Dixit: too many map videos; wants 3 to 4 niches, better than his six attached references. Full plan: `docs/plans/indiabybharat-content-types.md`.
- Types: कैसे बना? (3D build), अगर… तो? (map), 100 साल पहले (1926), एक फ़ैसला (story). Saturday is a test slot.
- New tools: Blender as a Python module (`pip install bpy`, 5.3.1) works here; test scene `story-engine/build3d/kailasa_test.py`. Public Instagram play counts can be read without the insights permission (Firecrawl library, scrapecreators instagram/user-reels).
- Instagram on 2 Jan about 14:55: Andaman 97,881, Western Ghats 30,475 (one day), Himalaya 25,816.
