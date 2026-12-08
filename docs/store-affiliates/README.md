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
