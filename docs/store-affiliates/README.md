# Store affiliates (Dog Lovers + Cat Lovers), live 2026-12-08

Joseph: "move the 30% banner down under the two buttons ... and add a banner under it for both dog and cat stores for an affiliate that
pays 50% on all sales that come from their code on a weekly payout on all items in the store", then "Show a separate store affiliates
earnings in the admin page".

App Planet USA is not in this repo. These files are copies of what is live on the server, for the record.

| Server file | Copy here |
|---|---|
| `public_html/appplanetusa/portal/affiliate-lib.php` (new) | `affiliate-lib.php` |
| `public_html/appplanetusa/portal/affiliate.php` (new, private page `?t=TOKEN`) | `portal-affiliate.php` |
| `public_html/appplanetusa/affiliate/index.php` (new, sign-up page `/affiliate/`) | `affiliate-index.php` |
| `portal/creator-store.php`, `creator-shop.php`, `fundraiser-lib.php`, `today.php`, `creators.php` | `portal-changes.diff` |

Backups: `/home1/thrypjmy/site-backups/apportal-<file>-2026-12-08-before-affiliates.php` (5 files, checked with cmp).

## How it works
- Banners: the 30% ticker now has its own full-width row under Home and Sign in. The green "Become an affiliate" banner is under it,
  linking to `/affiliate/`.
- Sign-up is free at `/affiliate/`. Joseph approves each sign-up in Admin → Creators → Store → **Store affiliate earnings** (`#aff`).
  Approving emails the affiliate their links.
- Links: `/doglovers/store/?a=CODE` and `/catlovers/store/?a=CODE`. The code is kept in cookie `apu_af` for 30 days.
- Checkout metadata gets `af` (`cs_fr_meta`). Each sale records `af` and `af_amt`, which is 50% of what the customer paid. This
  covers single items, carts (counted per item), personalized books and gifts.
- One code per sale: a fundraiser link and an affiliate link replace each other, so the last one clicked wins.
- No commission when the payer's email is the affiliate's own, or when the affiliate is pending or rejected.
- Weekly payout: sales from Monday to Sunday are paid by hand the following Friday.
  - "Owed now" means earnings from finished weeks minus payments already made.
  - Record each payment in the admin. The amount box is prefilled with what's owed.
- Admin earnings:
  - A separate section, not mixed with fundraisers, shows owed now, this week, all time, paid out, active affiliates and how many are waiting.
  - Each affiliate gets their own row.
  - Today → "Needs you" lists waiting sign-ups and the amount owed.
  - The Store subtab count includes waiting sign-ups.
- The private page shows the affiliate's links, sales (no buyer names or emails), this week's earnings, what's owed on Friday, and payments.

Tested locally with fake data: single sale, self-purchase (no commission), fundraiser plus affiliate (the fundraiser wins), a pending
affiliate (no commission), a 3-item cart (50% per item), the earnings math, approve, record payment, sign-up and the admin.
Not yet tested with a real Stripe purchase.

## Every sale shows in every affiliate dashboard (2026-12-08)
Joseph: "Make sure all affiliate sites across all sites that they can track all sales that use their code in their dashboard".

