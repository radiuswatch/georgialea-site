# Spark Studios daily marketing team

Joseph, 2026-12-22: "Build it with 50 credits a day, approve first."
A scheduled task starts a fresh session every day at 13:17 ET and runs the routine below. Nothing is posted until
Joseph approves it in Admin -> Creators (the posts arrive as **drafts** dated the next day, 18:00-19:15 ET).

## Daily routine (one run)
1. **Numbers**: `bash tools/marketing/stats.sh` (accounts, new sign-ups, creations, events in the last 24 h; counts only).
   Also note what yesterday's ads did (Admin -> Creators post links; views if shown).
2. **Plan**: pick one angle for the day from `angles.md` (rotate; don't repeat one used in the last 7 days per `ledger.json`).
   Beginners first, great for pros too. No prices. No AI tool names. Never the Emma & Bailey kids' channel.
3. **Make**: one short vertical ad (9:16, 10-25 s) with Higgsfield, or with the studio's own sample pictures when that
   is enough. Estimate the cost first. **Hard limit: 50 credits a day** (add up `ledger.json` for today). If the plan
   would go over, make a cheaper version (stills + motion + captions with ffmpeg) or skip the day.
   Check the finished video frame by frame (text spelled right, no cut-off words, no odd hands/faces) before using it.
4. **Draft**: `bash tools/marketing/draft.sh video.mp4 caption.txt <tomorrow> <slug>` -> draft posts on Zuri (TT/IG/FB),
   Darius, Elena, Solomon, Dog Lovers (TT/IG), Cat Lovers (TT). The caption's first line is the title. The script refuses
   prices and AI tool names.
5. **App Planet YouTube**: `bash tools/marketing/aptube.sh` uploads ads Joseph already approved (once each, at most 2 a run).
6. **Library + preview**: copy the video to `docs/spark-studio/ads/daily/<date>-<slug>.mp4` and to
   appplanetusa.com/concepts/spark-daily/ (noindex) so Joseph can watch it on his iPad (never a claude.ai link).
7. **Ledger + report**: the scheduled run can't push to GitHub (no write access), so it keeps its records on the server:
   add the day to `/home1/thrypjmy/portal-data/spark-marketing/ledger.json` (date, slug, angle, credits, draft ids; read it
   first for the 50-credit check and the 7-day angle rotation) and the video stays in concepts/spark-daily/. A normal
   session copies them into `ledger.json` / `docs/spark-studio/ads/daily/` now and then. Then email Joseph a short report (what was made, the preview link, credits used, yesterday's numbers,
   "approve in Admin -> Creators").

## Rules
- Approve-first stays on until Joseph says otherwise. Never set a post to approved yourself.
- No customer data in the repo, the email or the ledger (counts only).
- Stop and say so in the report if something fails; don't retry paid generations more than once.
- One-off server scripts go through `ck.sh` (random name + token, replaced by a 404 stub right after).
