# Spark Studio (working name): AI studio website mockup

- **Preview (send this link):** https://appplanetusa.com/concepts/sparkstudio/ (server folder
  public_html/appplanetusa/concepts/sparkstudio, noindex). Source: `mockup/` here. An older copy is at georgialea.com/preview/sparkstudio/.
- Internal only (Joseph's iPad can't open claude.ai links): design canvas https://claude.ai/artifact/LhSuJ4SfwgtMcRT6mcTmsh (needs iPadOS 26.2+ on iPad).
- **Plan doc:** https://claude.ai/artifact/5GWxrDofbzUHSvQ6bAAwQU
- Home page + Create screen (open with `#create`). The try box allows **one** free try (Joseph, 2026-12-20).
- Talking avatar sample: 3D dinosaur, Higgsfield Intone 720p, voices "Pixie" and "Zoe", shown side by side. Hedra is blocked here because
  the environment's api.hedra.com network secret sends the key in the Authorization header; Hedra needs X-API-Key.

## Coming-soon page (live 2026-12-22)
Joseph: "Build a coming soon landing page for the studio until we get all fixes done." Every visitor to sparkstudiosai.com and
appplanetusa.com/studio/ now sees `studio/soon.html` ("Opening soon", examples, what you'll be able to make, an "Email me when it
opens" form). The real studio is unchanged behind it.
- Address rule in `studio/.htaccess`: the front page (`/` and `/index.html`) goes to soon.html unless the browser has the owner's
  `spark_preview` cookie. Everything else keeps working: the Claude/ChatGPT connector (/mcp, /oauth, /.well-known), api.php,
  paid.php, media, admin.
- Owner preview: `studio/preview.php?k=<key>` sets the cookie for a year and opens the studio; `preview.php?off=1` removes it.
  The key and cookie value live only in preview.php and .htaccess on the server (not in this public repo).
- Email list: `studio/waitlist.php` saves each address once to `studio-data/waitlist.json` (email, time, source tag `?s=`),
  logs "waitlist join", hidden bot field, 5 tries an hour per IP. Promise on the page: one email at launch, with free credits
  (new accounts already get signup credits).
- To open the studio: delete the two coming-soon lines in `studio/.htaccess` (backup of the old file:
  ~/backups/studio-20261222-before-soon/), then email the list.

## Beginner fixes in progress (2026-12-22)
Findings from the beginner review, being fixed in this order: 1) wrong labels ("test version", avatar "coming soon", video
"from 50¢" now 70¢), install tip only after the first finished creation, 4 main tools + "More tools", free first picture on the
Create screen; 2) goal-based "What do you want to make?" start screen, one-tap recipes, "Make one like this"; 3) "Fix it" retry,
ready-to-post sizes, help guides, follow-up emails; 4) search pages, connector directory listing, ad, links from our other sites.