| Program | Dashboard | Was | Now |
|---|---|---|---|
| ClipNow affiliates (and App Planet partners' `pt…` codes) | clipnow.vip/affiliates | The code was only saved when the link pointed at the home page, so links to other pages (ai-clip-generator, opus-clip-alternative, whop-clipping-tool, clipper-u, terms…) lost the sale. Stripe was checked once a day. Max 200 referrals listed. | `a.js` (on every page) saves `?ref=` for 60 days and counts the visit. The server still counts one visit per code and visitor every 15 minutes. Stripe is checked every 10 minutes (`cn_aff_sync_if_stale`, from `views-cron.php`) and when the dashboard opens, with one run at a time (`aff-sync.lock`). Every referral is listed. |
| App Planet partners | portal/partner.php | ClipNow list showed the latest 15. Influencer monthly payments were missing from the partner's totals. | Every ClipNow sign-up is listed with its full commission. Totals include influencer monthly payments, matching the ClipNow dashboard. Partner orders, partner-website orders and ad credits were already all listed. |
| School fundraisers | portal/fundraiser.php | Latest 100 sales | Every sale ("Every sale from your link") |
| Store affiliates | portal/affiliate.php | Latest 200 sales | Every sale |

Server copies: `tracking-all-sales.diff` (portal lib.php, partner.php, fundraiser-lib.php) and `affiliate-lib.php`. ClipNow changes are in
`clipper/` (a.js, admin/lib.php, admin/views-cron.php, api/affiliate.php, sw.js v61). Backups: `site-backups/*-2026-12-08-before-aff-tracking.*`.

## "Have a code?" box at checkout (2026-12-08)
Joseph: "Yes add the code box at checkout". Stripe Checkout can't show our own fields on this account (Managed Payments refuses
custom fields), so the box comes up on the store right before Stripe.
- Every Buy, Gift and cart Checkout button on the Dog Lovers / Cat Lovers stores and link-in-bio pages opens a small "Have a code?" step.
  It is optional, prefilled with the code already remembered from a link, and has "Continue to checkout" and Cancel.
- The code is checked live (`creator-buy.php?check=CODE&c=store`, rate-limited). The step shows "Code X applied" for an affiliate, or
  "50% of your purchase supports ORG" for a fundraiser. An unknown or ended code shows an error; clearing the box continues without a code.
- The personalized book form has its own code field. The code is checked before any photos are saved.
- A typed code works exactly like arriving through that link (`af_apply_code` sets the same cookie). Customers who never clicked a link
  still credit the affiliate or fundraiser. One code per sale, the last one used wins. No commission on the affiliate's own purchases.
- `creator-buy.php` checks the code again on the server. A bad code that gets past the browser goes back to the store with a message
  and never reaches checkout.
Diff: `code-box.diff`. New functions in `affiliate-lib.php`: `af_code_lookup`, `af_apply_code`, `af_code_now`, `af_code_box`.
Backups: `site-backups/apportal-*-2026-12-08-before-code-box.php`. Tested locally (good, bad and empty code; fundraiser code replacing an
affiliate code; the code reaching checkout metadata) and on the live stores (the box opens, a bad code is refused, Cancel closes it).
No real purchase made yet.

## ClipNow: "Referred by someone?" code box (2026-12-08)
Joseph: "Add the code box to ClipNow checkout too".
- Every plan button on clipnow.vip, Corporate included, opens a short step before Stripe: "Referred by someone? Type their affiliate code (optional)".
- The code is prefilled from the affiliate link if there was one. Discount codes still go on Stripe's page.
- `api/affiliate.php?check=CODE` answers only whether the code is a working affiliate code (30 checks per visitor every 15 minutes).
- A working code is saved exactly like tapping that affiliate's link (`cn_ref`, 60 days), so the checkout carries `client_reference_id=aff_CODE`.
  The 10-minute sync then credits the affiliate as usual. One referral per customer and no self-referrals still apply.
- App Planet partners' `pt…` codes work too.
- Unknown or disabled codes are refused. An empty box goes to checkout with no code.
- Tested locally and on the live site. Zuri's code, typed in mixed case, reached the checkout link (stopped before Stripe).
  sw.js v62. Backups: `site-backups/clipnow-*-2026-12-08-before-code-box.*`.

## Admin "See sales" list (2026-12-08)
Joseph: "Yes add the see sales list in admin". Under each affiliate in Store affiliate earnings, a "See N sales" list
(`af_admin_sales`) shows every sale with date, store, item, buyer email, sale amount, the affiliate's 50% and a status.
Payments are matched to the oldest earnings first, so each sale is **Paid**, **Owed** (a finished week, pay Friday) or **This week**.
Also fixed "1 sales" → "1 sale". Backup: `site-backups/apportal-affiliate-lib-2026-12-08-before-see-sales.php`.

