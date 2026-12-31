# Automatic movie preview run (Joseph, 2026-12-28: "Go 1.30 and set up the automatic movie run")

A scheduled task checks every hour for movie orders (doglovers.space/movie) that are waiting for their free preview.
Standing OK: **up to 130 studio credits ($1.30) per order** for the preview. Everything comes from Spark Studios
(Joseph's account, at-cost prices) with the top models: GPT Image 2 pictures, Kling 3 Pro clips.

**Joseph sees every preview before the customer does** (Joseph, 2026-12-28: "Send me the preview before you send it").
Never run `auto.sh post` until Joseph has said OK in chat for that order.

The movie admin key never comes into the session: `tools/movie/auto.sh` does those steps on the server.
Never read `movie-orders/admin.key`, and never print or save customer emails.

## Instant previews on the server (Joseph, 2026-12-31: "each order needs to start the time it comes in")
`studio/movie-preview.php` starts the moment an order is sent (movie/start.php launches it, one run at a time by lock) and also runs every minute (server cron, log `studio-data/movie-preview.log`, state `studio-data/tmp/mvauto_KEY.json`).
A new order (under 6 hours old, not MOVIETEST) starts within a minute: photo into the vault, the child described from the photo,
both key pictures (about 1 min), both clips (about 4-5 min), label strip (SEI units dropped, video copied: a re-encode is killed on
the server) and music, the review page, and an email to Joseph with the link, times and credits. Photo leaves the vault when the
clips are done. Cap 130 credits; a failed picture is remade once, anything else stops it and emails Joseph.
Prompts: `studio/movie-previews.json` from `tools/movie/preview_templates.py` (one scene per adventure; run it again after changing
`stories.py`, then upload). First run (Joseph's sample, 2026-12-31): pictures 1 min, clips about 5 min, 124 credits ($1.24).
The review page has three buttons (`studio/movie-review.php`, secret link per order, each asks once to confirm): **Approve and send**
(posts both clips like `auto.sh post` and emails the customer), **Create again** (worker starts over, at most 2 redos), **Decline** (nothing sent).
In the hourly run below: "being made automatically" = leave it alone. A worker-made "review waiting for Joseph" order: download
real.mp4 and cartoon.mp4 from its page, run qa.py and look at frames once, and tell Joseph what you saw (he already has the link).
"automatic preview stopped": make it the hourly way below.

## Limits on free previews (Joseph, 2026-12-31)
- One free preview order per email (it gives both Cartoon and Real). The form refuses a second one, unless that email has paid before.
- At most 40 previews start per day on the server. Orders past that are "held" (studio-data/movie-preview-held.json) and start the
  next day by themselves: do NOT create a held order by hand in the hourly run unless Joseph says so.

## Each run
1. `bash tools/movie/auto.sh pending`. Empty: reply only "No movie orders." and stop.
2. For each waiting order (owner tests with code MOVIETEST are already skipped):
   - Spark Studios `get_balance`: under 300 credits, create nothing and tell Joseph.
   - `bash tools/movie/auto.sh hero KEY`: puts the child's photo in the Brand Vault as "Movie hero <first 5 of KEY>".
     Look at the photo it prints: boy or girl, about how old, hair, clothes. Adult in the photo: say "NO facial hair",
     describe a child of the age the order gives, and tell Joseph.
   - Two key pictures with `create_image` (model gptimg, shape tall, max_credits 15, characters
     ["Movie hero XXXXX", "Emma and Bailey", plus the adventure's character, e.g. "Pip"]): one Cartoon, one Real movie.
     Use the adventure's style lines and a scene with the hero and the adventure's friend from the scene file
     (dinosaur: `tools/movie/dino-scenes.py` STYLE + scene 10, Pip sniffs the hero's hand). Say "plain sneakers, no logos,
     no text on clothes". Check both against the photo: same face, hair, clothes colors, child proportions.
     Remake once if wrong (still within 130).
   - Bring each to life with `create_video` (model kling3pro, 5 s, tall, max_credits 120, photo_url = the picture,
     photo_permission true: the parent sent the photo for this). Prompts: "keep every face exactly the same as the
     first frame, smooth natural motion, no text"; Real adds "locked-off static camera, keep the whole scene in frame".
   - `bash tools/movie/auto.sh unhero KEY` as soon as the creations are done (the photo leaves the vault).
   - Download both (`https://appplanetusa.com/studio/m/<id>.mp4`), run `python3 tools/video-qa/qa.py FILE --expect-motion`
     on each and look at its stills.jpg frame by frame (faces steady, no extra limbs, no text). A FAIL is remade once or
     reported, never shown as finished.
   - `bash tools/movie/auto.sh review KEY real.mp4 cartoon.mp4` and send Joseph the page link in its own copy box,
     with the credits used ("124 credits ($1.24)"). Say nothing has been sent to the customer.
3. Orders waiting more than 2 hours with no preview: tell Joseph which (key start, adventure, how long).

## After Joseph says OK
`bash tools/movie/auto.sh post KEY` posts the Real preview (no email), then the Cartoon one, which emails the
customer "both styles"; the review page and server copies are deleted. Reply with what it printed.
If Joseph wants changes, remake and run `review` again (the old page is replaced on the next `post`).

## Clips: strip the hidden labels
Studio clips carry the supplier name in their file data (qa.py "hidden labels" FAIL). Re-encode before review:
`ffmpeg -i in.mp4 -map_metadata -1 -c:v libx264 -crf 20 -pix_fmt yuv420p -movflags +faststart out.mp4`.

## Music under every preview clip (Joseph, 2026-12-28: "Yes add the music to both clips")
The clips have no sound of their own. Lay the first 5 s of `docs/emma-bailey/music/5-magic-book-reveal.mp3` under each:
`ffmpeg -i clip.mp4 -i MUSIC -filter_complex "[1:a]atrim=0:5,asetpts=N/SR/TB,afade=t=in:st=0:d=0.4,afade=t=out:st=3.8:d=1.2,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -map_metadata -1 -shortest -movflags +faststart out.mp4`
(do the label strip first). qa.py must show "with sound" and about -16 LUFS.

## Cost (2026-12-28, first automatic order)
2 pictures at 6 + 2 Kling 3 Pro 5 s clips at 56 = 124 credits ($1.24) per order at cost.

## Cast check on every clip (Joseph, 2026-12-28: "there is really no margin for error")
The video tool sometimes adds strangers (kids, adults, extra dogs) who were never in the scene picture, or changes a face
partway through. qa.py cannot see that. Before a movie is put together:
1. Every clip prompt says nobody else may appear (`tools/movie/dino_spec.py clips` does this).
2. Run `python3 tools/movie/cast_check.py FOLDER LABELS.json` on every clip (the Mini Dramas cast check: 6 frames vs the
   approved scene picture). It must end `CAST CHECK PASS`.
3. A FAIL is looked at by eye (about 1 in 4 flags are false alarms). A real one is remade, or trimmed to its clean opening
   and slowed to 5 s, or replaced by a slow push on the approved picture (no extra credits).
4. Then the whole-movie contact sheet (one frame every 2.5 s) by eye, then qa.py, then owner approval.

## Paid orders: the full movie (Joseph, 2026-12-28: "Just build out these new tools so they are in place for the next order")
Every paid order gets a 3-minute movie (30 scenes) plus two free gifts: **4 posters starring the child (the 2 poster scenes in both Cartoon and Real; Joseph, 2026-12-31: "Add both version posters cartoon and real free")** (Joseph,
2026-12-28: "The free poster that we give to them should have their child from the movie in it") and the **20-page
personalized coloring book**. Joseph approves every movie before the customer gets it.
Cost at Spark Studios cost: 30 pictures 180 + 30 clips 1,680 + 10 narration lines 190 + 20 coloring pages 120 +
2 other-style poster pictures 12 + 4 poster sharpens 4 = **about 2,186 credits ($21.86)**; `--cap 3000` ($30.00) leaves room for remakes.
**Standing OK: up to 3,000 credits ($30.00) per paid movie** (Joseph, 2026-12-28: "Make it max $30"). An order that would need more: tell Joseph and wait for "Go N".

0. **Stripe orders turn paid by themselves** (checkout moved to Stripe on 2026-12-29). The order becomes paid when the
   parent comes back from paying, or at the next `auto.sh paid` if they closed the page. Its note reads
   "Stripe cs_live_..., $39.99". Nothing to look up for these; go to step 2.
1. **Old Shopify links only: find paid orders in Shopify** (Shopify tools, read only). Kept for anyone who opened a
   Shopify checkout before the switch:
   `orders(first: 10, sortKey: CREATED_AT, reverse: true, query: "financial_status:paid")` with `name`, `lineItems { title
   customAttributes { key value } }`. Every "Personalized Emma and Bailey Movie" line has `Movie order: KEY`.
   Skip #1002 and #1003 (Joseph's own tests). For each new one: `bash tools/movie/auto.sh mark-paid KEY "#1005"`
   (prints "already ..." for orders that are done or under way).
2. `bash tools/movie/auto.sh paid` lists the paid orders that have no movie yet.
3. For each: Spark Studios `get_balance` (under 3,100 credits: stop and tell Joseph). Then
   `python3 tools/movie/make_movie.py plan KEY`. It puts the photo in the Brand Vault, describes the child, and prints
   the message card. Look at the message: fix only a clear typo ("you b are" -> "you are") with
   `plan KEY --message "..."`, and tell Joseph what changed. If it says the photo shows an adult, tell Joseph.
4. `python3 tools/movie/make_movie.py run KEY --cap 3000` (run it in the background; it takes about an hour and can be
   run again to carry on). It stops with **STOP:** when something needs a person (say what it printed). It checks:
   every picture against who should be in it, every clip with the cast check (remake once, then a slow push on the
   checked picture), every narration line heard back and timed, then qa.py.
   A picture the check fails twice: look at it; `--accept sNN` only if it is truly fine (e.g. a raised leg read as an
   extra one), never for a stranger, a missing character, text or a broken body.
5. **LOOK** before anything goes out: the contact sheets it names (one frame every 2.5 s: no strangers, faces steady,
   cards spelled right), both posters, and **every** coloring page (the child in the right clothes: a boy never in Emma's
   skirt; no letters on shirts). Anything wrong: fix it or tell Joseph; never deliver it.
6. `python3 tools/movie/make_movie.py deliver KEY`: uploads the coloring book, posters and movie; Joseph gets the
   Review / Approve / Redo email; the photo leaves the Brand Vault. Tell Joseph: the review link from that email is
   his, the credits used ("2,180 credits ($21.80)"), any typo fixed, any slow pushes used.

Stories: `tools/movie/stories.py` (who is in every scene is written out; never guessed). One-off pieces:
`tools/movie/poster_scene.py` (posters from movie pictures), `tools/movie/cast_check.py`, `tools/movie/spark_batch.py`.

## YouTube opt-out (Joseph, 2026-12-28)
The order form (step 3) has one box: "Don't share my child's movie on YouTube." It is saved on the order as
`youtube.share` (false = the family opted out). Never post a movie whose order says `"share": false`.
Orders from before 2026-12-28 (Crew, #1004) have no `youtube` entry: the family was never shown the box, so ask Joseph
before posting one of those.

## Brothers and sisters in one movie (Joseph, 2026-12-31)
Prices: one child $39.99, two $59.99 ("2 kids 59.99"), three $79.99 ("Make it 79.99 that gives us enough room for redues").
Set in `movie/lib.php` (`KID_PRICES`, `MAX_KIDS = 3`); the site, order page and Stripe all read it.
- Order form: "+ Add another child" on step 1 (name, boy/girl), one photo box per child on step 3. Next stays greyed out until a
  page is complete. Saved as `child` (first) + `more_kids` (2nd/3rd) in order.json, photos `photo.jpg`, `photo2.jpg`, `photo3.jpg`.
- Payment: Stripe only for 2-3 children (the Shopify fallback product is the one-child price). `stripe_settle` checks the full amount.
- Pictures: `studio/movie-kids.php` puts the photos side by side (left to right in order) into ONE Brand Vault picture, so a scene
  still uses 3 references or fewer. The instant preview (`studio/movie-preview.php`) and `auto.sh hero` both use it.
- Full movie: `make_movie.py plan` describes each child and prints them; narration says all names with plural wording.
  A 2-3 child movie needs more picture retakes: ask Joseph for a Go on `--cap 3600` (3,600 credits, $36.00) before `run`.
- Check every scene for the right number of children (the picture check lists them). A scene that merges or drops a child is remade.
- `auto.sh pending` shows "CHILDREN 2/3" on those orders. Admin photo: `api.php?a=photo&k=KEY&i=1` (2nd child), `&i=2` (3rd).
- Backup of the one-child version: /home1/thrypjmy/site-backups/movie-2026-12-31-before-more-children/
- 2026-12-31: the cron had been changed to every 18 minutes (unknown when); put back to every minute at Joseph's ask. Backup of the old crontab: /home1/thrypjmy/site-backups/crontab-2026-12-31-before-every-minute.txt

## Super suit colors (Joseph, 2026-12-31: "3 costume picks for the super hero look that can be chosen for each kid red blue for boys and pink and any other color for girls")
The Super Hero Adventure form asks each child's suit color under boy/girl: boys Red, Blue or Purple; girls Pink, Purple or Teal
(`SUITS` in movie/lib.php; saved as `suit` on each child). Gold trim, gold cape and gold star stay. The preview (`mvk_suit` in
studio/movie-kids.php) and the full movie (`suit_text` in tools/movie/make_movie.py) swap the purple suit text from
tools/movie/stories.py `SUIT` for the chosen colors (keep those three the same), and the narration says "A red super suit"
instead of "A golden super suit". Orders with no color (older orders, other adventures) keep purple.
Instant start: movie/start.php launches `movie-preview.php --follow` the moment an order is sent; it keeps working until the preview
is done (up to 14 min). Test previews on 2026-12-31: 2 and 3 children, both done about 5 min after starting, 124 credits ($1.24) each.
Initials (Joseph, 2026-12-31: "uses the kids first Letter of their name on the chest of the costume"): the gold chest star carries
each child's first initial (`mvk_initial` / `initials()`; accents dropped, a name not starting with a plain letter keeps a plain star).
Only those super hero pictures allow that one letter; every other "no text" rule stays. Test picture 2026-12-31 (3 children, pink A,
blue L, teal M): https://appplanetusa.com/studio/m/BnxP0GoJuHsrBBso.jpg
Free gifts are PDF downloads (Joseph, 2026-12-31): the page, emails and order page say so, and `producer.sh gift KEY poster FILE`
turns a jpg/png poster into a one-page PDF before uploading.
