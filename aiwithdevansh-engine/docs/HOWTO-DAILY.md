# AI Se Banao: daily how-to routine for @aiwithdevansh

Mr. Dixit changed the channel from news to HOW-TO on 2 Jan 2027 (first how-to reel: 3 Jan 2027). This file replaces `DAILY-NEWS.md` for planning. Show name in the videos: "AI Se Banao". The account stays "AI with Devansh" (IG @aiwithdevansh, YT @ai.withdevansh). One reel a day, 13:30 IST, planned the evening before.

## Owner rules (never break)
- Nothing is queued or posted until Mr. Dixit approves that reel's final video, title, caption and time. YouTube loads a reel 30 minutes early, so get the final yes by about 12:45.
- Instagram bio and YouTube description stay exactly as they are (his decision, 2 Jan 2027).
- Do NOT use Firecrawl while its credits are low (his decision, 2 Jan 2027). Use the free ways below.
- No voice-over by default: music, typed prompt and Hinglish captions. If a topic needs a voice, state the ElevenLabs cost (about 1 credit per character) and get a yes first; one take.
- No ReplyKaro. No follow, subscribe or "comment for the guide in DM" lines. The caption may end "Kaam ki lagi? Save kar lijiye".
- The result shown must be real output of the tool named on screen. Never a faked screen, never a result from a different tool. If it took corrections after the first prompt, say so.
- No plain neon 3D. 3D appears only when it is the real result, in natural colours and light. Colours sharp, moving and vibrant. Devu stays.
- Say on screen whether it is free or paid and which plan or model made the result.
- Never copy another creator's video, script, prompt list, artwork or characters. No likeness of real people, no company logos.
- No invented numbers. Every claim has a source checked that day.
- Claude topics at most about half the week; spread across ChatGPT, Gemini, Antigravity and free tools.
- Secrets are used only inside Supabase SQL or Vercel env; never print them.

## Evening run (about 19:10 IST)
1. **Read** `docs/HOWTO-LOG.md`. Plan the next date that is still open there. Skip topics already done.
2. **Our results:** cloud browser, https://www.youtube.com/@ai.withdevansh/shorts shows every Short with its views (free, no sign-in). Update the log.
3. **What is popular now** (measured, free):
   - Cloud browser, YouTube search, this week, most viewed: `https://www.youtube.com/results?search_query=<words>&sp=CAMSBggDEAEYAQ%253D%253D`, then the Shorts tab. Queries: "claude ai kaise use kare", "chatgpt prompt hindi", "antigravity", "gemini ai trick", "ai se kaise banaye", plus whatever is rising. Note title, views and age.
   - https://realaiusecases.dev/new (new use cases with view counts on X).
   - Web search for "how to" guides in Indian news sites of the last 3 days: these show which trends ordinary people ask about.
4. **Score** 0 to 3: watched now (measured), a normal person in India would want the result, the result is visual and can really be made, free or cheap to try, we can show it better or correct something others leave out (privacy, limits, cost). Drop anything we cannot really make.
5. **Check** the tool's own page for plan, price, limits and country the same day.
6. **Send Mr. Dixit** (short, formal): recommended topic with its measured number; what the finished result will look like; the exact prompt; the 3 steps; the on-screen Hinglish lines; free or paid; what he must record, if anything (ChatGPT, Gemini app and Antigravity need a 2 to 3 minute screen recording from him, or his open Chrome). Two other options in one line each. One question: approve option 1, or pick another.
7. Stop there. After his yes: make the real result, then the reel, check, send for final approval, then queue.

## Shape of a reel (20 to 28 s, no voice)
- 0 to 2.5 s: the finished result, big, already moving, with the promise in 3 to 5 words. Readable at frame 0.
- Then three numbered steps: what you give it, the exact prompt typed on screen, what it makes.
- The result gets most of the screen time. One change asked for in plain words ("sofa hara kar do") shows that it can be corrected.
- Honest line: which model or plan, free or paid, what it cannot do.
- End card: show name and time only. Full prompt goes in the caption so people can copy it.

## Look and commands
- Code: `src/howto/` (composition `Howto`, cover `HowtoCover`), shared identity from `src/news/base.tsx`. Real results are captured into `public/<slug>/`.
- Render: `COMP=Howto CONC=2 bash tools/render.sh specs/<slug>.json`. Slugs: `h<MMDD>-<topic>`.
- Safe area as before: nothing important above y 190 or below y 1560, or right of x 960 below y 1000.
- Upload, verify and queue: `docs/PIPELINE.md` step 10, both `posts` (`reel_slug`) and `yt_posts` (`slug`), account `aiwithdevansh`, 13:30 IST = 08:00 UTC. Log it, commit, push.
