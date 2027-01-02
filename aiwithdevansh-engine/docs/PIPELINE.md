# @aiwithdevansh — reel pipeline (separate from India by Bharat)

> **From 3 Jan 2027: daily how-to reels follow `docs/HOWTO-DAILY.md` (24 Dec 2026 to 2 Jan 2027 was the news show, `docs/DAILY-NEWS.md`).** Where this file mentions ReplyKaro, a comment keyword, or a follow CTA, that is out of date for this account. Step 10 (upload and queue) still applies.

1. **Pick the trick** from current, checked sources (tool features, dates, prices). Cite them in `docs/sources/<slug>.md`.
2. **Script (Hinglish, 25–35 s)**: one trick per reel, young audience, CTA "Comment <KEYWORD>, follow, guide DM mein". → **owner approves the script.**
3. **Voice**: ONE ElevenLabs take with voice "Vikram – Influencer for Reels & Shorts" (`vbbLN81Zns3Iqwtil9an`, eleven_v3). Digits spelled out in English terms. Save as `voice/<slug>.mp3`.
4. `python3 tools/voice.py voice/<slug>.mp3 <slug>` → `public/<slug>.wav`, prints `voiceEnd`, writes word timings.
5. Write `specs/<slug>.json`: captions (phrase starts), shots (kind + headline), handle, keyword, voiceEnd, endCard.
6. Preview: `npx remotion still src/index.ts Reel out/f.png --props=specs/<slug>.json --frame=120`.
7. Render: `bash tools/render.sh specs/<slug>.json` → `out/<slug>.mp4` (1080×1920, 30 fps, H.264 + AAC).
8. Cover: `npx remotion still ... --frame=60` → `out/<slug>-cover.png`.
9. **Owner approves** the reel, cover, caption and time (13:30 IST default). Nothing is queued before approval.
10. On approval (all from Claude's cloud workspace, nothing on the owner's laptop, no secret in chat):
    - Supabase MCP SQL: `net.http_get` to `<vault app_url>/api/admin/upload-url?path=aiwithdevansh/<slug>.mp4` (and `-cover.jpg`) with header `Bearer <vault cron_secret>`. The secret is read inside the database only; never select it into the chat.
    - Read `net._http_response` for `signedUrl` / `publicUrl` (one file each, valid 2 h).
    - `curl -X PUT -H "Content-Type: video/mp4" -H "x-upsert: true" --data-binary @out/<slug>.mp4 <signedUrl>`; cover as JPEG.
    - Verify: download the public URL, ffprobe (1080x1920 h264+aac, same byte size).
    - Insert the `posts` row via Supabase MCP: `account='aiwithdevansh'`, video_url, cover_url, caption + ≤5 hashtags, keyword, `scheduled_at` (13:30 IST = 08:00 UTC). No `dm_rules` row while ReplyKaro handles DMs (avoids double DMs). Shared cron jobs publish it.
11. ReplyKaro (until Meta App Review): one automation per reel — keyword trigger, public replies, follow gate, "Open the guide" button. Free plan allows 3 active automations.
12. After the slot: check `posts.status = 'published'` and `ig_media_id` is set. Note it in STATUS.md.

Keep in mind: AI label ON when posting; never copy a viral reel's video, script or artwork; facts cited.
