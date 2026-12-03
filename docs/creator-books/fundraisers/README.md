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
