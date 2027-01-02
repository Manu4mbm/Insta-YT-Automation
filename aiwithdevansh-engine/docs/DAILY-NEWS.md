> **Superseded on 2 Jan 2027.** Mr. Dixit changed the channel from news to how-to. Plan with `HOWTO-DAILY.md` and `HOWTO-LOG.md`. The look, render and upload notes below still apply.

# Aaj Ka AI: daily news routine for @aiwithdevansh

Status: look, name and schedule PROPOSED on 24 Dec 2026. Check `docs/NEWS-LOG.md` for whether the owner has approved them.
The show is "Aaj Ka AI". The account stays "AI with Devansh" (IG @aiwithdevansh, YT @ai.withdevansh). One reel a day, 13:30 IST, planned the evening before.

## Owner rules (never break)
- Nothing is queued or posted until Mr. Dixit approves that reel's final video, caption and time.
- State the ElevenLabs credit cost and get a yes BEFORE generating voice. Run estimate_only first: on 1 Jan 2027 eleven_v3 charged about 1 credit per character (558 for 97 words), double the earlier rate. One take per reel (generations_count 1).
- No ReplyKaro. No follow, subscribe or "comment X for the guide in DM" lines. The end card carries the show name and time only; the caption may end "Kaam ki lagi? Save kar lijiye".
- No neon 3D. Videos are drawn in code. Colours sharp, flat and moving.
- Never copy another creator's video, script, artwork or footage. No likeness of real people, no company logos.
- No invented numbers. Every claim on screen or in voice has a source checked on the day it is made.
- Secrets are used only inside Supabase SQL or Vercel env; never print them.

## Evening run (about 19:10 IST)
1. **Read** `docs/NEWS-LOG.md` (last 14 rows): skip topics already done unless something changed.
2. **How did we do?** YouTube views of the last 7 Shorts: Firecrawl Alexandria `youtube-com` `videos/channel_shorts`, channel `UC9uKHDy9fBhiEGB9aDKcIUw`. Update the views column. Instagram PUBLIC view counts work: `firecrawl_scrape` https://www.instagram.com/aiwithdevansh/ with formats ["markdown"], maxAge 0 (no screenshot format) lists recent posts with likes, comments and views. Reach, saves and shares still need the token permission `instagram_manage_insights`; mention that at most once a week.
3. **What is moving?** (a) Alexandria `youtube-com` `videos/search_videos`, type `shorts`, sort `view_count`, gl `IN`, upload_date `today` then `week`, queries: "AI news hindi", "AI khabar", "ChatGPT", "Gemini", "Claude AI", "OpenAI". (b) Web search for the last 24 to 48 h of AI news, India angle included.
4. **Score** each candidate 0 to 3 on: people already searching/watching it (measured), fresh (≤48 h), touches an ordinary user in India, can be drawn (one clear picture), we can add something others missed. Drop anything that fails the fact check, whatever its score.
5. **Fact check** the top 3: open the primary source (company post, paper, regulator, the person's own post) AND one strong newsroom. Note exact wording, date, who is affected, which countries and plans, what is NOT known. If the viral version is wrong or trimmed, that correction is the story.
6. **Send Mr. Dixit** (short, formal): 3 options, one line each with why it should work (measured number) and its source links; the recommended one first with full Hinglish script (75 to 100 words, 30 to 45 s), category, cover words and caption. Then ask one question: approve option 1 with voice (about 210 to 455 credits), or pick another.
7. Stop there. After his yes, in the same conversation: voice, spec, render, checks, send for final approval, then queue.

What our own numbers said on 24 Dec 2026 (YouTube): "purani ChatGPT voice band" 803 views and "Gemini simulation" 301, against 12 to 68 for tips and comparisons. A change that hits people wins; feature lists lose.

## Script shape
- 0 to 2.5 s: the claim or change itself, on screen from frame 0. No greeting, no "aaj hum baat karenge".
- Turn by 5 s: the part people don't know.
- 3 to 4 facts, one picture each, a new scene every 3 to 7 s.
- "Aapke liye": what changes for a normal user, or honestly "aaj kuch nahi badla".
- Close with a real question both sides can answer, or the save line.
- Say "company ne kaha" / "report ke mutabik" when that is what it is. Say what is not confirmed.

## Look (src/news/)
- Mark: "Ai" whose i is Devu; the dot is the red live dot. The dot is the only motif: live light, and it opens into the next scene.
- Type: Archivo variable. `HEAD` = 900 weight, 70% width, caps. `TEXT` = 92% width.
- Categories and grounds: `badi` Badi khabar (yellow ground first), `alert` (red), `tool` Naya tool (blue), `trick` Kaam ki trick (green), `ajab` Ajab AI (violet). Change ground on every scene; at least 4 grounds per reel.
- Always on screen: show name, date, category, source line with date.
- Safe area: header y 196+, stage 330 to 1270, captions 1300 to 1480, source 1510. Nothing below 1560.
- Scenes (`src/news/scenes.tsx`): head, torn (trimmed quote), neq, watch, limit, track (done/waiting), list, vote, msgs, big. Lines starting `*` get a plate; headlines auto-fit the width. Bank and fraud pictures are in `src/news/bank.tsx`: rob, offs, drag, find, siren, swarm, cal, days, dial. Torn ticket and QR pictures are in `src/news/metro.tsx`. Add one new scene whenever the story needs its own picture.
- Example spec: `specs/n1225-altman.json`. Slugs: `n<MMDD>-<topic>`.

## Commands (from this folder; `npm install` in the repo root and here if node_modules is missing)
- Voice: ElevenLabs `vbbLN81Zns3Iqwtil9an`, eleven_v3 → `voice/<slug>.mp3` → `python3 tools/voice.py voice/<slug>.mp3 <slug> 1.0` → `public/<slug>.wav`, voiceEnd and word times. Put `"voice": "<slug>.wav"` and `"bedVol": 0.14` in the spec.
- Render: `COMP=News CONC=2 bash tools/render.sh specs/<slug>.json`
- Cover: `npx remotion still src/index.ts NewsCover out/<slug>-cover.png --props=<file with {"c":{date,cat,ground,lines,sub,mood}}> --gl=swangle`, then JPEG.
- Check stills at phone size before sending: frame 0, every scene, the end card.
- Upload, verify and queue: `docs/PIPELINE.md` step 10. Queue BOTH `posts` (column `reel_slug`) and `yt_posts` (column `slug`) with account `aiwithdevansh`, status `queued`, 13:30 IST = 08:00 UTC. Add a row to `docs/NEWS-LOG.md`, commit, push.