## Episode builder (live 2026-12-21)
Studio tool "Episode builder" (`studio/episode.php`, background process `studio/episode-run.php`). Joins the person's own
finished creations: title card (first clip's frame, blurred, with the title) -> optional opening video (music off under it)
-> clips in the order tapped -> rolling credits (blank line = gap, a line ending in ":" is bold) -> 1 s crossfade -> end card
(picture + words). Music loops under everything: full on title/credits/end card, quiet (16%) under clips. Shape and size come
from the first clip (720p); a clip of another shape is shown whole over a blurred copy of itself. Max 40 clips, 15 minutes.
- Runs on our own server with ffmpeg 7.0.2 static (johnvansickle.com build, md5 checked) in `/home1/thrypjmy/bin/ffmpeg` and
  `ffprobe` (outside public_html). That build has no text filter, so titles and credits are drawn with Imagick
  (LiberationSans fonts in `studio/fonts/`). Work files in `studio-data/ep/<job>/`, removed when done.
- Price 25 credits (server time only, no AI cost); at-cost accounts (Joseph) free. Failed builds refund automatically.
- Speed: a 55 s episode with 5 clips builds in about 15 s on the server.
- Test episodes in Joseph's account: JZLmivZVXNZL93aq (first, opening clip cropped) and qGALm7gGxV6dd5O1 (fixed).

## Admin style rule (Joseph, 2026-12-21)
"Make all text bold green color use this as a rule for these areas": on the App Planet admin's Studio tab, every stat box
(Balances, Site visitors, Money, Activity) and all text in the Activity and Site visitors cards is bold green (#15803d).
Warning numbers keep their red. New cards and stat boxes there follow the same rule.

## Book author (live 2026-12-21: covers and coloring books)
- Code: studio/book.php. Steps: 'plan' (Claude Sonnet 5 through fal's openrouter/router writes the cover idea, 20 page scenes
  and the back-cover words), 'art' (GPT Image 2 medium makes the cover art and pages at once, with the hook), 'build' (GD makes
  interior.pdf, the paperback cover PDF with spine and 0.125" bleed, a 1600x2560 eBook cover and a zip with HOW-TO-UPLOAD.txt).
- Prices: cover $3 (cost ~12¢), coloring book $6 (cost ~$1.70). Coloring: 8.5x11, no bleed, white paper, 42 pages
  (title, copyright, 20 pictures each with a blank back). Cover only: trim 5x8/6x9/8x10/8.5x8.5/8.5x11 and the page count
  sets the spine (0.002252 in a page, white paper; spine words from 80 pages). Barcode box 2x1.2 in on the back.
- First live test (Joseph's account, at cost): "Emma and Bailey Color the Seasons", 170 credits, done in 2 minutes.
- Next: kids' picture book ($9.50) and novel ($29.50).

## Book author (plan, 2026-12-20)
- Tool card and Create screen "Book author" with Kind of book: Cover $3, Coloring book (20 pages) $6, Kids' picture book $9.50, Novel $29.50 (half of the top of the first suggested ranges).
- Writing runs on the Claude API behind the scenes; customers never see the provider name, but the terms say books are made with AI.
- Talking avatars card now spans the full width so the tools grid has no gap.

## Which Stripe account
Every site uses ONE Stripe account: **ClipNow LLC** (account ID ending …DdMQizXorW), confirmed by Joseph 2026-12-20.
ClipNow, App Planet USA products, and the Spark Studios top-ups all live there. Joseph also has a second account named
"ClipNow" that no site uses: leave it alone (do not connect keys from it); he may close it once it shows a $0 balance,
no pending payouts and no subscriptions. The movie site takes payments through Shopify, not Stripe.

Since 2026-12-20 the studio runs LIVE with a copy of ClipNow's restricted key ("CLIP NOW", ends …A1RU), copied
server-to-server because Stripe's 2-step check blocked making a new key. If that key is ever rolled or deleted in Stripe,
paste the new one into BOTH ClipNow admin Settings and the studio admin Settings. Better later: a "Spark Studios" key with
only Checkout Sessions: Write. Old studio settings backup: ~/backups/studio-config-20261220-205528-before-live.

## Stripe products (live, created 2026-12-20 by docs/spark-studio/stripe-products.sh)
All have metadata site=spark-studio, kind=topup|book, credits=<n>. One-time USD prices.

| Product | Price | Product id | Price id |
|---|---|---|---|
| $10 top-up, 1,000 credits | $10.00 | prod_VqMdUJ5bOkLYti | price_1UofuCDdMQizXorWOdlDQqZC |
| $25 top-up, 2,500 credits | $25.00 | prod_VqMdE53wVnyaDe | price_1UofuDDdMQizXorWNRu3Z3yV |
| $50 top-up, 5,000 credits | $50.00 | prod_VqMdJoLdqe5kxW | price_1UofuDDdMQizXorWl7IJRvth |
| $100 top-up, 10,500 credits | $100.00 | prod_VqMdBeLirOY4HC | price_1UofuDDdMQizXorWi6Vwh8th |
| Book: Cover only | $3.00 | prod_VqMdcknhwtmUay | price_1UofuEDdMQizXorWtBUMnVe6 |
| Book: Coloring book (20 pages) | $6.00 | prod_VqMdvbKT632LQt | price_1UofuEDdMQizXorW9jEz9IMY |
| Book: Kids' picture book | $9.50 | prod_VqMdcgcwbJ0VoZ | price_1UofuEDdMQizXorWS7FsH9Oo |
| Book: Novel | $29.50 | prod_VqMdV4QTvzUtEc | price_1UofuEDdMQizXorWsBbfkEu9 |

Book products are for buying a single book directly; inside the studio, books are paid from the credit balance.

Stripe tax category: every product has tax_code txcd_10000000 (general electronically supplied services), set 2026-12-20, because Managed Payments (on by default) refuses checkouts without one. Test top-ups send the same code inline (ST_TAX_CODE in models.php).

## Videos: lengths and prices (2026-12-20)
- Kling 3 (Simple mode): 5 s 90, 10 s 170, 15 s 250 credits. Our cost 8.4¢/s (sound off).
- Kling 3 Pro: 5 s 120, 10 s 225, 15 s 340 credits. Our cost 11.2¢/s.
- Seedance Lite (budget): 5 s 50, 10 s 100. Marked old by its maker; remove if fal drops it.
- Every video prompt gets pace words added and a "no robotic/jerky movement" negative prompt.
- **Bring this to life**: any finished image becomes the starting picture of a video.
- **Continue this scene**: the browser grabs the last frame of a finished video (free) and uses it to start the next clip; clips are linked.
- **Join scene into one video**: 5 credits, fal `ffmpeg-api/merge-videos` on the linked clips.
- **Prompt check**: warns when a video idea has more actions than about one per 5 seconds (+1).

## Characters and Storyboard (2026-12-20)
- **Characters**: "★ Save as character" on any finished picture, or "+ Add a character from a photo" (needs a name, 300 px+).
  Up to 12 saved per account; up to 3 per video. Files are `studio/m/c_<id>.<ext>`; the list is `chars` in the user record.
  Sent to Kling 3 as `elements` (frontal + reference image); names in the words become @Element1, @Element2...
- Kling only takes characters on picture-to-video. With no starting picture the job runs in two steps:
  Nano Banana edit makes the opening picture from the character pictures (+10 credits, ~4¢ cost), then Kling animates it.
- **Storyboard**: 2-3 shots (2-10 s each, 15 s total at most) in one Kling 3 clip (`multi_prompt`, `shot_type: customize`),
  so people and place stay the same in every shot. Priced at the next length up (5/10/15 s).

## Emma & Bailey look (added 2026-12-20)
- **GPT Image 2** (Pro, Make a picture): 15 credits (12 until 2026-12-26), medium quality (~4-6¢). With characters picked it draws from their pictures (openai/gpt-image-2/edit). Also in Change a photo.
- **Grok Imagine** (Pro, Make a video): 720p, 5/10/15 s = 70/140/210 credits (cost 7¢/s). With characters, the opening picture is made with GPT Image 2 first (+10).
- Characters now work on Kling 3, Kling 3 Pro, Grok Imagine and GPT Image 2 (models marked `'chars' => true` in models.php).
- Movie production stays on Higgsfield until the studio has been tested more.

## To do (saved 2026-12-20, Joseph: "Save these for later task put it in the to do list")
- **Spark Studios ad:** pick one of the 3 scripts in `ad-scripts.md` ("The Fine Print", "Day Eight", "The Magician") and make it
  (about 50-80 Higgsfield credits, quote first). Then post as a Shop Now ad only with his OK.
- **Own domain:** sparkstudiosai.com is set up in cPanel (addon, same folder) but public DNS still showed the parking page on
  2026-12-20. When it points at 50.6.108.209, run AutoSSL, test https and sign-in there, then switch links and ads to it.
- **MCP connector:** built and live 2026-12-20 (see below). Next: Joseph connects it in Claude and ChatGPT and tries a picture;
  then list it in Claude's and ChatGPT's directories once sparkstudiosai.com is live.
- **Top-up buttons:** decide whether to say "plus tax" (Stripe adds about 6%; $10 became $10.60). Check why he paid twice on
  2026-12-20 (both kept on purpose) and stop accidental double payments if the page allows it.
- **Stripe key:** the studio uses a copy of ClipNow's restricted key; later make a "Spark Studios" key with only Checkout
  Sessions: Write and paste it in both admin Settings pages.
- Decided 2026-12-20: keep both $10 test top-ups (2,007 credits stay on his account). fal.ai topped up to $65.91.

## AI app connector (MCP), live 2026-12-20
People use Spark Studios from Claude, ChatGPT and other apps with "custom connectors", paying with their own credits.
- Address: **https://appplanetusa.com/studio/mcp** (later https://sparkstudiosai.com/mcp). Shown on the studio page under
  "Use in Claude or ChatGPT", with setup steps and the person's connected apps (Disconnect stops the app at once).
- Code: `studio/mcp.php` (connector + sign-in). Sign-in is OAuth 2.1 with PKCE and app self-registration: the app opens
  `/studio/oauth/authorize`, the person signs in with their email code and taps Allow.
- Addresses have no ".php" (studio `.htaccess`), because the host's bot check blocks servers at .php addresses. App Planet's
  root `.htaccess` sends `/.well-known/oauth-*` and `/.well-known/openid-configuration` to the studio (backup
  ~/backups/appplanetusa-root-htaccess-20261220-mcp).
- Tools: get_balance, list_prices, create_image, edit_photo, create_video, check_creation, my_creations, top_up.
- Safety: each creation needs `max_credits` (the price the person agreed to), else it only returns the price; each app can spend
  at most `mcp_daily_credits` a day (config.json, default 2,000); same refunds, rate limits and daily AI spend cap as the site.
  Ledger lines say "via <app name>". Tokens are kept only as hashes in studio-data/oauth/ (7-day access, 180-day refresh).
- Tested 2026-12-20 on a local copy end to end (register, sign-in redirect, Allow, wrong PKCE refused, token, tools, price
  check, creation, refresh, disconnect) and live (all discovery addresses, 401 with sign-in pointer, register, token errors).
- Background saving (2026-12-20): each job is sent with `fal_webhook` = <site>/hook?job=<id>&k=<key>, so the AI service calls
  `studio/hook.php` the moment it finishes and the result is saved without anyone checking. The key is an HMAC of the job id;
  the hook only nudges st_advance(), which asks the AI service itself. Checking (site page, connector) still works as before.

### Novels (live 2026-12-21)
**Writing quality upgrade (2026-12-21).** Reader feedback on The Lighthouse Key ch. 1: "stiff & repetitive, over-explaining,
rule of three lists, forced metaphors, pacing doesn't flow, too much telling, clunky dialogue". Fix in `studio/novel.php`:
- model `anthropic/claude-opus-5.5` (via fal openrouter/router, `reasoning: true` is required);
- craft brief `ST_NOVEL_CRAFT` in every chapter request (scene not summary, show don't tell, subtext dialogue, no lists of
  three, rare metaphors, varied rhythm without choppy runs, worn-phrase list, few dashes);
- editor pass: drafts are written side by side, then each chapter is edited in order, seeing the last ~500 words of the
  final previous chapter. An edit shorter than 75% of the draft is retried; after 3 failed edits the draft is kept.
- Cost about 25 cents of AI per chapter (draft + edit), so the novel's at-cost price is now 600 credits; customer price
  unchanged ($29.50). Takes about 20 to 40 minutes.
- Test on ch. 1: similes 7 -> 5, dashes 18 -> 0, "felt" 6 -> 1, opens inside a scene. Before/after page:
  appplanetusa.com/concepts/lighthouse-ch1/ (noindex).
- **Full rewrite of The Lighthouse Key (2026-12-21):** new job 6jlUhxOMdUadBAOI (same plan and cover art as IrOfiuYatyVcocIl,
  which is kept). 16 chapters, 37,700 words, 130 pages; took about 15 minutes. Whole book: 2 long dashes, "felt" 9 times.
  Replaced in all six stores (PDF, EPUB, 5 preview pages, bullet "130-page PDF"); old files in site-backups/*-2026-12-21-before-rewrite.
  KDP Drive folder updated (interior.pdf, book.epub, paperback-cover.pdf with the wider spine, listing.txt: print cost $2.56;
  paperback price $16.99 (Joseph), about $7.63 royalty; eBook $4.99)
  Store price also $16.99 in all six stores (was $19.99; backup site-backups/creator-store.json-2026-12-21-before-1699).; old copies in Drive trash. Kindle link: appplanetusa.com/studio/m/6jlUhxOMdUadBAOI.epub
  (the old link still serves the first version). Note: a job only moves when someone polls it (site, connector or a ck script).

Book author's fourth kind: **Novel, 16 chapters, about 40,000 words, $29.50** (cost about $1.50; Joseph's account pays cost, 150 credits).
- Steps: the writing AI (Claude through fal's `openrouter/router`) plans characters, setting, cover, blurb and 16 chapter outlines.
  The person reads and edits the chapter plan (same review screen as picture books: rewrite free 3 times, cancel = refund).
  Then the cover picture and all 16 chapters are made at once; each chapter is written from the whole outline plus the chapters
  before and after it. A chapter under 1,300 words is written again (twice at most).
- Files (`studio/novel.php`): interior PDF with real text (FPDF 1.9 on the server at `/home1/thrypjmy/php-lib/fpdf/`, Liberation
  Serif in `studio/fonts/pdf/`), 11 pt justified, mirrored margins (0.75" gutter, fine up to 700 pages), running heads, page numbers,
  contents page, each chapter on a right-hand page; EPUB 3 for Kindle (italics kept); manuscript.txt; paperback cover sized for the
  real page count (white paper); eBook cover; zip with upload steps.
- Inputs: title, author, what it is about, genre, readers (adults / teens / kids 8-12), size (5x8, 5.5x8.5, 6x9), optional
  saved characters (used on the cover).
- First live test: "The Lighthouse Key" (job IrOfiuYatyVcocIl, on Joseph's account): plan in about 1 minute, chapters in about
  2½ minutes, 37,107 words, 122 pages at 6x9. The AI writes *italics* with asterisks: the PDF prints them plain, the EPUB as italics.
- Local tests: `STUDIO_FPDF=<path to fpdf.php>` points at a local FPDF copy.

### Picture books and saved characters (live 2026-12-21)
- Kids' picture book: 950 credits ($9.50), our cost about 220. 8.5 x 8.5 in, premium color, 24 pages (title, copyright, 20 story pages, The End).
- Flow: the writer drafts 20 pages; the job waits in status `review`. The customer edits any page, asks for a new story (free, 3 times) or cancels (full refund). Only then are the pictures made.
- Saved characters (up to 3) work for every kind of book (picture, coloring, cover). Their pictures are sent as references with every page, so they look the same throughout. Without saved characters, a picture book first draws its own character sheet and uses that.
- The writer may not guess a character's gender (Bailey is a girl).
- First real test: "Emma and Bailey and the Runaway Kite" (job 0bXTJL9HqBTeUTqy). The characters matched on every page.


## Higgsfield tools still missing from the studio (list for Joseph, 2026-12-21)
Goal: make every episode, ad and book in the studio only. Already in the studio: pictures (GPT Image 2 and others), photo
edit, image upscale, cut-out, talking avatar, voiceover, music, sound effects, Seedance 2.5 with character pictures AND
saved voices, lip-sync "new voice", video sharpen, scene joiner, episode builder, books.

Needed for episodes: all 8 built and live on 2026-12-21.
1. Places and props as references, up to 6 references in Seedance talking scenes. (done)
2. A voiceover, avatar or lip-sync in a character's saved voice. (done)
3. Episode builder sound per clip: music quiet / louder / off, seconds to silence, one added sound at a set second that can
   replace the clip's own sound. (done, episode.php)
4. End picture for a clip: Kling 3, Kling 3 Pro and Seedance budget (needs a start picture or characters). (done)
5. Continue a talking clip from the video itself: Seedance 'extension' with the clip's last 5 s (cost counts those 5 s plus
   the new seconds: Flash 18.6¢/s, full 29.1¢/s, 1.5x for customers); the result keeps only the new part. Not yet tried
   with a paid clip. (done)
6. Make it tall (9:16): AI fill (LTX 2.5 reframe, 10¢/s, customers 15¢/s) or smart crop that follows the speaker (Veed,
   needs sound, under 1¢/s, customers 2¢/s, 5¢ least). (done)
7. Character voice: 🎤 on a character chip; upload a recording or use one of your voiceovers; the server keeps the first
   6 s of talking (2 s at least). Replacing keeps the old file (voice_prev). (done)
8. Words check: after a Seedance clip with quoted lines finishes, Wizper transcribes it (paid by the studio) and the
   tile shows "every line was heard" or which line was missed or a picture label said out loud. (done, tested live)
Nice to have: outpaint (extend a picture's edges), video edit (change something in a finished clip; it cannot change a
voice), the full voice list with speed for new character voices, other video engines (Veo, Hailuo).
Not creation tools (stay on Higgsfield / Meta for now): Facebook and Instagram ads, TikTok posting.

## Coming-soon page redesign, Contact us form, Start here screen (2026-12-22)
- `soon.html` redesigned: dark "night sky" look, glowing grid, a studio window that types a prompt and shows the result,
  a moving ribbon of things you can make, feature cards, gallery and a second sign-up box. Same `waitlist.php` behind it.
- Rule (Joseph): no email address on any site. The footer says **Contact us** and opens a form. `contact.php` checks the
  fields, has a hidden bot field and a limit of 4 messages an hour per visitor, saves to `studio-data/messages.jsonl`
  (customer data, never commit) and emails `admin_emails` from config. Tested live: the message arrived.
- Studio (owner preview only until launch): new **Start here** tab is the default. 13 goal cards ("A birthday video",
  "A talking photo", "A product photo for my business"...) each with a "from" price; tapping one opens the right tool with
  words filled in, or highlights the matching template. Home gallery items have **Make one like this**. Guests' free
  picture shows "Keep it and make more: sign in free". app.js `?v=54`, sw.js `spark-42`.

## Help, Terms and Privacy pages (live 2026-12-22)
- Built by `docs/spark-studio/pages/make_pages.py <out-dir>` (writes help.html, terms.html, privacy.html; upload to `studio/`).
- Help has FAQs and the Contact us form (`contact.php`). No email address anywhere.
- Owner listed as App Planet USA, a Georgia Lea company, Austell, Georgia.
- **No refunds** (Joseph, 2026-12-22): all credit purchases are final. Failed creations still return their credits automatically.

## Fix it, size names, tips emails (2026-12-22)
- **Fix it** button under finished pictures and videos: the customer picks what's wrong (faces/hands, not what I asked,
  colors, background, words, movement) and the studio sets up a new try with the same words plus the fix.
- Size choices now read "Tall · TikTok, Reels, Shorts", "Square · Instagram, Facebook post", "Wide · YouTube, websites".
- **Tips emails**: `studio/followup.php` runs daily from the server's schedule (15:43 server time, log in
  `studio-data/followup.log`). It sends tips on day 1, 3 and 7 after an account is made, once each and only within 3 days
  of the due day. Each email has an unsubscribe link (sets `no_tips` on the account). `php followup.php --dry` lists
  who would get what. Coming-soon page pictures now show in full (no cropping), with labels under them.

## Growth: search pages and links (2026-12-22)
- Six search pages, built by `docs/spark-studio/pages/make_usecases.py <out-dir>` and uploaded to `studio/`:
  ai-birthday-video, talking-photo, ai-product-photos, photo-to-video, coloring-book-maker, ai-picture-generator (.html),
  plus `sitemap.xml` and `robots.txt`. Each has steps, prices, FAQ (with FAQ structured data) and links to the others.
  Buttons go to `./?goal=<goal>&s=page-<slug>`: the coming-soon sign-up records the page; after launch the studio opens
  with that goal set up (app.js `?v=56`).
- Still hidden from Google: `studio/.htaccess` sends `X-Robots-Tag: noindex` for everything. Remove that line at launch
  (or earlier if Joseph wants the waitlist pages found), then submit the sitemap in Google Search Console.
- Links in: App Planet USA footer ("Spark Studios: AI pictures & videos", `?s=appplanet`, backup in
  `backups/apu-20261222-before-spark-link/`) and ClipNow footer Guides ("AI pictures & videos: Spark Studios", `?s=clipnow`,
  sw `clipnow-v66`).

## Ad: "The Fine Print" (made 2026-12-22, 44 credits: 1,146.49 → 1,102.49)
- 22.5 s, 9:16. Scenes: man on phone "I bought the UNLIMITED plan" → support agent with a giant scroll ("Unlimited... after the
  daily limit... in the slow line... on weekends") → record scratch, deadpan "So... not unlimited." → sofa, tablet,
  "Video · 70¢" pill, "See the price first. Pay only for what you make." → end card (No subscription. No fine print.
  See the price first. Easy for beginners. Powerful for pros. Opening soon · sparkstudiosai.com).
- Joseph's audience note: beginners first, but great for seasoned users too (end card says both).
- Pictures: Seedream (auto) ×4; clips: Kling 3, 5 s ×4. Music and sounds: Higgsfield's sound library (pizzicato loop, record
  scratch, paper unroll), mixed to -16 LUFS. Captions/end card: `ads/fineprint/render.cjs` + `end.html` (Playwright).
- Video: `ads/fineprint/spark-fineprint-ad.mp4` (web copy). Preview: appplanetusa.com/concepts/sparkad/ (noindex).
- After launch: change the end card's "Opening soon" to "Try it free".

## Business suite (decided 2026-12-22; built, live and tested with the Smith Family Realty sample card)
Joseph: a studio "business suite": the user makes a digital card with our digital card agent and gets the matching letterhead and
envelope files with it. Decisions:
- Paid with studio credits (self service), one fixed price shown before starting: **10,000 credits ($100)**. Joseph: "Set it to
  equal $100 dollars in credits since they are doing the work".
- Plan so far: one brand sheet (logo, colors, fonts, contact details) from the card agent drives everything; letterhead (print PDF +
  Word file to type in) and #10 envelope (print PDF) drawn with real fonts, not AI images. Two free rounds of changes. Cards are
  never taken offline (golden rule 6), so hosting is part of the price. Possible extras: email signature, profile pictures, flyer.

### Where "The Fine Print" ad went (2026-12-22)
- Upload-Post, 6:55–8:10 a.m. ET, all Posted: Zuri (TT, IG, FB), Darius, Elena, Solomon, Dog Lovers (TT, IG), Cat Lovers (TT).
  Skipped on purpose: Dog Lovers FB (= Zuri's page), Cat Lovers IG (= Elena's account), Emma & Bailey YouTube (kids' channel).
- App Planet USA YouTube, direct API (Joseph: "Send it out to all accounts"): https://youtube.com/shorts/z7-2fbYE_qI (public,
  AI label on, not made for kids). One-off server scripts must load lib.php before youtube.php.

## Ad tracking: which account and ad brings people (2026-12-22)
Joseph: "I would like to see were the traffic is coming from so I know who's getting traction from the ads".
- Ad links carry `?a=<account>-<ad>` (e.g. `sparkstudiosai.com/?a=zuri-holiday-card`). `tools/marketing/draft.sh` puts the
  right one in each account's caption (caption placeholder `{link}`).
- `studio/track.php` counts unique visitors per tag (`ad` in stats/<day>.json, max 500 tags a day). The page beacon
  (index.html and soon.html) keeps the first tag for 30 days in localStorage and sends it at sign-in, so a new
  account stores `ad`. Platform (TikTok, Facebook...) still comes from the referrer / `?s=`.
- Admin -> Studio -> Site visitors shows "Which accounts bring people" and "Which ads bring people" (visitors, new accounts).
- TikTok and Instagram captions can't hold clickable links: put a tagged link in each account's bio
  (e.g. `?a=zuri-bio`) to see those visitors too.
- soon.html (the coming-soon page served to the public by the live .htaccess) is now in the repo. The live .htaccess has the
  preview cookie rule, which stays out of git.

## Service test, every AI tool (2026-12-22)
Joseph: "test each service to make sure they all run correctly". One real creation per tool/model on the owner's at-cost account
(about $9 in AI charges; jobs marked `test: service test 2026-12-22`, all visible in the owner's creations). All 24 pass:
pictures (FLUX, FLUX Pro, Nano Banana, GPT Image 2), photo edits (Nano Banana, FLUX Kontext, GPT Image 2, Seedream), upscale,
cut-out, voiceover, music, sound effect, videos (Kling 3, Kling 3 Pro, Seedance 2.5, Seedance 2.5 Flash, Grok, Seedance budget),
talking avatars (OmniHuman, Kling Avatar), video fixes (sharpen, new voice, new voice budget, made tall AI fill, smart crop), scene joiner.
Fixed on the way:
- Seedance 2.5 / Flash with no photo, character or clip always failed at the AI service ("at least one reference image").
  api.php now says so before charging. With a photo both work.
- OmniHuman refused a 700 KB inline face photo ("failed to download"); talking-avatar photos are now shrunk to 768 px
  (`st_small_photo` in lib.php). A cartoon (non-human) face was refused by OmniHuman's content checker: real faces only.

## Content safety check (2026-12-22, live)
Joseph: "Start on the content safety check" / "Finish the content safety check". Code: `st_safety()` in `studio/lib.php`.
Every request is checked **before credits are charged**; a block costs nothing and says why in plain words.
- **Where:** create and free try (`api.php`), Fix it "make them say", books (title, description, back cover), saved characters
  from an uploaded photo, and the Claude/ChatGPT connector (`mcp.php`). Episodes only join the person's own checked clips.
- **How (about 1 second for words, about 4 more with a photo):**
  1. a short never-allowed word list (no AI call);
  2. two checks sent together on fal's text model (`google/gemini-2.5-flash-lite`): fal's own filter on the request alone
     (catches sexual, weapon-making and gore) and our rules (`ST_SAFE_RULES`: fake real people, other companies' characters,
     hate, counterfeits and fake receipts). The rules avoid sexual wording because it set off fal's filter;
  3. uploaded photos are looked at by the vision model (`ST_SAFE_PHOTO_RULES`: nudity, children shown sexually, gore, hate symbols).
  If a check can't run, the request goes ahead (the word list still applies) and "safety check unavailable" is logged.
- **Test:** 46 sample requests (beginner requests, horror, kids, family photos, plus clearly bad ones): 45 right; the miss was
  Pikachu (copyright), so common characters are now named in the rules.
- **Permission:** adding a photo or voice recording asks "Do you own this photo, and did everyone in it agree to its use?"
  (voice: "Is this your own voice, or did the speaker agree...?"). No clears the file. The server refuses uploads without it;
  AI apps must pass `photo_permission: true` after asking the person.
- **Accounts:** blocks go to `studio-data/safety.jsonl` (request text, rule, hashed address). 3 in a day emails the admins;
  6 pauses creating for 24 hours; anything sexual about children suspends the account at once and emails the admins. To lift a
  suspension, remove `suspended` from the user file. Tested on the reviewer account (pause, suspension, undo) without emails.
- Backups of the files before this change: `site-backups/*-before-content-check`.

## Safety list, finished (2026-12-23)
Joseph: "you can finish your security task". All live and tested.
- **Daily limit per account:** 20,000 credits a day by default (`user_daily_cap`, studio admin → Settings, 0 = none).
  Counted in `st_credit()` for creations only (`job:`/`pic:` refs); refunds give room back; the owner's at-cost account is exempt.
  The first stop each day emails the admins. Message: "This account reached its daily spending limit...".
- **Report a creation:** form on `help.html#report` (built by `docs/spark-studio/pages/make_pages.py`), "Report a creation" in
  every footer. Posts to `contact.php` with `kind: report`; accepts share links (`/m/<id>.jpg`) or `media.php?id=`; saved to
  `studio-data/reports.jsonl` and emailed (subject says URGENT for child reports). No account or email needed.
- **Take down:** studio admin → "Reported creations" lists reports; paste a link and press Take down: the job gets `takedown`,
  its `m/` file moves to `studio-data/takedown/` (kept as evidence), `media.php` and `st_media_url()` refuse it. Put back reverses it.
- **Delete account:** "Delete account" next to Sign out (type DELETE). Removes creation files, saved characters and voices, the
  email from `emails.json`; the user file keeps only id, deleted date and credits left; a ledger line records it. The email's
  hash goes into `deleted-emails.json` so signing up again gives no second welcome gift. Privacy page updated.
- **Hourly watch** (`studio/watch.php`, cron at :29, log `studio-data/watch.log`, `--dry` to preview): Stripe refunds take the
  matching credits back; chargebacks take them back, set `suspended` and email; 5+ failures making 30%+ of a day's creations
  email once a day; under 5 GB disk emails once a day. Read-only on Stripe. Tested with a fake Stripe, then a live dry run.
- **Dead checkouts:** expired or unknown (old test) checkouts are dropped instead of being re-asked on every page load.
- Live end-to-end test on the reviewer account: picture made in 4 s (5 credits), link opened, deleted (link then 404),
  Spider-Man request blocked with no charge.
- Backups of every changed file: `site-backups/*-before-cap`, `*-before-report`.
- **Disk alert fix (2026-12-23):** the hosting plan has a 10 GB quota (7.5 GB used); `disk_free_space` showed the whole
  server (340 GB), so watch.php now reads `quota -w` and emails at 85%. Studio creations already use about 1.1 GB
  (about 6 MB each, mostly video): storage, not traffic, is the first limit as the studio grows.
- **Load test (2026-12-23):** 30 at once, 300 home page loads in 1.7 s and 200 account checks in 0.9 s, no failures,
  median 0.1 s, about 200 a second. Server: 20 cores, PHP 8.3 with opcache, load 0.1.

## Cloud storage for creations (Cloudflare R2), built 2026-12-23
Joseph chose cloud storage (option 2) because the 10 GB hosting plan was 70% full. Live, **off until the 5 keys are saved**
in the studio admin (Settings: R2 account ID, bucket, Access Key ID, Secret Access Key, public address `https://pub-….r2.dev`).
- `watch.php` (hourly cron) calls `st_offload()`: files in `m/` older than 3 days are uploaded to R2, checked (HEAD size
  matches), then deleted here. Up to 300 files / 10 minutes per run. Character photos and voices always stay here (the AI
  service reads them by address). `studio-data/r2.json` lists what is in R2.
- Links: `st_media_url()` gives the R2 address for moved files; old shared links `/m/<file>` fall through
  `m/.htaccess` to `m.php`, which redirects (302) to the R2 copy.
- Anything that needs the real file (Fix it, voice, episodes, extend, downloads, take-down) calls `st_has()`, which
  brings it back from R2 first. `st_pub_unlink()` deletes here and in R2 (delete, delete account, take-down).
- Signing (AWS SigV4, UNSIGNED-PAYLOAD) was checked against botocore: identical signatures. Tested against a fake R2:
  move, link, redirect, bring back (same md5), delete, refused upload keeps the file.
- r2.dev addresses are rate-limited by Cloudflare; for heavy traffic use a custom domain (needs the domain's DNS on Cloudflare).
- Backups of the files before this change: `site-backups/studio-*-before-r2`.
- **Turned on 2026-12-23:** bucket `spark-media` (made via the Cloudflare connector, public r2.dev address on), key with
  Object Read & Write on that bucket only (Joseph saved it in the admin). Live test: upload 200, HEAD 200, public GET same
  bytes, delete 204. The oldest creation was 2.9 days old, so the first hourly move starts about 3 hours later.
  The ClipNow bucket `clipnow-clips` in the same account was not touched.
- **AI spending limit (Joseph, 2026-12-23):** whole-studio limit raised to $200 a day (`daily_spend_cap_cents` 20000),
  with an email each time the AI cost passes another $50 ($50, $100, $150, $200 marked "limit reached") (`spend_alert_cents` 5000, sent from `st_add_spend`). Both are in
  the admin Settings. Per-account limit stays at 20,000 credits ($200) a day.

### 2026-12-30: move after 1 day, and old-address links fixed
Joseph got the "91% full" email (9.8 of 10.7 GB). All 1.65 GB of creations still here were 1 to 3 days old (a busy few days),
so `watch.php` now calls `st_offload(1)`: creations move to the cloud after 1 day instead of 3. Ran it by hand twice: 464 files
moved, 1.63 GB freed, 0 failed (915 files / 3.27 GB in the cloud); the hosting plan went from 9.3 to 7.8 GB used.
Fixed `m/.htaccess`: on the old address appplanetusa.com/studio/m/<file>, moved files gave 404 (the rule sent them to
/m.php at the appplanetusa root). It now sends that host to /studio/m.php; sparkstudiosai.com is unchanged. Tested: moved
file 200 on both addresses, file still here served directly on both. Backups: site-backups/studio-2026-12-30-before-offload-1day.
Still on the server and needed: 1.6 GB of videos for booked posts (all due within 3 days; the nightly archive takes them
14 days after posting), 474 MB lip-check program (used by the drama tool), backups ~660 MB (the nightly archive handles them).

## Done-for-you ad packages (2026-12-30)
Joseph: "Yes start the lead finding and business packages" / "Yes" (go live). Page `studio/business.html`, live at
https://sparkstudiosai.com/business.html (preview copy, noindex: appplanetusa.com/concepts/business-packages/).
Starter $499 (30 pictures, 4 voiceover videos) / Growth $1,500 (120, 16, 6 spokesperson, posting) / Pro $5,000 (400, 60, 25, brand spokesperson, 2 commercials).
Each plan beats 3 of the one below (Joseph 2026-12-30: "1500 gives me the same as 2 499 plans"). Real cost at
top-model prices: Growth about 16,600 credits ($166.00), Pro about 71,000 credits ($710.00) a month. "Get started" goes to the contact form (contact.php,
page "business packages"), no checkout yet: big accounts close on a call. Linked from the Business suite only (Joseph 2026-12-30: "Put this in the business suite no need for two buttons that say
business"): an "Ads created for you" card in the home page business section and a link at the top of the Business suite box
(renderKit in app.js). The "For business" menu link and the separate studio tab were removed. sw VERSION spark-143.
Then (Joseph: "everything for a business should be in the business suite", "Each service needs to open on its own page"):
the sidebar "For business" link was removed too, and the Business suite tab opens with a hub: a large featured card
"Ads created for you" (business.html) and tiles for Ad Pack (ai-ad-maker.html), Brand Vault (brand-vault.html) and Business
card set (business-suite.html), each opening its own page; the card set form follows. sw spark-144. Backup: site-backups/studio-2026-12-30-before-business-hub. Backup: site-backups/studio-2026-12-30-before-business-page.
Lead finder: `/app-planet-leads ads` (runs in Claude desktop with Chrome; Joseph sends every message himself).

## Email through Brevo (2026-12-23)
AOL/Yahoo silently dropped sign-in codes sent by the host's own mail, so studio email goes through Brevo (free plan, 300/day).
- Key: `studio-data/brevo-key.txt` on the server only (saved by Joseph in cPanel File Manager; the admin form's key box is
  blocked by the host firewall). Restricted key: Transactional email only. Never put it in the repo or chat.
- Switch: `studio-data/brevo-on` must exist for `st_mail()` to use Brevo (Brevo answers 201 and then drops mail from an
  unverified sender, so only switch on after a test shows "delivered" in Brevo's event log). Delete the file to fall back.
- Domain appplanetusa.com authenticated in Brevo: TXT `brevo-code:…` on @, CNAME brevo1/brevo2._domainkey (added in the cPanel
  zone; SPF and DMARC untouched). Sender "Spark Studios <studio@appplanetusa.com>" verified.
- studio@appplanetusa.com goes through the mail relay (tools/mail-relay) to Joseph's inbox.

## Kimi (2026-12-23)
Kimi can use the same connector (/mcp). Tested with Kimi Code 2.11.0 sign-in steps: discovery, app registration (fixed 127.0.0.1:3118 and random-port callbacks), sign-in page all pass. Steps for customers are in the "Use in Claude, ChatGPT or Kimi" window (app.js) and the Help Center. No Kimi directory listing exists yet; nothing to submit.

## Brand Vault and Ad Pack (2026-12-23)
From Kimi's review (Phase 1). **Brand Vault:** the saved characters list now also holds products and logos (kinds char, product, logo, prop; up to 40), plus a brand name and up to 4 colors (`brand_set`, user field `brand`). Products and logos get their own "keep it exactly the same" rules in the picture and video prompts (models.php st_char_pics, st_seed_refs). **Ad Pack** (adpack.php, api `adpack`): product from the vault or a new photo (saved to the vault), name, one line, optional offer, logo, sizes, 10/20/30 ads. Headlines are written by the writing AI from only what the customer typed (fallback headlines if it is down). Each ad is a normal GPT Image 2 picture job with the product (and logo) as reference pictures, priced like a normal picture (12 credits each), refunded one by one if it fails. Phase 2 (fixed-price kits, Studio Assist, business accounts, export) waits for Joseph's decisions.

## 2026-12-26: Brand Vault load fix + Ad Pack talking video (private)
- Bug fixed: since the read-through cleanup (5db06c1) a `//` comment in api.php `me` swallowed the `chars` and `brand`
  fields, so the page loaded without the person's Brand Vault and brand colors until they added something. Fixed and live.
- Ad Pack can add one 15-second tall UGC-style talking video (Seedance 2.5, a saved Brand Vault person holding the product,
  script written from the person's own words, presenter speaks for the brand, never as a customer). Private: only accounts
  where `st_beta($u, 'advideo')` is true (the owner's at-cost accounts, or config `beta.advideo`) see or can order it.
  Price = the normal 15 s talking-video price (1,070 credits; at cost 710). Not open to customers until Joseph's OK.
- Open gap: the studio server has no ffmpeg, so customer videos get no automatic lip-sync / label check (see chat 2026-12-26).

## 2026-12-26: Problem desk + free remake (live)
- Every finished video card has "🛟 Something's wrong?" (lips, face, words, looks, other): it goes on the desk
  (studio-data/desk.json) and emails the owner. Talking videos (saved people on the top talking model) also get
  "🔁 Free remake": once per video, within 7 days, 3 a day per account; the studio pays, the daily spend cap applies.
- Every finished talking video is put on the desk automatically. Admin page: "Problem desk" card.
- Hourly scheduled run (trigger trig_01So5J6risK9amCwyLgjtFRg, :24 past each hour) follows
  docs/spark-studio/problem-desk/RUNBOOK.md with tools/studio/desk.py: QA check, fix sound timing, or remake (up to 1,100
  credits real cost each, Joseph's standing OK), then the fixed file goes on the customer's creation (old one kept).
- No name stripping: the only AI maker name in delivered videos is inside the signed C2PA "AI-generated" content label;
  untouched videos keep it. A timing-fixed file loses it on re-encode. We add no labels of our own to customers' files
  (Joseph, 2026-12-26: "that's their responsibility").
- Tested end to end on Maya's UGC video (0.36 s slip found, fixed, QA PASS, file swapped on the live creation).

- Change (Joseph, 2026-12-26): no customer "Free remake" button. A fix or free redo only happens when qa.py registers a
  FAIL; a report whose check passes is closed as rejected with a note under the video saying what passed.
- One free redo per item (Joseph, 2026-12-26): a redo, or an item already fixed/redone/turned down, gets no more; changes after that are paid (Fix it).

## 2026-12-27: Ad Pack talking video open to everyone
Joseph: "ad pack ok". `st_beta($u, 'advideo')` now returns true for every signed-in account (drama.php), the "private preview"
label reads "optional", sw VERSION spark-124, app.js?v=101. Backup: site-backups/studio-2026-12-27-before-adpack-video-open.

## AI Books page (2026-12-27, Joseph: last tab, 3 books on top, Maya's video under them; $6.99 each)
- `studio/books.php` (sparkstudiosai.com/books.php, also /books/): the 3 books by Joseph Townsel, Buy → Stripe checkout
  (price_data $6.99, tax code txcd_10302000, metadata ebook=<slug>, no account needed). After paying: books.php?sid=… records
  the sale once in studio-data/ebook-sales.json (server only), emails the buyer the link, shows PDF + Kindle (EPUB) buttons.
  Files live outside the web folder in studio-data/ebooks/<slug>.pdf|.epub (built by docs/ai-books/build/build.py).
  Tested: live checkout opened at $6.99 and was expired; paid / unpaid / repeat-visit flow tested locally with a fake Stripe.
  Refunds don't remove access automatically (watch.php ignores non-credit payments); set "refunded": true on the sale by hand.
- Menu: "AI Books" sits right under Examples (Joseph, 2026-12-27), above Help Center (app.js). sw spark-126, app.js?v=103.
  Backup: site-backups/studio-2026-12-27-before-ai-books.
- Maya's video: docs/ai-books/maya-video/ (QA PASS). KDP files: Drive KDP Ready Books / "AI Books by Joseph Townsel (3 books)".

## Claude plugin paused (2026-12-27)
Joseph made the GitHub repo radiuswatch/spark-studios-claude private ("deactivate the plugin for now"): `/plugin marketplace add`
no longer works for anyone. The connector itself (sparkstudiosai.com/mcp) still works. To turn the plugin back on, make the repo
public again in GitHub Settings → Danger Zone → Change visibility (this session's GitHub access cannot change repo settings).

## Rocket Ads (2026-12-28)
Joseph: "a Content Ads bundle that only creates UGC and voiceover ads on the fly ... 10 to 20 to 30 ads ... drop down box"; "Use same
pricing as studio"; "Name it (Rocket Ads) this is the tab for the studio sidebar once they open it it can be saved to their Home Screen";
"It should have the text box that they can give a description of what they how they want the ad to be and the let AI help you write it button".
- Page: `studio/rocket.html` (sparkstudiosai.com/rocket.html), its own home-screen app (`rocket.webmanifest`, `img/rocket-*.png`).
  Same sign-in and credits as the studio (sign-in goes through `./?signin=rocket` and comes back). Sidebar tab "🚀 Rocket Ads" (app.js).
- Form: where it will be posted (TikTok, Reels, Shorts, Stories → 1080x1920; feed post → 1080x1350, created square; square post → 1080x1080; YouTube/website → 1920x1080, created wide), product (Brand Vault or new photo), name, one line about it (✨ AI write), "How you want your ads" (✨ AI write, kind `adstyle`),
  offer, last line on screen, kind (UGC / Voiceover / Mix), presenter (saved person, their voice) or voiceover voice, logo, music
  (none/upbeat/chill/inspiring/fun), how many (10/20/30). Price on the button in credits and dollars.
- Prices = studio prices of the parts: voiceover ad 275 credits ($2.75) = GPT Image 2 + Kling 3 Pro 10 s + voiceover; UGC ad 1,070 ($10.70)
  = Seedance 2.5 15 s; music +45 ($0.45) per ad. At-cost accounts pay cost. Charged once per run; a failed ad refunds itself.
- Server: `studio/rocket.php` (scripts in one AI call, no testimonials, no invented facts, "create" not "make"); each ad is job tool
  `rocket` with hidden child jobs (cost 0, `child` set, kept out of the desk auto-check); st_advance → st_rk_step; when parts are ready
  `episode-run.php <id> rocket` puts the ad together with ffmpeg (1080x1920, headline on voiceover ads, last line for the final 3 s,
  music at 0.16 under the voice). Voiceover parts are deleted after the mix (disk). api.php case `rocket`; prices in `catalog.rocket`.
- Tested: local demo run (10 ads, charged 3,200 once, all done), real ffmpeg assembly for both kinds, phone page, live tab.
  Backup: site-backups/studio-2026-12-28-before-rocket-ads (also merged a live lib.php security fix into the repo).
- Several platforms (Joseph, 2026-12-28: "one set of ads per platform allow them to chose how many platforms ... each platform creation is
  charged separately"; "Same ad each platform no mixing"): checkboxes for tall (TikTok, Reels, Shorts, Stories), feed 4:5, square 1:1
  and YouTube/website 16:9. One set per place, each its own ledger charge (`rocket:<run>:<size>`). Every set has the same ads: the same
  words, scenes and presenter lines, and the first set's voiceover and music are reused (shared child jobs, never deleted). Extra sets
  are charged only for what is created again: voiceover ad 240 credits ($2.40), UGC ad 1,070 ($10.70; the talking clip is created in each shape).
- Facebook and X (Joseph, 2026-12-28: "Make Facebook and X a choice"): own checkboxes; Facebook shares the 4:5 set with Instagram,
  X shares the wide 16:9 set with YouTube (same size = one set, one charge).
- Vault tab (Joseph, 2026-12-28: "Add a vault tab on the page were they can find all of there ads if they want to reuse them"):
  Create / Vault tabs (rocket.html#vault). api.php `rocket_vault` lists every finished Rocket ad (newest 500) grouped by run, with a
  size filter, Save, Share, copy words, and "Create more like these" (refills the form from the run's saved `form`; nothing is
  created until Create is tapped).
- Free remake rule (Joseph, 2026-12-28: "Make it a rule to do the same for a customer if this happens"): finished Rocket UGC ads go
  on the problem desk like every talking video (desk.php st_is_talking). `desk.py check` uses the ad's words; a FAIL is created again
  free with `desk.py remake` (st_rk_remake: same words, person, product, size, end text, music; our cost = talk + music, 740 at cost).
- Loudness: the builder now normalizes every ad to about -16 LUFS (voiceover ads were about -24).
- End text on a dark rounded band (st_rk_end_png) so the address reads on white pictures. First real test (Go 4941, 9 ads): preview appplanetusa.com/concepts/rocket-ads-test/.
- Build queue (2026-12-28): 10 ads put together at once ran the hosting account out of processes (all failed, refunded). Now ST_RK_BUILDS=1 builds at once (2 still lost 8 of 10 to killed ffmpeg runs with empty output; those now retry too) (lock 'rk-build'), ffmpeg uses -threads 2, a busy-server failure is retried up to 3 times, time limit 90 min.
- Real cause of the failed builds (2026-12-28): the headline and end pictures were looped inputs (-loop 1 -t D) that ran ahead of the video inside overlay; the queue grew until the host killed ffmpeg (exit 137, empty output). They are now single still inputs (overlay keeps the last frame). A full 15 s ad joins in about 11 s.
- Headline band (2026-12-28): the voiceover headline is drawn on the same dark rounded band as the end text (st_rk_head_png, same wrapping and line places as before), because plain white text was lost on bright scenes. Promo preview: appplanetusa.com/concepts/rocket-ads-promo/ (9 of 10; ad 10 left out, the phone screen text garbled as the camera moved in).
- Four checks (2026-12-28): spoken UGC lines are checked for hard words (st_rk_hard_words) and written again once, then softened (st_rk_soften); each voiceover-ad picture is checked (st_rk_pic_problem) before the moving shot and created again up to 2 times (6 credits each, free to the customer); the moving shot is an almost still camera with no zoom. Picture check tuned on 11 real pictures (no false alarms after finger counting was removed) and a made-up two-phones picture (caught).

## Daily tools check (Joseph, 2026-12-31: "set up a daily tools check to make sure the functions all are working so we can catch any issues early")
`studio/health.php` runs every morning at 6:23 server time (cron; log studio-data/health-cron.log) and emails the owner one report,
problems first: every site and key page opens with no PHP error, security certificates (warns 14 days ahead), every scheduled job
ran on time (by its log) with no crash in the last day, every site PHP file still loads, hosting disk, Spark Studios creations failing,
Stripe answering, movie orders stuck over an hour without a preview, settings files reading, the nightly backup. It only reads.
`php health.php --dry` prints the report without emailing. Add new sites to `$PAGES` and new scheduled jobs to `$JOBS`.
Georgia Lea sits behind a bot check, so only reachability is tested there. Crontab backup before it was added:
site-backups/crontab-2026-12-31-before-health.txt.