## Fundraisers: "See sales" list (2026-12-08)
Joseph: "Add the see sales list for fundraisers too". Under each fundraiser in Admin → Creators → Store → Fundraisers, a "See N sales"
list (`fr_admin_sales`) shows date, store, item, buyer email, sale amount, the group's 50% and a status. Payments are matched to the
oldest sales first, so each sale is **Paid**, **Owed** (the fundraiser ended or was stopped) or **Running** (paid after it ends).
Also "1 sales" → "1 sale". Diff: `fundraiser-see-sales.diff`. Backup: `site-backups/apportal-fundraiser-lib-2026-12-08-before-see-sales.php`.
- Same day (Joseph: "Yes hide the stop button and relabel it"): "Stop now" shows only while a fundraiser is still running. The amount still due reads
  "to pay after it ends: $X" while it runs and "owed $X" once it has ended or been stopped. `fundraiser-see-sales.diff` includes both changes.
  Backup: `site-backups/apportal-fundraiser-lib-2026-12-08-before-stop-label.php`.

## Payouts: Apple Pay or Zelle only (2026-12-08)
Joseph: "I only want to pay via Apple Pay and Zelle to be payout options across all affiliate and fundraising portals."
- Store affiliates (`AF_PAY`), fundraiser sign-up (method list + phone/email, saved as `Zelle: …`), partner payout requests
  (`PAYOUT_METHODS` in portal/partner.php) and the ClipNow affiliate dashboard all offer only Apple Pay and Zelle, and need a
  phone number or email. Diff of the portal files: `applepay-zelle-only.diff`. ClipNow terms updated to match.
- Older records keep what they had; ClipNow affiliates with an older method see a note asking them to choose, and the ClipNow
  admin marks them "Needs Apple Pay or Zelle". (On the day of the change no store affiliates or fundraisers existed, and no
  ClipNow affiliate had payout details saved.)
- Backups: site-backups/apportal-{affiliate-lib,fundraiser-lib,partner}-2026-12-08-before-applepay-zelle.php and
  clipnow-*-2026-12-08-before-applepay-zelle.

## Admin "Affiliates" tab (2026-12-08)
Joseph: "I don't see the affiliates link in appplanet dashboard to track affiliates for dog and cat stores."
- New top-level tab in the App Planet admin: **Affiliates** (`admin.php?tab=affiliates`), with a count of sign-ups waiting
  for approval (store affiliates + fundraisers). It shows Store affiliate earnings (`#aff`), then school fundraisers (`#fund`).
- Both sections moved there from Creators → Store, which now links to the new tab. Approve / stop / pay buttons return to
  the Affiliates tab. Today's "Needs you" links point to it. Diff: `affiliates-tab.diff`.
- Backups: site-backups/apportal-{admin,lib,creators,creator-store,today}-2026-12-08-before-affiliates-tab.php.

## One affiliate account on every site (2026-12-08)
Joseph: "when affiliate signup it enrolls them in all programs across all sites so they don't have to register for each
separately"; "show that message to them so they will know"; "If they try the system tells them that their already registered
and it's the same link across all sites."
- Store affiliates (Dog Lovers / Cat Lovers) and ClipNow affiliates share one account per email and ONE code (MAYA42 on the
  stores = maya42 on ClipNow). New codes are checked free on both sites.
