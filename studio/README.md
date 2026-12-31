# Spark Studio (working studio)

Live test home: https://appplanetusa.com/studio/ (noindex). Admin: https://appplanetusa.com/studio/admin/
Server folder: `public_html/appplanetusa/studio/`. Private data: `/home1/thrypjmy/studio-data/` (never in this repo).

- `index.html` + `app.js`: the page (built from `docs/spark-studio/mockup/`, now edited here directly).
- `api.php`: sign-in by emailed code, balance, Stripe Checkout top-ups, creations, the one free try.
- `lib.php`: storage, credits ledger (each change applied once by reference), Stripe, fal.ai queue, Turnstile.
- `models.php`: price list, top-ups (same Stripe prices as `docs/spark-studio/README.md`) and fal.ai models.
- `paid.php`: Stripe return page, adds the credits once. `media.php`: serves finished results.
- `admin/index.php`: owner sign-in by code, keys (Stripe, fal.ai, Turnstile), limits, accounts, creations, credit history.

Keys are pasted by the owner on the admin Settings page and saved to the private config only.
No fal.ai key = demo mode (sample pictures). Stripe `sk_test_` key = test mode (inline prices, fake cards);
`sk_live_`/`rk_live_` = the live price IDs. Credits come off when a creation starts and are refunded if it fails.
Safety: 1 free picture per device and network address, site-wide daily free cap, daily AI spend limit, rate limits.

Local test: `STUDIO_HOME=<dir> STUDIO_MAIL_FILE=<file> STUDIO_STRIPE_BASE=<fake stripe> STUDIO_SITE=http://127.0.0.1:8098/studio php -S 127.0.0.1:8098`
from a folder that has `studio/` in it.

Not built yet: talking avatars, voice, upscale, background removal, Book author, templates (shown as "soon").

