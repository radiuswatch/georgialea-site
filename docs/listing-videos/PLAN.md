# Listing Video Tours (App Planet USA) — plan

Joseph 2026-12-17, after an AI real-estate reel on Instagram: "How can I automate this process to generate passive income",
then "Yes make the plan and sample but in the automated process I don't want higgsfiled to be shown at no time or any other
AI tools that are being used in the background".

## What we sell
A realtor uploads 8-12 listing photos and gets a 30-45 s video tour of the home: smooth camera moves through each room,
music, address, price, beds/baths and the realtor's name and phone. Two files: phone (9:16) for Reels/TikTok/Shorts and
wide (16:9) for YouTube, MLS and Zillow-style sites.

Packages (prices are Joseph's call; numbers below are only a starting point to compare against cost):
- Single listing: one tour, both sizes.
- Monthly plan: up to N listings a month, for agents who list often (recurring income).
- Add-on: we post it for them (same posting system as the Dog Lovers videos).

## Brand rule: our name only (Joseph, 2026-12-17)
Customers never see Higgsfield or any AI tool or model name, anywhere:
- Order page, checkout, emails, receipts, FAQ and admin messages say "App Planet USA" / "our video studio" only.
- Video files are named `<street>-tour-phone.mp4` / `-wide.mp4`, with all file metadata stripped
  (`ffmpeg -map_metadata -1 -metadata title=... -metadata comment="App Planet USA"`), so no encoder, tool or model tags.
- Delivery links point to our own server (appplanetusa.com), never to Higgsfield or CDN links. Files are downloaded,
  rebuilt and re-uploaded by us before the customer gets them.
- No tool watermarks or logos in the frames; our end card only (App Planet USA + the realtor's details).
- Tool names stay only in our private notes and code (this repo), never in anything a customer can open.
- What we DO say (required, but generic): "Video created from your photos; motion is computer-generated". Many MLS rules
  require virtually changed media to be marked, so the order form and the video description carry that generic line.

## Automated flow (same pattern as personalized coloring-book orders)
1. **Order page** `appplanetusa.com/listing-video/`: package, photo upload (8-12 JPG/PNG), address, price, beds/baths, agent
   name/phone/logo, music mood. Checkbox: "I own these photos or have permission to use them". Stripe checkout.
2. **Order record** saved on our server (portal-data, never in git). Status: paid -> building -> ready -> delivered.
3. **Scheduled task** (hourly, like the personalized-orders task) picks up paid orders:
   - checks photos (count, size, not blurry, no people's faces close up);
   - makes one 5 s clip per photo (gentle push-in / pan, nothing invented: no added furniture or changed rooms);
   - checks every clip frame by frame for warped walls, melting objects or changed rooms; redoes or falls back to a
     plain Ken Burns move on the original photo (free) if a clip fails;
   - joins the clips with music, address/price titles and the agent end card; makes phone + wide versions;
   - strips metadata, uploads to our server, emails the agent a branded link.
4. **Admin tile** on the portal: today's orders, status, cost per order, a "redo" button.
5. **Monthly plan**: Stripe subscription; the page shows listings left this month.

## Cost per order (from the sample)
- One 5 s clip at 720p: 5 credits (quoted today). 10 photos = about 50 credits per tour, plus redos.
- Ken Burns fallback and assembly: free (done on our side).
- The sample will give the real number including redos; set prices so each order clears cost with margin.
- **Sample result (2026-12-17):** 8 photos, 8 clips, no redos needed = 40 credits for the clips. Assembly (titles, music, both sizes) is free. 40.3 s tour, wide 50 MB + phone 23 MB. Files checked: no tool names or encoder tags.

## Getting realtors (the part that is not passive)
- The sample tour as an ad (no prices, no income claims, #ad).
- ClipNow clippers post sample tours; App Planet USA digital cards for agents include a "Get a video tour" link.
- Offer one free tour to the first few local agents in exchange for permission to show it as an example.

## Risks and rules
- Photo rights: agent confirms ownership/permission at checkout.
- Honest media: no fake rooms, furniture or views; the clip must match the real photo. Generic "computer-generated motion" line.
- Fair housing wording in titles (no "perfect for families" etc.); titles use only facts the agent gives.
- Refund/redo policy: one free redo per order.

## Sample (Joseph approved making one)
Demo home (fictional, made for the sample, not a real listing), 8 rooms, phone + wide versions, built exactly the way
orders will be built, branded App Planet USA only.

## Order page (built 2026-12-17)
Joseph: "Build the page allow the agent to choose the music file and choose if they want the shadow version", prices
"$99 three listings or more $49 each", "Make the sounds library expansive in categories", "Make this landing page beautiful
and elegant very high end".
- Live (not linked anywhere, `noindex` until the builder runs on its own): https://appplanetusa.com/listing-video/
  Server files (App Planet USA is live-only, not in this repo): `portal/listing-video.php` (page, checkout, orders, delivery),
  `listing-video/index.php`, `listing-video/sample/` (hero loop, posters, the two sample tours), `listing-video/music/<key>.mp3`.
  Hooks: `stripe-events.php` (client_reference_id `LVT-<order>`), `creator-shop.php` cs_sweep → `lv_tick()`.
  Backups: site-backups/stripe-events.php.2026-12-17-before-listing-video, creator-shop.php.2026-12-17-before-listing-video.
- Own design (not the store look): navy / ivory / gold, Cormorant Garamond + Manrope, hero video loop, sample phone + wide,
  steps, features, pricing cards, order form, FAQ. Checked on iPhone 13 and desktop; no tool names anywhere in the page.
- Form: 1 tour $99 or a pack of 3-20 at $49 each (first listing now, the rest from a private pack page, no new payment);
  6-12 photos in tour order with optional room names; listing facts; music from the library by category (play buttons),
  the agent's own file (rights checkbox) or none; phone style `blur` ("Blurred edges", the shadow version) or `full`
  (full screen, sides cropped); agent name/phone/brokerage; photo-rights and computer-generated-motion checkboxes.
- Stripe: one-time payment, tax code txcd_10302000 (required by Managed Payments, same as our other digital products).
- Data: portal-data/listing-videos.json {orders, packs}; portal-data/listing-videos/<order>/ photo-N.jpg, music.<ext>,
  order.json (what the builder reads). The builder drops tour-phone.mp4 + tour-wide.mp4 there; lv_tick emails the agent
  their order page, which streams/downloads the files from our server named `<street>-tour-phone.mp4`. Unpaid orders'
  photos are deleted after 4 days. While an order is open each photo/music file has a private .b64 copy for the builder.
- Music library: 10 categories x 3 tracks (keys in LV_MUSIC). A track shows on the page once its mp3 is uploaded.
  Library sound-effect downloads may be used in only one video each, so the page's tracks must be our own generated
  music (about 8.72 credits per 60 s track).
- Still to do: generate + upload the 30 tracks; tour.py options for `style=full`, `music=none/own/<key>`; the hourly
  builder task (runbook like personalized-auto); admin tile; then remove noindex and link it.

## 2026-12-17 (later): music library, demo, approvals
- **Music library (Go 262, credits 1657.20 → 1395.60):** 30 of our own 60 s instrumental tracks, 3 in each of the 10 categories,
  at `public_html/appplanetusa/listing-video/music/<key>.mp3` (keys as in LV_MUSIC). Checked: all different, no singing or words,
  loudness-matched (-16 LUFS), file tags stripped. We own these outright, so they can go in any number of tours (the library tracks
  we used before could not). A track only shows on the form when its file is on the server.
- **Demo for agents:** `/listing-video/?demo=1` shows the exact private delivery page an agent gets, with the sample tour and
  download buttons. Linked from the landing page ("See a finished tour" in the hero, "See a finished delivery" under the sample).
  The sample tours now use our own track "New Chapter" (piano-2).
- **Approvals (Joseph: "I would like to get a notification to approve the finished tours I should be able to turn this on and off
  in my admin portal tab named Home Tours"):** new admin tab **Home Tours** (admin.php?tab=homes, badge = tours waiting).
  - With approvals ON (the default) a finished tour goes to status `review`, Joseph gets an "Approve: video tour of …" email,
    and the agent sees "final quality check" on their page. In the tab he watches both versions and presses **Approve and send
    to agent**, or **Send back for a redo** with a note (the files are kept as `rejected-<time>-*.mp4`, status goes back to `paid`).
  - With approvals OFF, finished tours are emailed to the agent automatically (the old way).
  - Switch stored in listing-videos.json `settings.approve`. Code: lv_tick / lv_deliver / lv_admin_post / lv_admin_view in
    portal/listing-video.php; admin.php (lv_ actions, tab, `play` route for staff-only video streaming); lib.php admin_tabs.
  - Backups: site-backups/{listing-video,admin,lib}.php.2026-12-17-before-home-tours.
- **Contact form + rounded design (2026-12-17):** "Contact us" (footer, delivery page, link-not-found page) opens a pop-up form
  (name, email, optional phone, topic, message, hidden spam trap). It posts `a=contact` to /listing-video/ and emails the owner
  with Reply-To set to the agent; the delivery page also sends the listing address. No email address is shown on the pages
  anymore. Buttons are pill-shaped, and cards, boxes and fields have rounded corners. Price line under the hero buttons is gold;
  both hero buttons are gold. Backup: site-backups/listing-video.php.2026-12-17-before-contact-round.
- **My Tours: each agent's own portal (2026-12-17, Joseph: "give each customer a portal that they can track all listing that
  they order are housed"):** /listing-video/?account. No password: the agent enters their email and gets a one-time sign-in link
  (30 minutes; only sent if that email has tours; the page says the same thing either way). Signed in = a 30-day cookie
  (`lv_acct`, HMAC-signed with `settings.secret` in listing-videos.json, path /listing-video/, HttpOnly, Secure).
  The page shows counts (ordered / ready / in progress / prepaid left), any pack with a "Send a listing" button, and a card per
  listing: cover photo (first listing photo, served through the order's private link `&f=cover`), status, date, music, and
  Watch / Phone version / Wide version buttons when ready. Unpaid checkouts are left out. "My Tours" is in the header of every
  tour page, and the order-received and tour-ready emails link to it. Backup: listing-video.php.2026-12-17-before-my-tours.
- **iPad/iPhone fix (2026-12-17):** Joseph's iPad showed a crossed-out play button on every video. Cause: the final join step in
  tour.py let the output become H.264 "High 4:4:4" (yuv444p), which Apple devices can't play (Chrome can, so desktop checks
  passed). Fixed tour.py (final encode forces `-pix_fmt yuv420p -profile:v high -level:v 4.1`), re-encoded hero.mp4 and both
  sample tours the same way, and added `?v=2` to their links so devices drop cached copies.
  **Rule: every video we deliver must be High profile, yuv420p. Check with ffprobe before upload; desktop Chrome is not proof.**
- **Price change (Joseph, 2026-12-17: "Update the price to $79.99 for one and $49.99 3 or more"):** LV_ONE 7999, LV_EACH 4999.
  Landing hero "From $49.99 per listing", price cards, order form total (3 tours = $149.97) and Stripe checkout all read these.
  Earlier prices were $99 / $49. Backup: listing-video.php.2026-12-17-before-price-7999.
- **Trial codes (Joseph, 2026-12-17: "Add a test code generator to the home tour page so I can give a agent to try once but it has
  sample over the screen that says not for use sample"; then "Make the watermark fade in and out not stay on screen"; "Make it 3
  seconds"):** Home Tours tab → **Trial codes**: "Make a trial code" (optional note: who it's for) → code like `HT-7K3M9Q` with a
  **Copy link** button (`/listing-video/?trial=CODE#order`) and **Turn off**. The link opens the order form in trial mode (no
  prices, no payment, email + listing + photos + music, button "Start my free trial"). Rules: each code works once; each email gets
  one trial ever. The order is created as paid with `trial: CODE`; the agent gets "Free trial received" and Joseph gets "Trial tour
  started". order.json gets `sample: true, watermark: true`; tour.py then shows "SAMPLE TOUR" on the opening card and a
  "SAMPLE · NOT FOR USE" mark (dark band + diagonal repeats) that is on screen 3 s (0.5 s fade in, 2 s, 0.5 s fade out), hidden
  3 s, repeating to the end. Delivery email, order page, My Tours and the admin list all say "Free trial". Codes live in
  listing-videos.json `codes`. Backup: listing-video.php.2026-12-17-before-trial-codes.

## Price change (Joseph, 2026-12-17, second change)
- One tour $69.99 (`LV_ONE = 6999`), 3 or more $39.99 each (`LV_EACH = 3999`; 3 = $119.97). Hero line "From $39.99 per listing".
- Earlier the same day: $79.99 / $49.99; before that $99 / $49.
- Backup: site-backups/listing-video.php.2026-12-17-before-price-6999. Checked live on a phone: no old prices left.
- Same day, whole dollars (Joseph: "use regular numbers"): $69 one (`LV_ONE = 6900`), $39 each for 3+ (`LV_EACH = 3900`; 3 = $117). Backup listing-video.php.2026-12-17-before-price-6900.
- Same day: all numbers on the tour pages use regular full-height digits (CSS `font-variant-numeric:lining-nums`; the serif font defaults to old-style digits). Backup listing-video.php.2026-12-17-before-lining-nums.

## Low-credit alert (Joseph, 2026-12-17)
- Scheduled task "Tour credits low alert" (trig_011YRLomcmDgLfN5TbrBF9wD), daily 12:47 PM ET, runs in the main session.
- Checks the credit balance; under 300 credits (about 5 tours at ~60 credits each) it emails Joseph and says so in chat.
- It runs in the main session because new sessions can't carry the credit and email connectors. If that session ends, recreate it.

## Darius listing-tour ad (2026-12-17, waiting for Joseph's approval)
- 44.8 s, 9:16. Darius (AI spokesperson, blue suit) in front of a luxury home → walks in with an iPad → real recording
  of our order form on an iPad (no order placed) → sample tour on the TV → "To all agents, it's just that simple.
  Let's get your listing in motion." → end card (appplanetusa.com/listing-video, from $39).
- Voice: Darius's voice from his App Planet card ad. Talking clips are lip-synced; checked with
  `tools/video-qa/lipsync_check.py` and a whisper transcript of the finished ad.
- Caught in QA: the first talking clip repeated "dollar listing, more than still photos" after the line ended. Cut it.
  **Rule: always transcribe each talking clip on its own; a clip can add words after the script ends.**
- After approval: add it to the listing-video home page.
- Ending remade (Go 145, used 117.8): new confident voice lines + two new lip-synced closing clips, played at 1.1x
  (rest of the ad at 1.2x). **Lesson: the lip-sync model re-times the voice (slower, sometimes extra words), so
  never speed its clips past about 1.2x (sounds robotic). If a line is too slow, re-record it, don't speed it.**
- First line reworded (Joseph, Go 75, used 66.8): "Agents, from starter homes to million-dollar estates, every listing
  deserves more than still photos." New driveway clip at 1.1x; captions in Inter SemiBold 56 with a soft shadow
  (scratchpad mkcap.py style). Final ad 38.1 s. Waiting for approval before it goes on the home page.

## Monthly plans (live 2026-12-17)
Joseph approved: keep pay-per-tour ($69 one, $39 each for 3+) and add **Starter $99/mo (3 tours), Pro $179/mo (6, "Most popular"),
Team $349/mo (15, shared by the team)**. Extra tours $29 for members; unused tours roll over for one month; cancel anytime in My Tours.
Hero now says "From $29 per listing" (Joseph: "The price gets as low as $29").
- Code (live only, portal/listing-video.php): LV_PLANS, LV_EXTRA, lv_join (Stripe subscription, client_reference_id LVS-<member>,
  metadata kind listing_video_member), lv_member_paid / _sub / _renewed / _cancel / _tick. stripe-events.php routes LVS- and
  kind listing_video_member (subscription changes, invoice.paid renewals).
- Each member gets a member pack (packs[].member). Renewal: left = tours + min(left, tours). At 0 left, the member page sells an
  extra tour ($29, one-time checkout, order.extra). Member orders carry kit=true, 24-hour promise, optional headshot/logo
  (kept for next listings), and a public tour page ?t=<pub> for the QR code.
- Member kit (built 2026-12-17). For an order with kit=true the builder runs:
  1. `tour.py order.json` (headshot.jpg / logo.jpg beside it if sent). Makes the branded phone + wide tours (round headshot with a
     gold ring, logo on a white plate), plus `-mls` (wide, no agent/logo/company; ends "Thank you for watching" + address) and
     three 19 s phone clips `-listed`, `-open` (uses order.open_house, else "Contact me for showing times"), `-sold` (no price).
  2. `qr.py order.json` makes `<slug>-qr.png` pointing at order.tour_url (the public ?t= page). Check it decodes.
  3. Upload into portal-data/listing-videos/<order id>/ as tour-phone.mp4, tour-wide.mp4, tour-mls.mp4, tour-listed.mp4,
     tour-open.mp4, tour-sold.mp4 and qr.png (upload.mjs with UPDIR). lv_tick holds delivery of a kit order until all are there.
  The order page then shows a "Member kit / Ready to share" section with the 3 clips, the MLS download and the QR code.
- Buyers' tour page (?t=): "Presented by <agent>" then a "Contact <first name>" button (no phone number, Joseph 2026-12-17). It opens a
  form (name, email, optional phone, message prefilled with a showing request); POST a=ask emails the agent (Reply-To = buyer).
  The agent's email is never shown. Rate limited (lv-ask, 6) with a honeypot field.
- Every video on the order page has a "Save to Photos / Share" button (2026-12-17): on phones/iPads it loads the video and opens
  the share sheet (Save Video, Instagram, Messages...); if iOS needs a second tap it says "Ready: tap to save"; computers download.
- The Darius ad is on the page (#watch, listing-video/sample/darius-ad.mp4 + .jpg). Big binary uploads: use tools/cpanel/upload.mjs
  directly (cp_save's check compares through the text API and reports FAILED for binaries).
- Test portal for the owner: a test member (test=true, Pro, 5 of 6 left) with one finished demo tour (kit files included, sample branding); sign in at My Tours with his
  email. Test members are left out of the admin's monthly revenue.

## On the App Planet USA home page (2026-12-17)
Joseph: "Put the Darius ad on the home page". appplanetusa.com/index.html (live only) has a "Home Tours" menu link and a
`#home-tours` section after Website Design: the Darius ad (listing-video/sample/darius-ad.mp4 + .jpg poster) in a phone frame,
"For Real Estate Agents / Every listing, in motion.", four points (phone + wide, music + Save to Photos, plan kit, from $29 ·
single $69) and buttons Order a Home Tour (/listing-video/) and See a Finished Tour (?demo=1). Backup:
site-backups/appplanetusa-index.html.bak-20261217-2350. If prices change, update this section too.

## Automatic builder (Joseph 2026-12-17: "Yes automate it but I still have to approve them")
- Runbook: `docs/listing-videos/RUNBOOK.md`; helper `tours.py` (pending / fetch / build / upload). Hourly scheduled task
  "Home tour builder" in the main session. It builds paid orders and uploads them; the server then puts them in "Final check"
  and emails Joseph to approve. Nothing reaches the agent until he presses Approve and send (admin → Home Tours).
- Builds run in this container (ffmpeg here); title font bundled at `docs/listing-videos/fonts/Montserrat-ExtraBold.ttf` (OFL).
- tour.py now also handles the order choices: `style: full` (fills the phone, sides cropped), music "none" (silent track),
  the agent's own music file, and photos without a room name (no room tab).
- Library music downloads use curl: the site firewall answers Python and bare browser names with 406.
- Tested 2026-12-17 with stand-in clips (no credits): plan order (full screen, no music, kit + QR) and a regular order
  (blurred edges, library song): all files OK (High, yuv420p, no encoder or tool tags).
- Credits: about 5 per photo (40-60 per tour). Standing OK: up to 60 credits per paid order, redos included (Joseph 2026-12-18: "Go 60 per tour").

## Public (Joseph 2026-12-18: "Remove noindex and link Home Tours everywhere")
- /listing-video/ is now indexed (the X-Robots-Tag noindex stays only on pack/trial links, order, account, buyer and file pages)
  and is in appplanetusa.com/sitemap.xml (priority 0.9).
- "Home Tours" links: menu on ai-spokesperson, church-websites, marketing, webdesign (index already had #home-tours);
  footer on index, ai-spokesperson, church-websites, marketing, privacy, terms. The stand-alone order forms (advertise, book,
  holiday-cards, partner-program, request, intake, card-order) have no menu or footer, so no link there.
- webdesign.html: the extra link made the header overflow 18 px at 1280 wide; a small style block tightens the menu at
  1001-1360 px and 821-1000 px and hides the in-page "Examples" shortcut at 821-1100 px. Checked 821-1440 px: fits.
- Backups: site-backups/*-2026-12-18-before-hometours-links and listing-video.php-2026-12-18-before-index.
- 2026-12-18 (Joseph: "This says 48hrs it should say 24 hrs"): LV_HOURS = 24, so every tour now promises 24 hours (page steps,
  price cards, order form, order status, emails). Plan members keep "front of the line" priority. Swept every public
  appplanetusa.com page: no 48-hour text left. Backup: site-backups/listing-video.php-2026-12-18-before-24h.
- 2026-12-18 (Joseph: "Make it same day for members"): LV_MEMBER_HOURS = 12. Plan wording now says "Same-day priority
  delivery" / "same-day delivery (within 12 hours)"; regular tours stay at 24 hours. The builder takes plan members first.
  Backup: site-backups/listing-video.php-2026-12-18-before-sameday.
- Home page #home-tours list now says "Monthly plans add **same-day delivery**, Just Listed, ..." (backup
  site-backups/appplanetusa-index.html-2026-12-18-before-sameday).
- 2026-12-18 (Joseph: "It keeps using the word (send) I think create is a better word"): every customer-facing "send a
  listing" now says "create" (create your first/next listing, create listings whenever you're ready, keep creating listings,
  emails too). Photo/music errors and the hero say "upload" ("Upload your listing photos."), also on the App Planet home page.
  Admin wording ("Approve and send to agent") and "Send message" buttons unchanged. Backups: site-backups/*-2026-12-18-before-create.
- 2026-12-18 (Joseph: "Change the plan perk wording too"): Starter perk now "Priority in our studio: same-day delivery"
  (was "Same-day priority delivery"). Backup: site-backups/listing-video.php-2026-12-18-before-perk.

## Free first tour giveaway (Joseph 2026-12-18: "Let's make the first tour free for everyone limited time till January 1st")
- Until midnight Jan 1 Eastern (LV_FREE_END), a single tour (not a pack or plan) is free if the email AND phone number never had
  a tour (paid, free or trial; unpaid checkouts don't count). Checked again inside the data lock. Free orders skip Stripe, go
  straight to `paid` with `promo: free-first`, amount 0; the agent gets the usual "received" email plus a free-tour line;
  Joseph gets "Free first tour: <address>". Repeat email/phone or returning customers go to normal checkout ($69).
- No watermark (it's a real tour). The builder treats it like any paid order (60-credit OK, ~$2-3 each); Joseph still approves.
- Page: hero badge "LIMITED TIME · Your first tour is free until January 1", One listing card "Free ~~$69~~", order choice
  "Free / your first tour, until Jan 1 (then $69)", Total "Free", button "Create my free tour" (packs: "Continue to secure
  payment"), note "one per agent, no payment needed". All of it switches off by itself after the end time.
- appplanetusa.com home page: badge in the #home-tours section, centered right above the Darius ad (Joseph: "Make it bigger
  and center it", then "Place it right above the Darius ad"): "LIMITED TIME" tag over "Real estate agents: your first home
  tour is free until January 1", links to /listing-video/#order; a small script removes it after the end time. After Jan 1, delete
  that block and its style (marked "free home tour badge (2026-12-18)").
- Tested locally: new agent → free; same email again, same phone with another email, returning customer → checkout.
- Backups: site-backups/listing-video.php-2026-12-18-before-free, appplanetusa-index.html-2026-12-18-before-freebadge.
- 2026-12-18 (Joseph, photo of the tours page: "Still not in the correct place"): the tours page badge moved out of the hero to
  right above the Darius ad (#watch), bigger (navy card, gold LIMITED TIME tag, 30 px serif line) and centered. Backup:
  site-backups/listing-video.php-2026-12-18-before-badgemove. The appplanetusa.com home page badge (above the Darius ad in
  #home-tours) stays.
- 2026-12-18 (Joseph: "No remove it from appplanet"): the giveaway badge is removed from the appplanetusa.com home page
  (page is byte-for-byte back to before the badge). The offer shows only on the tours page now. Backup of the badge version:
  site-backups/appplanetusa-index.html-2026-12-18-before-badge-removal.

### Capital "Free" (2026-12-18)
Joseph: "Capitalize Free". The giveaway wording on the tours page now says "Free": the badge ("Your first tour is **Free** until January 1"), the button ("Create my Free tour", page and script) and the fine print. Backup: site-backups/listing-video.php-2026-12-18-before-capfree.

### mlslisting.store (2026-12-18, in progress)
Joseph: "Let's put the every listing site on the domain we can add it to the end of the ad also mlslisting.store".
- Ad: new end card says **mlslisting.store** and "From $29 per listing" (was appplanetusa.com/listing-video and $39). Built from the
  same end-card design; frames up to 34.7 s are unchanged, and the card fades in from black. The copies on the tours page and the home page stay on the
  old card until the domain works.
- Domain: adding it as an addon domain in cPanel was refused ("Could not determine the nameserver IP addresses"). The domain
  must first be registered and point to Bluehost's nameservers (ns1.bluehost.com / ns2.bluehost.com). Plan once it does: addon domain
  with docroot public_html/mlslisting, a 301 redirect to https://appplanetusa.com/listing-video/ (keeps checkout, accounts and links
  on one address), then AutoSSL, then swap the ad on both pages.
- Update (same day): Joseph bought the domain at Bluehost. The second try worked: addon domain mlslisting.store (also www),
  docroot /home1/thrypjmy/public_html/mlslisting. That folder's .htaccess sends every address there to
  https://appplanetusa.com/listing-video/ with a 301 (query strings kept). AutoSSL check started. This session's network can't open the
  domain, so Joseph checks it on his phone. Once it opens, put the new ad (end card: "Order your tour at MLSlisting.store" in a
  gold-edged card, "From $29 per listing") on the tours page and the home page.
- Live (same day): Joseph confirmed mlslisting.store works. The new ad replaced listing-video/sample/darius-ad.mp4 (the one file both
  the tours page and the home page play). The live file matches the local master byte for byte. Both pages now link `?v=2` so phones fetch it fresh. Backups:
  site-backups/darius-ad.mp4-2026-12-18-before-mlslisting, listing-video.php-2026-12-18-before-mlsad,
  appplanetusa-index.html-2026-12-18-before-mlsad.

### Free-tour abuse warning (2026-12-18)
Joseph: "add a warning in red text that if you use more than one email and number you will be blocked … make it stronger wording",
then "Place it under the email box". On the order form, directly under "Email for delivery" (one-listing form only, while the
free offer is on), a red box says: "**Warning:** One free tour per agent. Using a different email address or phone number to get another
free tour is fraud. We check every order. Anyone caught doing this will have every order canceled and will be **permanently banned**
from all App Planet USA services." Class `.warn`. Backup: site-backups/listing-video.php-2026-12-18-before-warning.

### Ad posted (2026-12-18)
Joseph: "Post the new ad to all platforms". App Planet USA has no social accounts of its own, so the ad went on Darius's connected
accounts (Instagram + TikTok @dariuscole220): post ad802d6ac5, media 457aed24ef (portal-data/creators/457aed24ef.mp4), Fri Dec 18
11:00 ET, caption ends "Order your tour at MLSlisting.store". Backup: site-backups/creators-2026-12-18-before-mlslisting-ad.json.

### Free tours box in admin (2026-12-18)
Joseph: "Put a box to track the free tours that happen in my home tours card in admin". Admin → Home Tours now has a section
"Free first tours (N)" (id `free`, between Trial codes and Monthly plans). It lists every `promo: free-first` order except "never paid" ones:
date, agent, brokerage, email, phone, listing, city and status. It says whether the offer is on, and puts a red **Check** on any free tour
whose agent name or address matches another free tour (names and addresses are compared with spaces and punctuation stripped and case
ignored), to catch the same person using a new email or phone. Tested locally with three made-up orders. Backup:
site-backups/listing-video.php-2026-12-18-before-freebox.

### Second free tour is stopped (2026-12-18)
Joseph: "If the same email or phone number is entered stop the process there and display a note that you have a free listing and don't
allow them to go any further". Changes:
- `lv_had_free()` looks for any earlier free first tour (`promo` set) with the same email, or the same phone number (digits only, 7 or more).
- On the order form, typing the email or phone sends a quick check (`a=freecheck`, rate-limited, answers only used: true/false). If it
  matches, a solid red note appears under the email box ("You already have a free listing with this email address or phone number. Each
  agent gets one free tour, so we can't create another free tour.") and the button is locked. Choosing "3 or more" (paid) unlocks it.
- The server makes the same check before any photo is saved, and again inside the lock, so the order can't get through even without the
  page script. Before this change, a repeat was sent to paid checkout instead.
- Tested locally (email match, phone match in another format, a new email/phone, switching to a pack and back) with no script errors.
  Backup: site-backups/listing-video.php-2026-12-18-before-freestop.
- The Darius ad post was booked with Upload-Post for Dec 18 11:00 ET.

### Sales box in admin (2026-12-18)
Joseph: "I want to track sales on my home tour card also". Admin → Home Tours has a **Sales** section (id `sales`, after the approval
switch). Tiles: Today, Last 7 days, This month (Eastern time), All time, Tours sold, Plans per month (active plans not cancelled) and Free tours
given. Below them, the latest 15 sales: date, agent, what, amount. Sources: orders paid at checkout (`amount` > 0, `paid_at`: single tours,
packs and extra plan tours) plus monthly plan payments (`members[].payments`). Test orders and test members are left out. Tested locally
with made-up sales. Backup: site-backups/listing-video.php-2026-12-18-before-salesbox.

## Site tracker (2026-12-18)
Joseph: "Add site tracking to the home tour site same as dog store". Same cookie-free counter as the store tracker:
- The public page (not pack/trial/order pages) sends a beacon to `/listing-video/?a=track` (always 204): view, order button
  clicks, sample tour plays, Darius ad plays, contact form opened, order form sent, plan checkout started. Respects the
  stores' `tr-off` opt-out; bots are skipped (`tr_is_bot`).
- Visitors are counted once a day by a salted hash (`tr_salt`), with the source (`tr_source`): portal-data/tour-stats/<day>.json.
- Admin → Home Tours → "Site tracker" (after Sales): 7/30/90 days, visitors, each click, paid orders, free tours claimed,
  plans joined, orders per 100 visitors, visitors per day, where visitors came from.
- Backup: site-backups/listing-video.php-2026-12-18-before-tracker.

### Tracker colors and log archiving (2026-12-18)
- Site tracker, Sales and Free first tours boxes in Admin → Home Tours use green text (numbers and labels bold #15803d).
- Earlier tours-page traffic could not be recovered: AWStats files are empty and the raw access log only holds ~30 minutes.
- Turned on cPanel log archiving (LogManager archive_logs=1, prune_archive=0) so monthly raw logs are kept in ~/logs from now on.

### Unfinished orders (2026-12-18)
Joseph: "a notification if someone leaves mid ordering ... a follow question ... is there something that I can assist them with ... professional and legal".
- lv_nudge_tick (from lv_tick): a tour order or plan checkout still `pending` 1 hour after it started (only those started after LV_NUDGE_FROM, max 2 days old) → Joseph gets "Unfinished order: <address>" / "Unfinished plan sign-up: <agent>".
- If "Follow-up emails" is ON (Admin → Home Tours → Unfinished orders, default on) the agent gets ONE service email: no payment charged, "Is there something we can assist you with?", reply-to Joseph, a finish link `?pay=<order token>` (expires any open checkout for that order, then opens a fresh one; works for 4 days until the photos are wiped), privacy note, and an opt-out link `?nofollow=<hmac>` (button confirm, so mail scanners can't trigger it).
- Skipped: test orders, agents who finished with another order, agents who opted out. Each order is marked `nudged` once (never repeats).
- Site tracker: new anonymous event "Started the order form" (first typing in the form), so drop-offs before checkout show as Started vs Order form sent.
- Legal note: CAN-SPAM wants a physical mailing address in commercial email. These are one-time service messages about the customer's own order, but adding a business mailing address (PO Box is fine) to the footer is the safe choice. Not added yet: no address on the site.

### Always open at the top (2026-12-18)
Joseph: the Home Tours link landed visitors at the bottom of the page (iPhone). Cause: the shared link ended in #order. Now a fresh page load drops any #section (history.replaceState) and opens at the top; only a return from a cancelled checkout (?canceled=1#plans) keeps its section. In-page Order buttons still scroll to the form.

### Ad back on the App Planet address (2026-12-31)
mlslisting.store stopped working (Bluehost's nameservers answer with their holding address 204.11.56.246, "Page cannot be
displayed"; Joseph to check the domain in Bluehost). Joseph: "Yes switch the ad back for now". The end card box now says "Order your
tour at appplanetusa.com/listing-video", still "From $29 per listing" (the pre-mlslisting card said $39, so it was not restored).
Only the box text changed (patch overlaid with the same fade); a stray one-frame flash of the old $39 card at frame 1040 was blanked.
Both pages link `darius-ad.mp4?v=3`. Preview: appplanetusa.com/concepts/darius-ad-new-card/. Backups in site-backups:
darius-ad.mp4-2026-12-31-mlslisting-card, listing-video.php-2026-12-31-before-ad-swap, appplanetusa-index.html-2026-12-31-before-ad-swap.
The Darius post of 2026-12-18 (Instagram, TikTok) already went out with MLSlisting.store and can't be changed. When the domain works
again, the mlslisting version can go back (restore the backup and set ?v=4).
