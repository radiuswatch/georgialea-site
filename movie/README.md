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
- Price $39.99 per 5-minute movie (Joseph, 2026-12-19; was $29.99 from 2026-12-18). Shopify product "Personalized Emma and Bailey Movie"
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

## Real cost per movie (Joseph 2026-12-19: Higgsfield top-up $95 for 2,000 credits = $0.0475 per credit)
| Item | Credits | Dollars |
|---|---|---|
| Free preview (both styles: poster + 2 keyframes + 2 clips) | ~13 | ~$0.62 |
| 5-minute movie (Grok Lite) | ~337 | ~$16.01 |
| 20-page coloring book | ~20 | ~$0.95 |
| Poster | 0 | $0 |
| Shopify fee on $39.99 (2.9% + $0.30) | | ~$1.46 |
| **Kept per sale** | | **~$20.95** (after the buyer's own preview) |
Each preview that doesn't buy costs ~$0.62. Ads run $10/day, so about one sale every two days covers them.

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
  maxrate 2.5 Mbps. Cut script: `tools/movie/build-movie.sh` (expects the files named in its header).
- Email problem: the order confirmation reached the inbox, but "preview ready" went to Spam and "movie ready" did not
  show up. SPF for doglovers.space (`v=spf1 a mx include:websitewelcome.com ~all`) does not cover the server's sending IP
  50.6.108.247 (cPanel EmailAuth: SPF INVALID/SOFTFAIL, DKIM valid). Fix: add `ip4:50.6.108.247` to that TXT record
  (cPanel > Zone Editor, or EmailAuth's suggested record). Fixed 2026-12-18 with Joseph's OK: the record is now
  `v=spf1 a mx ip4:50.6.108.247 include:websitewelcome.com ~all` (zone serial 2026121800); EmailAuth reports SPF VALID.

## Second test order: all-new 5-minute movie (2026-12-18/19, Shopify #1003 at $0 with MOVIETEST100)
Joseph asked for "all new scenes", the real cost, Grok Lite, and then "make it a full 5 minutes". No Episode 1 footage.
Adventure: Bailey's Big Birthday Party, message "Happy birthday ToJo".
Timeline (UTC): order 23:55:12 -> preview posted 23:58:40 (3 min 28 s) -> production started 00:02:11 (before the
purchase, Joseph's own test) -> Shopify paid 00:04:49 -> movie delivered 00:21:16. Production took 19 min (16.5 min after
payment). The Higgsfield account runs at most 8 jobs at once, so the 54 clips went in 7 waves of ~1 min each.
- Credits: 337.3 in total (937.9 -> 600.6). Preview 7 (poster 1 + keyframe 1 + Grok Lite 5 s scene 5). Movie ~330:
  54 keyframes (GPT Image 2.6, 1 each) + 54 Grok Imagine 1.5 Lite 5 s clips (5 each = 270) + 14 Evie lines (~6.3).
  So an all-new movie costs ~6 credits per 5 s of animation.
- Movie 5:04.5, 720x1280, 58.7 MB (CRF 24, maxrate 1.5 Mbps; at maxrate 2.5 Mbps it was 94 MB, over the 64 MB limit),
  -16.8 LUFS, peak -1.1 dB: 6 new scenes under the sung theme (sound taken from Episode 1's first 30 s) -> poster with
  Evie saying the title -> 48 story scenes + the preview scene, music beds from docs/emma-bailey/music, 12 Evie lines ->
  end-message card read by Evie -> credits roll over the theme's second half.
- Files: `tools/movie/birthday-scenes.py` (the 54 scene prompts), `tools/movie/end-cards.py` (message card + credits),
  `tools/movie/build-movie-allnew.py` (the cut). Downloaded file matched the upload byte for byte.
- Emails: the site's own order emails arrived. The "preview ready" and "movie ready" mails for this order were not in the
  inbox right after sending (the first order's "movie ready" showed up later), so check Spam before trusting them.

## Owner approval before a movie goes out (Joseph, 2026-12-19)
"I would still like to approve each movie for now before it goes out so send me an alert each time one is ready",
"Each will have a review, approved and redo button".
- `producer.sh deliver KEY FILE` now saves the movie with status `awaiting_approval` and emails OWNER_EMAIL an alert with
  three buttons: Review, Approve, Redo. They all open `review.php?k=KEY&t=TOKEN` (a new token per version; opening the link
  changes nothing). Approve (button on that page) -> `delivered` + the customer's "movie is ready" email. Redo -> status
  `redo_requested`, his notes saved in the order's `redo` list; `producer.sh list redo_requested` finds them. Make the new
  version and `deliver` it again: a fresh alert goes out and the old link stops working.
- Until approved the movie file is not public (media.php needs the review token) and the customer page says the movie is
  being made. `producer.sh approve KEY` exists for when Joseph approves in chat.
- Live 2026-12-19, backup of the files before: site-backups/movie-2026-12-19-before-approval. Tested locally (deliver,
  bad tokens 404, redo with and without notes, old link dead after a new version, approve) and on the live site.
- The test order's birthday movie was sent back through review once to test the alert; it waits for Joseph's Approve.

## Photoreal style: "Real movie" (Joseph, 2026-12-19)
Joseph compared a competitor (craftstory.co: photoreal stills of the child) with ours and asked for a test. Tests (7 credits):
1 photoreal frame from his order photo (the AI kept him as an adult), 1 frame as an 8-year-old boy, and a 5 s Grok Lite clip
of that frame. The face held in motion about as well as our 3D clips. Joseph: "Yes let's do that".

- The order form (step 1) now asks **Movie style**: Cartoon (default, 3D animated) or Real movie (live-action look).
  Stored as `order.style` (`cartoon` | `real`); shown in both order emails, the owner's "Approve movie" alert, the review
  page, the customer's page and as a "Style" line item property on the Shopify order. Same price.
- Example pictures: `img/style-cartoon.jpg` (Berry Woods card art) and `img/style-real.jpg` (crop of the photoreal test
  frame: Emma and Bailey only, no customer face).
- Making a Real movie: same pipeline and cost as Cartoon (gpt_image_2_6 keyframe 1 credit + grok_video_v15_lite 5 s clip
  5 credits), with this style line instead of the 3D one:
  `Photorealistic live-action movie still from a big-budget family adventure film, 35mm cinema camera, anamorphic lens,
  real human skin texture, natural lighting, cinematic color grade. Emma is a real girl (braids, yellow hair ties, navy
  cardigan, white top, green plaid skirt) and Bailey a real Cavalier-type puppy (white and chestnut, red collar).`
  Pass the child's photo as an image reference and say the child's age ("a real 8-year-old boy/girl, child proportions").
  If the photo is of an adult, add "NO facial hair" and the cartoon/real frame of the boy as a second reference.
- Video prompt: "Photorealistic live-action family movie shot … natural realistic motion, keep every face exactly the same
  as the first frame, real human children, no text."
- Watch for: face drift between scenes (check every keyframe against the photo), and the approval step matters more here:
  realistic footage of a real child must never go out unchecked.

### Both styles in every free preview (Joseph, 2026-12-19: "Can we add the preview of both styles")
- The form no longer asks for the style. Every preview is made twice: Cartoon (`preview.*`) and Real movie
  (`preview_real.*`). Post the Real one first without email, then the Cartoon one (that email says "both styles"):
  `producer.sh preview-real KEY real.mp4 nomail` then `producer.sh preview KEY cartoon.mp4`.
- The customer page shows both, each with its own buy button. The button POSTs the style to p.php, which saves
  `order.style` (only while status is new/preview_ready and that preview exists) and sends them to the Shopify checkout,
  whose "Style" line item matches. After payment the page shows only the chosen style. Make the movie in `order.style`.
- Preview cost roughly doubles: about 12-14 credits (one keyframe + one 5 s clip per style, plus the poster).
- Orders with only `preview.*` (before this change) still show one preview and one buy button (Cartoon).

### Style preview buttons on the landing page (Joseph, 2026-12-19)
"Can we see each style of Emma in a brief preview button" + "reduce the image size of Emma so the top of her head isn't
cut off". New card pictures and 5 s clips of Emma and Bailey only (same moment in both styles: Bailey jumps for a berry),
12 credits: `img/style-cartoon.jpg|mp4`, `img/style-real.jpg|mp4` (4:5 crops of 9:16 Grok Lite clips, 480x600, ~0.9 MB).
Each card has a "▶ Preview" button; movie.js swaps the picture for the clip only on tap (nothing loads before).

## New adventure: "The Lost Baby Dinosaur" (Joseph, 2026-12-19)
"Lets do an adventure with dinosaurs they help the baby get back to its mom."
- Story and 54 scene prompts (both styles): `tools/movie/dino-scenes.py`. Pip, a baby long-necked dinosaur, floats into
  Berry Woods asleep in a hollow log; the hero, Emma and Bailey follow the Magic Book to Dino Valley (log bridge, a sleepy
  triceratops they tickle awake, a storm under a giant leaf), Pip calls, Mom answers, reunion, sunset goodbye.
- Pip reference (cartoon): Higgsfield job 87331e51-25d2-45df-a95b-17262eb6d153 (mint green, yellow belly, teal spots).
  Pass it as an image reference on every scene with Pip so Pip looks the same throughout.
- Site: `ADVENTURES['dinosaur']` (badge "New", card `img/adv-dinosaur.jpg`, made like the other cards with Pip added).
- Shopify: new variant "The Lost Baby Dinosaur" on the movie product, $29.99, SKU EB-MOVIE-DINO, digital
  (variant 68511527567530 in `VARIANTS`). Credits so far: 1 (Pip).
- Samples (both styles, Emma + Bailey + Pip at the log, 12 credits) and, after "Can pip appear more real", a Real-style
  Pip redone as a real baby sauropod (6 credits; reference job 15e516a9-811d-4134-9676-da4a969a41f0). For Real-movie
  motion prompts use a locked-off camera when Pip is near the edge (the first sample pushed in and lost Pip).
- Dinosaur card: "Watch a scene: ▶ Cartoon ▶ Real movie" buttons play `img/adv-dinosaur-cartoon.mp4` / `-real.mp4` (3:4,
  480x640) inside the card (`ADVENTURES[..]['clips']`). The adventure cards are now `div role=button` (a button can't hold
  buttons); Enter/Space still open the form. Joseph on the realistic Pip: "that's the look". Upload note: cPanel's
  upload_files refused ~1 MB mp4s with empty replies on 2026-12-19; `tools/cpanel/upload.mjs` worked.
- Joseph couldn't see the clips: browsers kept the old movie.js/movie.css (no cache headers on them). Pages now link
  `movie.css?v=<filemtime>` / `movie.js?v=<filemtime>`, so a new upload is picked up at once. The dinosaur clip buttons
  now sit on the card picture (they move to the top while a clip plays, clear of the video controls).

## Clip buttons on every adventure card (2026-12-19)
Every adventure card now has ▶︎ Cartoon / ▶︎ Real movie buttons (`'clips'` in ADVENTURES, files `img/adv-<id>-<style>.mp4`).
Samples show only Emma and Bailey (and Pip): Berry Woods = glowing Magic Book, Christmas = snowman with Bailey in a Santa hat,
Birthday = Bailey blowing out candles. Made with gpt_image_2_6 keyframes + grok_video_v15_lite 5 s clips (36 credits),
cropped `crop=704:939:0:150,scale=480:640`. The play glyph is "▶︎" (U+25B6 U+FE0E) so iPhones don't draw it as a blue emoji.

## Free gifts with every movie (Joseph, 2026-12-19)
"Give a free personalized coloring book using the photo they upload ($9.99 value) and a random poster ($3.69 value)
with each movie purchase" (no bundle price). Both are printable downloads:
- Coloring book: `tools/movie/coloring-book.py NAME OUT.pdf PAGE…png` (cover + pages; line art made per order from the
  child's photo with gpt_image_2_6, ~1 credit a page; 20 pages = cover + 19 from PAGES in the script, ~20 credits). Make it before delivery (the photo is deleted after delivery).
- Poster: personalized with the child's name (Joseph): `tools/movie/poster.py NAME OUT.jpg` picks one of the 6 artworks
  in tools/movie/posters/ (sharpened to 3089x4096 with the 4K upscaler, 12 credits once) at random and writes NAME + "with Emma and Bailey" in the sky (2400x3000, 8x10 in). 0 credits per order.
- Attach with `producer.sh gift KEY coloring FILE.pdf` and `producer.sh gift KEY poster FILE.jpg`, then `deliver`.
  Gifts are hidden until Joseph approves (review page shows them, with the movie); the customer page then shows
  "Your free gifts" with Download buttons and the delivery email mentions them.
Live since 2026-12-19 (backup of the files before: site-backups/movie-2026-12-19-before-gifts). Joseph's own test order
GGoQ… has the sample 8-page coloring book and birthday poster attached.

## Movie Premiere design (Joseph, 2026-12-19: "Yes use the movie premiere design")
Picked from 3 mockups (Bedtime Story, Sunny Meadow, Movie Premiere). `premiere.css` loads after movie.css on index, p and
review: dark theater, red curtain glow, gold marquee lettering (Outfit font), adventure posters that swipe sideways on
phones and sit 4 across on wide screens. Home hero: "★ NOW STARRING ★ / Your child. The big screen." and "Cast your
child →". The order form matches (dark, gold selections and buttons; Joseph asked the same day). Backup: site-backups/movie-2026-12-19-before-premiere (index, p, review).
To go back: remove the premiere.css <link> from the three pages.

## Facebook / Instagram ads (2026-12-19)
- **Rule (Joseph, 2026-12-21): every Emma & Bailey ad has the Shop Now button.** Creative `call_to_action` = `{type: SHOP_NOW,
  value: {link: https://doglovers.space/movie/}}`, with `url_tags` utm_source=facebook&utm_medium=paid&utm_campaign=<name>.
  Name ads "<reel> - Shop Now - <Page>". Copy the setup from creative 1438617254748602 (checked 2026-12-21: all 8 ads in
  act_1717849580058282 have SHOP_NOW). A plain Page post has no button, so a new reel only counts as an ad once it is in Meta Ads.
- Instagram: the ad set uses automatic placements and each creative carries the Page's Instagram account, so the same ads
  (with Shop Now) also run in Instagram Feed, Reels and Stories. No separate Instagram ads are needed.
- TikTok: we can post to TikTok (Upload-Post, Higgsfield tiktok tools) but have no TikTok Ads Manager connection, so TikTok
  ads can't be made or managed from here. Paid TikTok would need a TikTok for Business ads account and its own connector.
- `tools/movie/fb-ad.py SRC OUT [mix|dino]` builds the reel (9:16), feed (4:5), story and 3-step pictures. Slogan: "The Gift That Never Gets Old".
- Posted through Upload-Post profile `creator_doglovers` (Facebook Page "Dog Lovers" id 1538481226004629, Instagram mydoglovers220,
  TikTok Dog Lovers, YouTube We love Dogs). First post: the dinosaur reel on the Facebook Page, 2026-12-19 (at $29.99; deleted 2026-12-19 at Joseph's request). Then the $39.99 reel to all four (request 9e54cab372284408a3730538a5ac1d7e).
- Facebook Reel captions sent through Upload-Post are cut at 255 bytes (emoji count as 4): keep the link in the first ~200 characters.
- A regular post has no Shop Now button. Boost it in the Facebook app (button Shop Now, site https://doglovers.space/movie/) or run it as an ad through Meta Ads.
- Meta Ads (Higgsfield connector, login as Zuri Vale, 2026-12-19): ad account "Emma and Bailey" act_1717849580058282, Page Dog Lovers.
  Paused campaign 52602749684263 (traffic) > ad set 52602749721263 (US 25-65, $10/day placeholder) > creative 4603490706584622
  (reel video 2067527033940382, Shop Now to https://doglovers.space/movie/, cover movie/img/ad-dino-cover.jpg; reel file movie/img/ad-dino-reel.mp4).
  Ad 52602750520263. Card added by Joseph; turned ON at $10/day on 2026-12-19 (Joseph approved).
- Upload-Post ignores facebook_page_id: profile creator_doglovers always posts to the Page picked in its dropdown (Dog Lovers).
  To post on the Zuri Vale Page, use Meta Ads (meta_pages publish after pointing meta_connection at Page 1553073184547049),
  then point it back at Dog Lovers 1538481226004629. On Zuri Vale: dinosaur reel video 1136922169159807, all-adventures reel video 2699814440435784 (2026-12-19).
- Second ad from the Zuri Vale Page (same video, Shop Now): creative 1876728130031252, ad 52602751614263, same ad set, so the
  two ads share the $10/day. Dog Lovers ad approved by Meta 2026-12-19.
- All-adventures reel (movie/img/ad-mix-reel.mp4, video 1192057170345453, cover ad-mix-cover.jpg) added to the same ad set from
  both Pages: Dog Lovers ad 52602751803063 (creative 2337830890463816), Zuri Vale ad 52602751808663 (creative 1857519928903157).
  Four ads now share the $10/day. All-adventures reel also posted to Instagram mydoglovers220 and TikTok Dog Lovers (request 21ef2fc3723248e4a4ea5d0b734416d7).

## Site tracker and admin Movies tab (2026-12-19)
- `track.php` (beacon, always 204) + `track_js()` in lib.php: same cookie-free counter as the Home Tours tracker. Home page: view,
  sample clip plays, adventure picked, started the order form, free preview requested (movie.js calls `mvT('start')`). Preview page
  (not delivered): preview page views, buy button clicks. Visitors once a day by a salted hash; source from `?s=`/`utm_source`
  (the Meta ads carry utm_source=facebook) or the referrer. Respects the stores' `tr-off` opt-out. Data: movie-orders/stats/<day>.json.
- Admin → **Movies** in the App Planet USA portal shows it: see docs/movie-admin/README.md.
- **Host bot check fix:** the host answers background POSTs (start.php, track.php) with a 409 "humans_21909" cookie script until the
  browser has that cookie, and the cached home page never sets it. So a brand-new visitor's free-preview order failed. movie.js now sets
  the cookie on load (as the host's own script does). Tested live as a fresh visitor: start.php reaches the form check, tracker 204.
- Backups: site-backups/movie-2026-12-19-before-tracker (index.php, p.php, movie.js, lib.php).
- Mark payments with the amount in the note (`paid "Shopify #1004, $39.99"`) so the admin's Sales box is right.

## YouTube playlist (2026-12-19)
Joseph: "make the playlist and add the sample clips". Public playlist "Emma & Bailey: Your Child's Own Movie"
(PLFnPNWxMslC4) on the Emma and Bailey channel, in this order: all-adventures reel (pQbBKaf_czY), dinosaur reel (aNhpr7iGBP0),
then one sample Short per adventure, uploaded directly with the YouTube API (not made for kids: they are aimed at parents; AI
label on): Christmas 6aZnIhi38Jg, Birthday AmNPGoua_-I, Berry Woods xPYlQDIlDEo. The samples are `fb-ad.py ... christmas|birthday|berry`
(intro, real clip, cartoon clip, steps, ending with that adventure's card). Sent with a one-off token-checked script in the portal
that deleted itself; the video files stay in /home1/thrypjmy/yt-uploads/2026-12-19. The two reels went through Upload-Post
by mistake (the rule since 2026-12-18 is YouTube direct only).

## To do
- **2026-12-20: automated ad agent** (Joseph 2026-12-19: "Add the agent project to a todo list for tomorrow"). Our own
  ReelButler-style tool, built from what we have, with Joseph's OK before anything posts or spends:
  1. Daily ad maker: 2-3 new hooks/angles (slogan "The Gift That Never Gets Old", only Emma, Bailey and Pip), reel built with
     `tools/movie/fb-ad.py` from existing clips (free; new Higgsfield clips only under a credit limit he sets, quoted first),
     approval email with Approve / Redo / Skip buttons (like the movie review page).
  2. On Approve: post to FB/IG/TikTok via Upload-Post and YouTube direct (rule since 2026-12-18), then add it as a new Shop Now
     ad in the $10/day ad set. Never raises the budget without his OK.
  3. Monday report: spend, clicks, previews, sales, cost per sale per ad; suggests pausing weak ads and remaking the winner.
  Runs as a daily scheduled task. Waiting for his go-ahead on step 1.

## Landing page for ad visitors (2026-12-20)
- Ads brought ~40 Facebook visitors in 2 days who all left without playing a clip or picking an adventure (tracker: only "view").
- Hero rebuilt so a phone shows, without scrolling: "Your child + a lost baby dinosaur.", the big **Make my free preview →** button
  (opens the order form with the dinosaur adventure picked), the price line ("Free preview first · $39.99 only when you order"),
  then the dinosaur cartoon clip playing muted on a loop. "Or pick another adventure ↓" links to the cards.
- Backup: site-backups/movie-2026-12-20-before-hero (index.php, movie.css, movie.js). Watch the tracker's card/begin/start counts.

## Daily ad agent, step 1 (2026-12-20)
- `tools/movie/ad-agent.sh make 2` makes two 15-second reels (2.5 s hook, ~8.5 s of clips, 4 s ending with price and button) from
  hooks in `tools/movie/ad-angles.json` not used in the last 14 days, with the sample clips in `tools/movie/adsrc/` (no credits).
  Each goes to `admin/api.php a=ad_new` → reel in `movie/adq/` (unguessable name, noindex), record in `movie-orders/ads/<id>.json`,
  and an email to Joseph with Review / Approve / Redo / Skip (`adreview.php`).
- Approve only marks it `approved` (step 2 will post it and add it as a Shop Now ad). Redo saves his note; the daily task remakes it
  with `ad-agent.sh spec SPEC.json OLD_ID`. Skip = `skipped`. `ad-agent.sh list redo` shows what's waiting.
- The admin key is read from the server through tools/cpanel when MOVIE_ADMIN_KEY isn't set. Nothing is posted or spent in step 1.

## Paid order Shopify #1004 (2026-12-28): Real style, Lost Baby Dinosaur, 5 minutes
- Advertised as 5 minutes at purchase, so delivered at 5:00; Shopify now says 3 minutes for new orders.
- Spark Studios at cost: 53 + 28 remade pictures (GPT Image 2, 486), 53 + 3 clips (Kling 3 Pro 5 s, 3,136), Evie in 3 takes
  cut into 15 lines (57). Total 3,679 credits ($36.79). Built with `tools/movie/build-dino-real.py`.
- Problems found and fixed: unnamed scenes got strangers in the pictures (dino_spec.py now lists who is in each scene and
  says "no people" for empty scenes); Kling added strangers to 17 clips (fixed by trimming or a slow push on the picture;
  `cast_check.py` now catches this); music beds have 1-2 s of silence at their ends (the build trims and crossfades them).
- Sent for owner approval with the free poster gift; the customer gets it only after Joseph approves.

## Checkout moved to Stripe (Joseph, 2026-12-29: "Yes switch the movie checkout to Stripe")
- Why: with Shopify the movie site couldn't see payments, so the hourly run had to look up each Shopify order and mark
  it paid by hand. With Stripe the order turns paid the moment the parent comes back from paying, and every product's
  money is in the same Stripe account as Spark Studios, Home Tours and the Coloring Club.
- How (movie/lib.php): the buy button on `p.php` saves the style, then `stripe_checkout()` opens a Stripe Checkout
  Session: $39.99 (`PRICE_CENTS`), `client_reference_id` `MOV-<key>`, metadata kind `movie`, tax code `txcd_10000000`
  (needed: the account uses Stripe Managed Payments, which refuses a product without one). It returns to
  `p.php?k=KEY&paid=cs_...`. `stripe_settle()` checks with Stripe that the session is paid, for this order, for at least
  $39.99, then sets status paid (note "Stripe cs_..., $39.99", so the Sales box counts it) and emails the parent
  ("Thank you! We're creating ...'s movie") and the owner ("Movie paid by card").
- Parents who pay and close the tab: `stripe_sweep()` runs at every `auto.sh paid` (hourly movie run) and every admin
  `list`, and settles any open order whose Stripe session is paid (sessions from the last 3 days).
- Key: read on the server from `portal-data/stripe.json` (the portal's live key; never read or printed here). No key:
  the button falls back to the old Shopify link. The Shopify product is left up for links opened before the switch.
- Tested 2026-12-29: whole flow against a fake Stripe locally (buy -> Stripe page; back unpaid stays open; back paid
  -> paid + both emails + "Thank you" on the page; sweep settles a paid one and leaves an unpaid one). On the live
  account: a $39.99 session was created and closed at once (no charge). No real card payment has been made yet.
- Backup of the files before the switch: site-backups/movie-2026-12-29-before-stripe/ (lib.php, p.php, api.php).

## New adventure: "The Super Hero Adventure" (Joseph, 2026-12-30: "Name it Super Hero adventure", "Put it live")
An original hero (never Spider-Man): a shooting star picks the child; purple super suit with gold trim, short gold cape, gold
star on the chest and star wristbands, no mask (the face always shows); golden ropes of light for swinging. Bailey gets a tiny
gold cape. Berry Town: clock-tower view, a runaway balloon cart, Mittens the kitten rescued from the tallest tree.
- Story: `tools/movie/stories.py` S['superhero'] (30 scenes, both styles; SUIT and KIT there). Posters scenes 17 and 29;
  coloring pages in `coloring-book.py`; cast check knows Mittens ('kit').
- Free preview key picture: scene 11 (the hero in the suit, hands on hips) or 26 (the hero scoops up Mittens).
- Card `img/adv-superhero.jpg` (Emma and Bailey cut from the birthday card on a purple-to-gold star background, no cost).
  Clips `img/adv-superhero-cartoon.mp4` / `-real.mp4` (Emma and Bailey in his gold cape find the star; hero march music).
  The first Real picture came out cartoon with the Emma and Bailey reference: the Real one was made without it.
- Cost 18 credits ($0.18). Backups: `site-backups/movie-2026-12-30-before-superhero`. Checkout is Stripe, so no Shopify variant.
- Sample scenes for Joseph (2026-12-30, "Go 360", used 144 credits ($1.44)): 12 scenes x Cartoon + Real with a made-up boy,
  appplanetusa.com/concepts/superhero-scenes/ (noindex). The Real clock tower picture was refused with the boy "on the stone ledge":
  say "on the railed balcony" for anything high up.

## "Let AI help me write it" under the end message (Joseph, 2026-12-31: "Can we add the ask AI to help write under the message box")
- Button under the message box (step 2). `write.php` writes or improves the message from the child's name, relationship and
  occasion (at most 150 characters, one emoji at most). Same AI writing service as the studio; the key is read on the server
  from studio-data/config.json and never leaves it. Free for parents, no sign-in; 8 tries per visitor per 15 min, 400 a day.
- Backup before: site-backups/movie-2026-12-31-before-ai-message (index.php, movie.js, movie.css).

## New home page design live (Joseph, 2026-12-31: "Put the 3D version live", "Let's use the new website design")
- index.php now uses the Taste + GSAP + 3D design (`home.css`, `home.js`, `home-3d.js`, `font.css` + `OFL.txt`); notes in
  `tools/taste`, `tools/gsap`, `tools/three-ui`. The 4-step order form (dialog), `movie.js`, tracking and the gift and photo
  wording are unchanged; the order buttons open the form through hidden `.card` elements (movie.js still listens to `.card`).
  The 3D ring's arrows are `#rprev`/`#rnext` (the form already owns `#next`).
- Kids-safe rule (Joseph, 2026-12-31: "the first video shows the dinosaur licking Bailey in the mouth ... this is for kids"):
  the opening video is now `adv-superhero-cartoon.mp4` (poster `img/hero-superhero.jpg`) and the dinosaur scene clip is not
  shown anywhere on the page. Check every scene clip frame by frame for anything that could be taken the wrong way.
- Backup of the old page: `/home1/thrypjmy/site-backups/movie-2026-12-31-before-3d/index.php` (old css still on the server).

## New adventure: "The Big Race Adventure" (Joseph, 2026-12-31, NOT LIVE until the sample clips are made and Joseph says go)
Our own race cars and track (never a toy brand, logo or orange toy track). Racing suit + helmet and the car use the super suit colors
(SUITS; form label switches to "Racing suit color"); the child's initial is on the chest patch and the car hood. One child: a two-seat
car, Emma rides in the passenger seat with Bailey on her lap. 2-3 children (Joseph: "they each drive a lap ... Emma and Bailey and the
other kid or kids are in the pit cheering"): one shared car, each child drives a lap alone, pit-stop swaps (make_movie.RACE_DRIVERS /
RACE_SWAPS / scene()), the last driver takes the checkered flag ("The whole team won!"). Shelly the turtle crosses the track and the
driver waits. Finale: gold medal on the winners stage, balloons and confetti (free preview = scene 29).
- Story `tools/movie/stories.py` S['race']; posters scenes 15 and 29; coloring pages in `coloring-book.py`; preview code mvk_race.
- Card `movie/img/adv-race.jpg` (free). Still needed: `img/adv-race-cartoon.mp4` / `-real.mp4`, then upload lib.php, index.php,
  start.php, movie.js and the studio files.
- Samples (2026-12-31, "Go 272", used 274 credits ($2.74): 24 scene pictures, 2 remakes, 3 card pictures, 2 Kling 3 Pro card clips):
  appplanetusa.com/concepts/race-scenes/ (noindex). Fixed in the tool after the samples: a Berry Woods `setting` line (several came out
  on a beach), plain winners-stage steps (the first ones had 1/2/3), calmer driving words (two real pictures were refused for "zooming off
  the starting line" and "the giant loop", now "drives away" and "a big swooping curve").
- Emma and Bailey wear costumes for the WHOLE movie (Joseph, 2026-12-31: "Put her and Bailey in racing uniforms also", "With helmets also",
  "Emma and Bailey should wear the costumes for the full movie"): story `outfit` + `outfit_from=0`, used by pic_spec, the free preview
  and the coloring book. Race: Emma navy racing suit with yellow stripes, plain chest patch, navy helmet; Bailey tiny red racing jacket and
  red helmet with goggles. Super Hero (same day, "Do the same for the super hero adventure"): Emma navy super suit with gold trim, short
  gold cape, plain gold star, no mask; Bailey tiny navy super suit with a gold star and gold cape. Live in previews since 2026-12-31.
- Card clips `movie/img/adv-race-cartoon.mp4` / `-real.mp4` (QA PASS, hero march). The Real card girl came out lighter-skinned than Emma
  (made without the Emma reference, as the reference turns Real pictures cartoon): remake before going live if Joseph wants.
- Free posters now come in both styles for every adventure (Joseph, 2026-12-31: "Add both version posters cartoon and real free").
- Free-preview test for the race ("Go 372", 2026-12-31): 6 pictures + 6 Kling 3 Pro clips (372 credits ($3.72)) for 1, 2 and 3 made-up
  children in both styles, from the live templates (mvk_fill) with the photo text swapped for written looks. All QA PASS, colors and
  letters right, Emma and Bailey in racing outfits. Page: appplanetusa.com/concepts/race-previews/ (noindex).
- Fixed on the way (live 2026-12-31, backup site-backups/studio-2026-12-31-before-real-clip-fix): mvk_fill added the cartoon STYLE
  line to every prompt without the words "REAL child", so Real CLIPS for 2-3 children (all adventures) were told to be cartoon. It now
  adds it only to prompts starting "Classic 3D animated".
- The Big Race is LIVE on doglovers.space/movie (Joseph "Go", 2026-12-31). Backup: site-backups/movie-2026-12-31-before-race-live.
  Card rebuilt in the house style (title, Emma and Bailey cutout from img/hero.png, checkered strip). Note: tools/cpanel/upload.mjs
  drops folder names, so upload img/ files with UPDIR=.../movie/img (the 3 stray copies in movie/ were deleted, Joseph "Delete the stray race files").
- Customer orders (Joseph: "Add all fixes to effect customer orders"): the paid-movie picture checker (make_movie.py expect()) now
  expects Emma and Bailey in costume in costume adventures instead of the cardigan. The cartoon style line was already cartoon-only
  in make_movie.py; the free previews got the same fix on the server (movie-kids.php).
- Free preview limits (Joseph, 2026-12-31: "Yes add both", "Allow 2 free preview per email that gives the both cartoon and real look", "1"):
  ONE free preview order per email (it already gives both the Cartoon and Real previews). Gmail dots, +tags and googlemail count as the
  same address; anyone who has paid before can always order again; the owner address is never limited (movie/lib.php PREVIEWS_PER_EMAIL,
  email_norm, email_previews; checked in start.php). Daily safety cap: at most 40 previews started per day (about 4,960 credits ($49.60)),
  in studio/movie-preview.php MV_DAY_CAP. Past it, orders wait in studio-data/movie-preview-held.json, start the next day automatically,
  and Joseph gets one email that day. Backup: site-backups/movie-2026-12-31-before-preview-limits.
- Text messages: BUILT, SWITCHED OFF, NOT UPLOADED (Joseph, 2026-12-31: "Build it for later on don't add it when sales pick up we will
  include it it's no other way to do it without paying"). Optional mobile number + an unticked opt-in box on the form, a text when the
  preview is ready (admin/api.php) and when the movie is delivered (deliver_to_customer), each ending "Reply STOP to opt out", sent
  through the same Brevo account as the emails. While SMS_ON is false the form has no phone field and nothing is sent, so uploading
  these files with it off is harmless. To turn on: (1) Joseph buys SMS credits in Brevo and gets a verified US toll-free sender;
  (2) put it in SMS_SENDER and set SMS_ON = true in movie/lib.php; (3) sync and upload lib.php, start.php, index.php, admin/api.php;
  (4) test one order with Joseph's own phone.
- Free phone notifications: LIVE (Joseph, 2026-12-31: "Yes build the free notifications"). Standard web push, sent straight to Apple's
  and Google's free notification services (no company in between, nothing to pay). The customer's order page (p.php) shows a bell:
  "Notify me on this phone when it's ready". On iPhone/iPad Safari it instead says to Share > Add to Home Screen first (Apple only
  allows notifications for saved pages); manifest.php?k=KEY makes the saved icon open that customer's own order page. push.php keeps
  the phone's subscription in the order folder (push.json, at most 5 phones) and sends a "Notifications are on" test; sw.js shows the
  notification and opens the page when tapped. Notifications go out next to the "free preview is ready" email (admin/api.php, only when
  the email is sent) and the "movie is ready" email (deliver_to_customer). Keys: movie-orders/vapid.json, created once, chmod 600,
  outside the website; never commit or print it, and never delete it (every subscribed phone would stop working).
  Backup before upload: site-backups/movie-2026-12-31-before-push-notifications. Also switched "We're making" to "We're creating"
  on p.php and the form (rule 13).
- Notifications tested on Joseph's iPad 2026-12-31 ("It works"): "Notifications are on" and "preview is ready" both arrived. Fix after the
  test: one sign-up per device (the phone keeps a random device number in localStorage, push.php replaces that device's old sign-up).
  Test page for future checks (order IPADTEST..., status preview_ready, no preview build): https://doglovers.space/movie/p.php?k=IPADTESTabbfa6ff99f2
  tools/marketing/ck.sh now also runs in the movie folder.
- Preview page (p.php) now ends with "Save <name>'s movie to your Home Screen": steps for iPhone/iPad (Safari Share > Add to Home Screen)
  and Android (Chrome ⋮ > Add to Home screen / Install app) (Joseph, 2026-12-31). Backup: site-backups/movie-2026-12-31-before-push-notifications/p-before-homesave.php.