- Store sign-up (appplanetusa.com/affiliate/) also creates the ClipNow account at once (`af_cn_join`, under ClipNow's lock).
  ClipNow join also creates the store account, waiting for approval (`cn_store_join` in clipper/admin/lib.php, using the
  store's own lock + temp file + rename). Existing ClipNow affiliates get an "Add the stores to my account" button.
- Signing up again anywhere says "You're already registered" (one account, same code and links on every site) and emails the
  page or sign-in link; the store form no longer opens a private page from a typed email.
- Both sign-up forms, both terms, the store private page and the ClipNow dashboard ("One account, every site") say so.
  Saving payout details on ClipNow updates the store account too.
- School fundraisers and Card Studio partners stay separate (groups / paid members).
- Diff: `one-account.diff`. Backups: site-backups/apportal-affiliate-lib-2026-12-08-before-one-account.php,
  clipnow-*-2026-12-08-before-one-account, data-clipnow-data-affiliates.json-2026-12-08-before-one-account.

## Amazon button hidden for affiliate and fundraiser shoppers (Joseph, 2026-12-09)
"disable the Amazon link if a customer comes to the store using an affiliates link ... if they purchase from Amazon we can't pay any
commissions out". `creator-store.php` `st_amazon_shown($cid)` = `af_code_now($cid) === ''`: the "Order the printed book on Amazon"
button shows only when the shopper has no live affiliate code and no fundraiser code (link or typed code, kept for the cookie's days).
Pending/unknown codes earn nothing, so those shoppers still see it. Diff: `amazon-hide.diff`. Tested locally (none: shown; live
affiliate: hidden; live fundraiser: hidden; pending/bogus code: shown). Backup: site-backups/apportal-creator-store-2026-12-09-before-amazon-hide-affiliates.php.
No store item has an Amazon link yet; the Magic Book gets one when KDP makes it live.
- Sign-up wording (Joseph, 2026-12-09: "add that to the affiliate signup that no commissions are paid off any Amazon sales only store
  purchases"): a "Store purchases only" note under the steps on /affiliate/, the same rule in the terms checkbox, and a sentence in the
  ClipNow terms "One account on every site" bullet (clipnow-v65). Backups: apportal-affiliate-lib-2026-12-09-before-store-only-note.php,
  clipnow-{terms.html,sw.js}-2026-12-09-before-store-only-note.
- Fundraiser sign-up (Joseph, 2026-12-09: "Add the same note to the fundraiser signup too"): the same "Store purchases only" note on
  /fundraiser/start/ and the rule in its terms checkbox. Diff: fundraiser-store-only.diff. Backup: apportal-fundraiser-lib-2026-12-09-before-store-only-note.php.

## "Have a code?" box removed (2026-12-18)
Joseph: "Remove the Have a code box before checkout". `af_code_box()` in portal/affiliate-lib.php now returns only the
"code not found" notice; the dialog that stopped every Buy button is gone, so Buy goes straight to Stripe. Affiliate and
fundraiser links still credit sales (af_current reads the code remembered from the link). Typed codes at checkout are no
longer offered. Backup: site-backups/affiliate-lib.php-2026-12-18-before-nocodebox. To bring it back, delete the `if (true) return` line.

## Code box on the Stripe payment page (2026-12-18)
Joseph: "Make them use the code at checkout I think they are being confused". portal/creator-shop.php:
- `cs_code_field($cid)` adds an optional Stripe Checkout custom field "Affiliate or school code (optional)" (key `code`, max 16)
  to single-item and cart checkouts on doglovers/catlovers. Pre-filled when the buyer came through an affiliate/fundraiser link.
  (custom_fields works with Managed Payments; custom_text does not.)
- `cs_code_apply($s, $cid)` runs at the top of cs_deliver: if the session has no fr/af from a link, the typed code is checked with
  af_code_lookup and stored as metadata fr (school fundraiser, 50%) or af (affiliate, 50%) before the sale is recorded. A link's code wins.
- Tested live: both checkouts show the field (test sessions expired), junk codes are ignored, link codes are kept. No live
  affiliate existed yet, so a real typed affiliate code has not been through a paid sale.
Backup: site-backups/creator-shop.php-2026-12-18-before-codefield.
