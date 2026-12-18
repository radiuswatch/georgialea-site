# Emma and Bailey personalized movies (doglovers.space/movie/)

Started 2026-12-18 (Joseph: "let's start building the infrastructure"), modeled on the CraftStory funnel he liked
(craftstory.co: one photo -> free preview -> $49.99 five-minute movie by email in 24 h). Our story worlds, art and
characters are our own (Emma and Bailey); only the funnel shape is borrowed.

## Customer flow
1. `index.php`: landing + 3 adventures (`ADVENTURES` in lib.php) -> 4-step form in a dialog:
   name, pronunciation, boy/girl, relationship -> occasion + optional 150-character end message ->
   photo + permission checkbox -> email. The browser shrinks the photo to 2000 px JPEG (iPhone HEIC works).
2. `start.php` saves the order; the photo is re-encoded with GD (EXIF/GPS removed). Emails the customer
   (confirmation + preview link) and the owner (new order). Honeypot field + 6 orders/IP/hour.
3. `p.php?k=KEY`: the customer's private page: "making your preview" -> preview + buy button -> finished movie + download.
4. `media.php` streams preview/movie from the private folder (Range requests; the movie only once delivered).

No phone numbers or SMS (CraftStory asks for both; left out to avoid SMS consent rules). No AI label rule here:
these are customer movies, not posts.

## Producer flow (phase 1: made by hand in a Claude session with Higgsfield)
`tools/movie/producer.sh` (needs `MOVIE_ADMIN_KEY`): `list`, `order`, `photo` (download), `preview KEY FILE` (sets
preview_ready + emails), `status KEY paid "Shopify #…"`, `deliver KEY movie.mp4` (delivered + emails).
Statuses: new -> preview_ready -> paid -> in_production -> delivered (or cancelled).

## Privacy promises (on the site; keep them true)
- Photo used only for that movie, never public, never used to train AI.
- Photo deleted 7 days after delivery; unordered / cancelled orders after 30 days. `purge_old_photos()` runs on every
  `producer.sh list`, so run `list` at least daily (or add a cPanel cron that calls it).

## Server layout (live since 2026-12-18)
Decision (Joseph, 2026-12-18): stay on the ClipNow hosting account and keep the code in this repo. Deploy from a session
on the clipnow.vip cloud environment (it holds CPANEL_USER/CPANEL_TOKEN; the Default environment does not).
- Code: `public_html/doglovers-space/movie/` (this folder). doglovers-space/.htaccess currently sends everything to
  /doglovers/store/ except /watch/: /movie/ needs the same exception. Sync + back up that .htaccess first (golden rule 1).
- Data: `/home1/thrypjmy/movie-orders/` (mode 700): `admin.key` (random, 32+ chars, made on the server), `orders/<key>/`.
- Mail: From movies@doglovers.space (domain on this account), owner copies to doglovers@appplanetusa.com (relay).
- Price $29.99 per 5-minute movie (Joseph, 2026-12-18). Shopify product "Personalized Emma and Bailey Movie"
  (handle personalized-emma-and-bailey-movie, DRAFT, digital, one variant per adventure; ids in lib.php VARIANTS).
  Product ACTIVE on the Online Store and `SELLING = true` since 2026-12-18. The buy link is a legacy cart permalink with the order
  key as line item property "Movie order" and the email prefilled; until then the page says "reply for a payment link".

