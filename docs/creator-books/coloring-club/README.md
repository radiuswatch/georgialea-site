# Emma & Bailey Coloring Club

Joseph approved the plan on 2026-12-17 ("Write up the coloring club plan" → "Yes", with the recommended choices). The plan is the Claude Doc
"Emma & Bailey Coloring Club plan" (https://claude.ai/artifact/KKVYbPSqtwgV82uHmGRuXA).

- **Page:** https://appplanetusa.com/doglovers/club/ (works now, kept out of Google until launch).
- **Store banner:** shows on the Dog Lovers store from **2027-01-02** (`CLUB_OPENS`). Preview it now with `/doglovers/store/?club=1`.
- **Plans:** Monthly $4.99 (1 child), Family $7.99 (up to 3 children), Yearly $49 (1 child). First month $1 on Monthly and Family
  until 2027-02-01 (`CLUB_OFFER_UNTIL`), using Stripe coupons `CLUB1-MONTHLY` and `CLUB1-FAMILY` (made by the code on first use; made 2026-12-17).
- **Admin:** Admin → Creators → Dog Lovers card → "🖍️ Coloring Club" tile → `admin.php?tab=creators&v=club`.

## Live files (App Planet portal, not in this repo; copies here)

| File | What |
| --- | --- |
| `portal/coloring-club.php` | Everything: join, Stripe checkout, events, monthly sender, My Club page, name pages and certificates, admin tile and page. Copy: `coloring-club.php` |
| `doglovers/club/index.php` | The page (calls `club_page()`). Copy: `club-index.php` |
| `portal/stripe-events.php`, `creator-shop.php`, `creator-store.php`, `creators.php` | Small hooks: Stripe events `CLB-` / `kind=coloring_club`, `club_tick()` in `cs_sweep`, store banner, admin tile and route. Diff: `portal-changes.diff` |

Backups: `site-backups/<file>-2026-12-17-before-coloring-club.php`.

## Data (server only, never in this repo)

- `portal-data/coloring-club.json`: members (parent email, plan, children's first names, Stripe subscription, packs received, payments, log).
  Test records have `src: test` and are left out of the counts.
- `portal-data/club/`: `font.ttf` (DejaVu Sans Bold, sets the names), and for each month:
  - `YYYY-MM.pdf`: the pack (10 to 12 pages).
  - `YYYY-MM.json`: `{"title": "Snow Pups", "video": "https://…"}`. **The pack counts as ready only when both files are there.**
  - Optional art: `YYYY-MM-name.jpg` (name page) and `YYYY-MM-cert.jpg` (certificate), letter-size portrait; else `default-name.jpg` /
    `default-cert.jpg`; else a plain bordered page. Text placement can be set in the `.json`: `"name": {"text": "{name}'s Snow Day", "y": 0.10, "size": 0.065}`,
    `"cert": {"line1": "Junior Colorist", "y": 0.47, "y1": 0.30, "y2": 0.60, "y3": 0.88}` (y = fraction of the page height).

## How a month runs

1. By the 18th: make next month's pack (about 12 credits, needs Joseph's Go), name-page and certificate art.
2. By the 22nd: Joseph approves.
3. Upload `YYYY-MM.pdf` + art with `tools/cpanel/upload.mjs` (`UPDIR=/home1/thrypjmy/portal-data/club`), and the `.json` with `cp_save`
   **on or after the 1st** (the sender emails every member as soon as the current month's pack is complete; a `.json` uploaded early for
   next month does nothing until that month starts).
4. Color Along video: members get the link in the pack email (`video` in the `.json`); it goes public on YouTube on the 29th.

New members get the current month's pack at once (welcome email). Members keep every pack they received, even after they cancel.

## Tested 2026-12-17

Locally against a fake Stripe: join (all plans, name check, $1 coupon made on first use), payment return, welcome email, monthly sender,
My Club page, pack / name page / certificate downloads (letter-size PDFs), only received months downloadable, cancel, keep, renewal
recorded, subscription ended (email + "Join again"), duplicate Stripe events ignored, admin tile and page, store banner.
Live: all pages load with no errors, admin tile/page and sender run, font and name pages render, and Stripe accepted a checkout
for each plan (not paid).

## Still to do

- Joseph: one real $1 sign-up, then cancel it from the club page (refund it in Stripe if wanted).
- January pack "Snow Pups" (Dec 26 to 30, needs a Go), then the launch plan on Jan 2.
- Member discount (20% off store books) is in the plan but not built yet: it needs a change to the store checkout.
