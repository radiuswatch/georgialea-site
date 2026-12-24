# Promo codes for every store (2026-12-24)

Joseph: "Can a promo code be used for anything we sell throughout the entire ecosystem ... every store" and
"make it good for one day then expire".

## How to make one
Admin portal (appplanetusa.com/portal/admin.php) → **Promo Codes** tab → **One-day code for every store**.
Pick the discount (10–50%), optionally type the word people enter (e.g. XMAS20; empty = DAY20-XXXX), and press
**Make One-Day Code**. The page shows the code and a message to copy. The code:
- works on anything we sell, any number of times, for 24 hours, then stops by itself (Stripe `expires_at`);
- takes the % off the first payment only (`duration: once`), so monthly plans renew at full price;
- can be turned off early or deleted from the same list (list shows Live / Ended and how many times it was used).

## Why one code works everywhere
Every store runs on the same Stripe account (checked 2026-12-24: the studio key reads portal checkouts).
The one-day coupon (`metadata.purpose = ap_day`) has no product limit. The older one-time AP25/AP50 codes stay
limited to App Planet card/website products.

## Where the "Add promotion code" box is on
- Spark Studios top-ups (`studio/api.php`) and Studio Pass (`studio/pass.php`)
- Home Tours single tours, packs and monthly plans (portal `listing-video.php`)
- Creator, Dog Lovers and Cat Lovers stores: single items, personalized books, carts (portal `creator-shop.php`)
- Creators Store listings (portal `creator-store.php`)
- Coloring Club, except while a first-month offer is shown (`coloring-club.php`)
- All 63 App Planet pay links (cards, websites, marketing, Partner plan), switched on 2026-12-24
- ClipNow plans (already on)
Not on: the 3+ item bundle checkout and the club's first-month offer (Stripe allows one discount or the box, not both).

## Delivery checks
Studio credits and the pass already check the price before discounts. The creator shop now checks
`amount_subtotal` (before discounts) instead of `amount_total`, so a promo order is still delivered.
Only our own coupons can make a discount, and the only other live code is the family code (one product).
Backups of the old live files: /home1/thrypjmy/backups/promo-20261224/.
