# Fundraisers, store contact form and the store video (2026-12-03)

## Fundraisers
Joseph: schools, teams and clubs raise money with the Dog Lovers and Cat Lovers stores. Organizations get 50% of each sale, sign-up is free and each group picks how long its fundraiser runs.

**Pages**
- `appplanetusa.com/fundraiser/` explains how fundraisers work.
- `/fundraiser/start/` is the free sign-up form. The group picks 1, 2, 3, 4 or 6 weeks, 2 or 3 months, or an exact end date. The limit is `FR_MAX_DAYS` (92 days).
- `/fundraiser/?f=CODE` is the fundraiser's public page: a progress bar and one button per store. This is the share link for parents.
- `/portal/fundraiser.php?t=TOKEN` is the group's private page. It shows sales and their 50%, with no buyer names or emails. It also has the share link, a message for parents, payments to the group, and a form to change the end date (up to 3 months from the start).

**Admin:** Admin → Creators → Store → Fundraisers (`#fund`) is where Joseph approves or rejects a sign-up, stops a fundraiser and records payments. Approving starts the fundraiser that day and emails the group its links.

**How a sale is counted**
1. `fr_track()` runs on the store, link and personalized pages. It turns `?f=CODE` into the `apu_fr` cookie, which lasts until the fundraiser ends.
2. `cs_fr_meta()` adds `fr` to the Stripe metadata at checkout, but only while the fundraiser is running.
3. `cs_deliver` saves `fr` and `fr_amt` (50%) on the sale in `creator-sales.json`.

**Data:** `portal-data/fundraisers.json` `{list:{CODE:{...}}}`.

**Store banners:** a visitor who came through a fundraiser link sees "50% of your purchase supports <group>". Everyone else sees a "Start a fundraiser, free" invitation.

## Contact form
"Questions? Ask us" sits at the bottom of the Dog Lovers and Cat Lovers stores. `portal/store-contact.php` emails PORTAL_NOTIFY with Reply-To set to the person asking.

## Store video
The wide 1920x1080 Bailey ad sits under the personalized banner on the Dog Lovers store (`ST_VIDEO`). The files are `ai-creators/doglovers/ad/bailey-ad-wide.mp4` and `.jpg`.

## Moving a scheduled post
`creator-poster.php`: set `move_to` = `YYYY-MM-DD HH:MM` (ET) on a scheduled post. The agent cancels the old booking at Upload-Post and then books the post again for the new time. If the cancel fails, the post keeps its old time.

## Backups
In `site-backups`: `creator-shop` and `creator-store` `-2026-12-03-before-fundraisers.php`, and `creator-poster-2026-12-03-before-move-to.php`.

## Sponsor sets the price (2026-12-28)

Joseph: "the sponsor sets the price of each coloring book everything over $3.69 is their profit to keep no more 50-50" and
"Each fundraiser only can have one price set for that fundraiser". It covers books and posters (his answer: "Books and posters").

- Sign-up form has **Book price for your fundraiser** ($4.69 to $25.00, default $8.00), saved as `price_c` (cents). The page
  shows "your group keeps $X a book" as they type. Admin and the approval email show the price and the profit per book.
- Visitors who came through the link pay that one price for every $3.69 item on Dog Lovers and Cat Lovers (coloring books, posters,
  picture books, the personalized book). Novels ($6.99) and Amazon links keep their own price and earn the group nothing.
- Store cards, the cart and the personalized page show the fundraiser price to those visitors. Fundraiser checkouts take no promo
  codes and no 30% bundle discount (so the group's profit is exact). Metadata `fr_c` holds the price.
- Each sale's `fr_amt` = price − $3.69 (`cs_fr_amt` in creator-shop.php). A code typed on the Stripe page for a priced fundraiser
  (the buyer paid $3.69) records $0. Fundraisers without `price_c` keep the old 50% (there were none when this went live).
- Wording: no more "50%" anywhere; banners say "$4.31 of every book supports …" / "You set the price, and your group keeps
  everything over $3.69".
- Files: `fundraiser-lib.php` here (now from the live copy, which also has the ?src= tracking), diffs
  `creator-shop-fundraiser-price.diff`, `creator-store-fundraiser-price.diff`. Backups on the server:
  `site-backups/*-2026-12-28-before-fundraiser-price`. Tested with a fake fundraiser in a private copy (no Stripe, no data).

Same day: the Personalized Coloring Book is $3.69 on Dog Lovers and Cat Lovers (was $9.99; Joseph: "All coloring books, all
posters, $3.69 on the dog and cat store"). Backup: `site-backups/creator-store.json.bak-2026-12-28-pers-369`. The movie site's
free-gift line still calls it a "$9.99 value" (doglovers-space/movie/lib.php), not changed.

2026-12-31: the Personalized Coloring Book is $6.99 on Dog Lovers and Cat Lovers (was $3.69; Joseph: "Update personalized coloring book
to $6.99"). Items dlcustom and clcustom in portal-data/creator-store.json, nothing else changed. Backup:
`site-backups/creator-store.json.bak-2026-12-31-pers-699`. Side effect: fundraiser prices only replace items priced at $3.69, so in a
fundraiser visit the personalized book now shows $6.99 and earns the group nothing. The movie gift line was changed to "$6.99 value" the same day (Joseph: "Yes").