## Business suite (`kit.php`, 2026-12-22)
"Start my business look" (Start here goal + Business suite tab): one brand sheet (business, name, title, phone, email,
website, address, slogan, two colors, logo, headshot) for a fixed 10,000 credits ($100, Joseph's price).
- Made at once: letterhead (print PDF + Word .docx to type letters in) and a #10 envelope (print PDF), same colors and logo,
  plus a preview picture for Your creations. Files in `studio/m/` (long random names).
- The digital card: a paid `card` design job in the App Planet portal (`portal/design-jobs.php`, ref `SPK-<job id>`), so the
  Card Designer agent makes it and Joseph approves it in Admin → Designs like every card. The customer also gets an App Planet
  portal account (their verified sign-in email) where the card order shows. Cards stay up for good (never disable a card).
- 2 free change rounds (`kit_change`): new details rebuild the letterhead and envelope; the note goes to the card job
  (a card waiting for review is sent back to the agent).
- Your creations shows where the card is (designing / being checked / approved).
- After ordering: a pop-up says the files were emailed and the completed card will be emailed when it's finished, with
  "Open my account" (their App Planet USA portal, made with the order, where they order team cards at TEAM_PRICE each).
  The email lists the file links, the portal and their own team-card link. Change rounds email the updated files.
- `STUDIO_PORTAL` points at a portal copy for local tests; `STUDIO_FPDF` at FPDF.
- Team cards ordered from the App Planet portal (`portal/team.php` + `portal/team-jobs.php`, server only, 2026-12-22) go
  straight to the Card Designer, not through the studio: one card job per person, ref `TEAM-…`, waiting for payment until
  Stripe confirms it (`dj_paid`), with the client's original card (link + approved pictures) attached to match. Each one
  waits for Joseph's Approve in Admin → Designs. Backup: `site-backups/portal-team.php-2026-12-22-before-designer`.
  The 10 Stripe team links (1–10 cards) have the quantity LOCKED at checkout (2026-12-22), so the paid count always
  matches the named people. Price $49 each from 2026-12-22 (Joseph): new price price_1UpRxzDdMQizXorWTzvPpCHi is also the
  product's default (the "Add" option on the $250 card checkout, which had been $100); old $50 links turned off; partner
  commission per team card $24.50; past team orders keep the price they were sold at. Backups: `site-backups/*before-49`.

## Ask Sparky helper chat (2026-12-24)
- Round "Ask Sparky" button (renamed from Spark, Joseph 2026-12-24) at the bottom right of the studio and the Help Center (`assist.js`). Answers how-to and price
  questions; never makes anything or spends credits; account, payment and refund problems go to the Contact us form.
- What it knows (`assist.php`): help.html (every guide), index.html, the live price list from models.php, top-up packs,
  the sign-up gift and the fixed facts at the top of assist.php. It rebuilds itself when those files change, so to
  "teach" it something new: add it to a Help Center guide (best) or to ST_ASSIST_FACTS. Cache: studio-data/assist-kb.json.
- API: `api.php?a=ask` {q, history}. Limits: 25 questions per visitor per 15 min, 150 a day, 3,000 a day site-wide.
  Cost is a fraction of a cent per answer (text model through the existing AI key). Never names suppliers.
- Help Center tab: last tab under More tools, after Available MCPs, styled exactly like the other tool tabs (Joseph, 2026-12-24).
- Available MCPs: only in the side tabs (top-of-page button removed, Joseph 2026-12-24); the tab shows how many apps are connected.
- Top up button: centered on the second header row on iPad and computer (Joseph, 2026-12-24); on phones it stays beside the page title.
- Ad Pack: "✨ Let AI help me write it" beside "One line about it" (api.php?a=write_about, signed-in, free, 20 per 15 min). Writes from the product name and the notes typed; never invents prices, ratings, claims or numbers.
- Top up button: a white light sweeps across it once every 5 seconds (Joseph, 2026-12-24, replaced the green flash); off for people whose device asks for less motion.
- "✨ Let AI help me write it" on every writing box (2026-12-24): the create form (picture, video, photo edit, talking avatar words, voice, music, sound), Book author (what it is about, back cover words), Business suite slogan and Ad Pack. All use api.php?a=write {kind, text, name, extra}: free, signed-in, 30 per 15 min per account, 3000 a day site-wide; never invents prices, ratings, claims or contact details. Signed-out visitors get the old quick add-on for pictures and videos, or the sign-in box. All share one lavender style (.chip.aiw).
- Ad Pack: the saved-product dropdown only shows when the Brand Vault has products ("Use a saved product, or add a new one"); new customers go straight to Product photo (Joseph, 2026-12-24).
- Kimi feedback round (2026-12-24): new search page `ai-book-author.html` (Amazon KDP keywords, built by docs/spark-studio/pages/make_usecases.py, in the sitemap); email box after the free try ("Love it? Keep going for free", opens sign-in with the email filled in); Refunds link (terms.html#refunds) in every footer. Testimonials and counts wait for real customer quotes (3 accounts so far): never invent them.
- Kimi round 2 (2026-12-24): landing pages ai-ad-maker, brand-vault, ai-book-cover-maker, picture-book-maker, ai-novel-writer (make_usecases.py; book pages link with &bk=cover|picture|novel, which app.js uses to pick the book kind); home page "For your business" section (Ad Pack, Brand Vault, Business suite, Book author); Terms section 6 and Privacy say we never use uploads, prompts or creations to train AI models and never sell them.
- "How did we do?" email (studio/followup.php, now in the repo): once, about a day after an account's first finished creation (within 30 days), asks for a sentence and permission to share it with a first name. Not sent to admin, review or @sparkstudiosai.com accounts. Replies come to the studio@ inbox; only quotes with a clear yes go on the site.
- Social proof: no counts or quotes yet (too few real customers). Add real ones only.
- Studio Pass + Share & earn (2026-12-24, pass.php): monthly Starter $1.99/220, Creator $2.99/350, Business $3.99/480 credits (lowered 2026-12-31; was $9.99/$24.99/$49.99) (+10% off the Business suite). Stripe subscription; first month credited on return (st_settle_checkout), renewals and pass state by the hourly watch.php; cancel through Stripe's customer page (portal config id and live price ids in studio-data/pass-stripe.json, made by a one-off). Referrals: ?r=CODE, friend +100 at sign-up (not same network / no gift), sharer +500 on the friend's first paid $10+ (not same card, max 20 a month), reversed on refund or dispute. Terms section 2 has the auto-renew and referral rules. Local tests: scratchpad passtest (fake Stripe).

## Family auto-refill (owner rule, 2026-12-24)
- Owner's account (`auto_refill: true`): whenever a spend leaves it below **2,000** credits, it goes back up to **10,000**.
- Owner's wife's account (`auto_refill: {"at":250,"to":1000}`, set on her server user file): below **250** goes back up to **1,000**.
- No card is charged (these at-cost accounts' real cost is paid from the AI service balance); each refill is a ledger line
  "family auto-refill to N (no charge)". Code: `st_refill_rule()` and `st_credit()` in `lib.php`. Customers never auto-refill.