## Local test
    MOVIE_DATA=/tmp/x MOVIE_MAIL_FILE=/tmp/x/mail.txt php -S 127.0.0.1:8090 -t movie
    (put a 32-character key in /tmp/x/admin.key; MOVIE_SITE=http://127.0.0.1:8090 for producer.sh)
Tested 2026-12-18 on a phone-sized browser: every step, missing-field and consent errors, order creation, EXIF removal,
wrong admin key (403), preview/paid/delivered emails, video Range requests, photo deletion after 7 days.

## Images
`img/` placeholders from the party art (`tools/movie/movie_imgs.py`). Real adventure posters (a child as the hero with
Emma and Bailey) need Higgsfield credits: ask Joseph first.

## Cost per movie at $29.99 (Higgsfield quotes, 2026-12-18)
Per child shot (5 s, 720p) = a keyframe of the child with Emma and Bailey (GPT Image 2.6, 1.25 credits) + animation:
| Animation model | per shot | 10 child shots (~0:50 on screen) | 20 child shots (~1:40) |
|---|---|---|---|
| Grok Imagine Video 1.5 Lite (start frame) | 5 + 1.25 | ~63 | ~125 |
| Wan 2.7 (start/end frame) | 7.5 + 1.25 | ~88 | ~175 |
| Seedance 2.5 (omni reference, what the episodes used) | 35 | ~350 | ~700 |
Plus per movie: name lines, narrator welcome and end message (Seed Audio, ~1.5 each, ~5 total), preview poster 1.25.
The rest of the ~5 minutes (theme song, Berry Woods story, credits) is made once and reused.
Shopify keeps ~2.9% + $0.30 per sale, so $29.99 nets ~$28.82. Dollars per credit depend on Joseph's Higgsfield plan (unknown here).

## Test run (2026-12-18)
- Shopify discount code `MOVIETEST100`: 100% off "Personalized Emma and Bailey Movie" only, 2 uses, ends 2026-12-31.
- Go-live and the test order run in the cloud session "Emma and Bailey movie – go live at doglovers.space/movie"
  (clipnow.vip environment, which holds the server login). Approved spend: ~77 Higgsfield credits.

## Live since 2026-12-18
- https://doglovers.space/movie/ is live. doglovers-space/.htaccess lets /movie/ through (like /watch/) and leaves it out of
  the 1-day Cache-Control header (backup: site-backups/doglovers-htaccess-2026-12-18-before-movie). movie/.htaccess blocks
  lib.php and README.md from the web.
- Data: /home1/thrypjmy/movie-orders (700), admin.key 40 chars (600), made on the server by a one-time script that deleted
  itself. Get the key for producer.sh with `cp_get /home1/thrypjmy/movie-orders admin.key` (never print or commit it).
- The host's bot check (a JS page that sets cookie humans_21909=1) blocks plain curl: producer.sh sends that cookie.
- PHP mail() From movies@doglovers.space is accepted by the server (test mail to the owner address on go-live).
- Checked on an iPhone profile: landing, all 4 steps and their errors; lib.php, README.md, admin/api.php without key and
  the img/ listing give 403; the private data folder is not under public_html.
- Upload the folder again with cpanel.sh (`cp_save` for text files, `cp_upload` for images); it is not part of deploy-clipnow.ts.

## First test order (2026-12-18, Joseph's own photo, Shopify #1002 at $0 with MOVIETEST100)
Timeline (UTC): order 23:23 -> preview posted 23:28 (4.7 min) -> Shopify paid 23:32 -> movie delivered 23:38 (6.4 min).
Keyframes and voice lines were made while waiting for the purchase.
- Credits: 64.7 in total (1002.6 -> 937.9). Preview 8 (poster 1 + poster redo 1 to remove a shoe logo + keyframe 1 +
  Grok Lite 5 s scene 5); movie ~56.7 (9 keyframes GPT Image 2.6 at 1 each, 9 Grok Imagine 1.5 Lite 5 s clips at 5 each,
  4 Evie lines on seed_audio ~0.9 each). The preview scene is reused in the movie.
- Movie 3:37, 720x1280 (9:16), 43 MB: Episode 1 sing-along opener (0-27.1 s) -> personalized poster under the last word ->
  Evie welcome with the name over 3 child scenes -> Episode 1 story 31.6-127.6 s with child scenes cut in at the cabin
  (after 51.7 s), the stone path (after 79.3 s) and the bridge (child and Emma color the bridge, it glows, they cross)
  -> sunset goodbye -> end-message card read by Evie -> credits roll over the sing-along theme. Loudness -16 LUFS, peak -1 dB.
  Joseph allowed Episode 1 footage in customers' private movies (2026-12-18).
- Shorter than 5 minutes because Episode 1's story is ~96 s. Ways to reach 5 min: later episodes' footage (ask Joseph) or
  more child scenes (~6 credits each). The site promises no length.
- Lessons: tell the image model "plain sneakers, no logos" (it drew a swoosh). Speak the pronunciation field, not the
  spelling ("ToJo" was written "ToeJoe" for the voice). The upload limit is 64 MB (post_max_size): encode at CRF 23,
  maxrate 2.5 Mbps. Build script for the cut: kept in the session scratchpad only, so rebuild it from this outline next time.
- Email problem: the order confirmation reached the inbox, but "preview ready" went to Spam and "movie ready" did not
  show up. SPF for doglovers.space (`v=spf1 a mx include:websitewelcome.com ~all`) does not cover the server's sending IP
  50.6.108.247 (cPanel EmailAuth: SPF INVALID/SOFTFAIL, DKIM valid). Fix: add `ip4:50.6.108.247` to that TXT record
  (cPanel > Zone Editor, or EmailAuth's suggested record). Not changed yet: waiting for Joseph's OK.
