---
name: seo
description: SEO check and fixes for one of our websites (appplanetusa.com, clipnow.vip, georgialea.com or any URL). Use when the owner types /seo <site>, or asks for an SEO audit, "why isn't my site on Google", sitemap, robots.txt, page titles, meta descriptions, share images or Google Images.
---

# /seo <site>

Check a site the way Google and social apps see it, report in plain words, then fix only after the owner says yes.

## 1. Audit (read-only, free)

Work in the scratchpad (`$S/seo`). Never change anything in this step.

1. **Redirects:** `curl -s -o /dev/null -w '%{http_code} %{redirect_url}'` for `http://`, `https://` and `www.`. All should 301 to one https address.
2. **robots.txt and sitemap.xml:** read both. Check that the sitemap lists every page that should be found
   (for App Planet: `/doglovers/`, `/catlovers/`, both `/store/` pages, `/affiliate/`, `/fundraiser/start/`),
   and that robots.txt doesn't block pages or the pictures those pages use.
3. **Each main page:** fetch it (App Planet needs `-b humans_21909=1`) and pull out, with Python:
   - title (aim for 50–60 characters)
   - meta description (aim for 120–158 characters, a real sentence, never cut mid-word)
   - canonical link
   - `og:image`, `lang` and `viewport`
   - JSON-LD `@type`s (Organization, Product, ItemList and so on)
   - the H1
   - images missing `alt`
4. **Crawler test:** request the page, its `og:image` and its product images with these user agents:
   - Googlebot: `Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)`
   - `facebookexternalhit/1.1`
   - plain curl, **without** the cookie
   Anything that isn't 200 is a finding. Say it's "untested from Google's own servers": we can only fake the user agent.
5. **Speed:** `%{time_total}` and `%{size_download}` for each page.

## 2. Report

List what's good, then the problems with the most important first, in plain words. End with the fixes you'd make,
noting that they're free, and one question asking to make them. Stop and wait.

## 3. Fix (only after "yes")

Follow CLAUDE.md's golden rules for live sites:
- download the live file and compare it with the repo first;
- back up to `/home1/thrypjmy/site-backups/<site>-<file>-YYYY-MM-DD-before-seo.txt` and check the backup with `cmp`;
- upload with `cp_save` from `tools/cpanel/cpanel.sh`, then re-download and `cmp`;
- run `php -l` on any PHP file before uploading it;
- re-run the audit on the live site afterwards.

For ClipNow, the source is `clipper/` in this repo: edit there, bump `VERSION` in `clipper/sw.js`, and deploy with
`scripts/deploy-clipnow.ts`, passing `CLIPNOW_DOCROOT` on the command line.

Never touch business cards (`/card/`), customer data or server data.

## Things we've already learned (appplanetusa.com)

- **Bot check:** the host answers **409** (a cookie-setting script) to any address ending in `.php` when the
  `humans_21909` cookie is missing. Pages served as folders (`/doglovers/store/`) and static files (`.jpg`, `.xml`) pass.
  So pictures must be served from `.jpg` addresses. Since 2026-12-09 the root `.htaccess` maps:
  - `/store-img/<item>.jpg` to `portal/store-img.php?i=<item>`
  - `/store-img/<item>-<n>.jpg` to the preview pages
  - `/store-img/l-<listing>.jpg` to listing pictures
  - `/creator-photo/<creator>.jpg` to `portal/creator-photo.php?c=<creator>`
- **Where things are made:** store page titles and descriptions come from `st_store_page()` → `st_head()` in
  `portal/creator-store.php`. Image addresses come from `st_img_url()` / `st_prev_urls()` in the same file. The link-in-bio
  pages come from `portal/creator-shop.php`.
- **Descriptions:** `cs_desc()` in `portal/creator-shop.php` (2026-12-13) trims a description to whole sentences
  (max 158) for the store, personalized, fundraiser, affiliate and link-in-bio pages, so Google never shows one cut mid-word.
  The personalized pages carry Product data; `/fundraiser/start/` has its own description and H1. Change log:
  `docs/creator-books/doglovers/portal-seo-2026-12-13.diff`.
- **Rules:** no prices in ads (store pages may show prices). Keep the "#ad" and AI labels wherever they are.

## Other sites (checked 2026-12-09)

- **clipnow.vip:** source in `clipper/`. Since 2026-12-09, `clipper/.htaccess` sends www to clipnow.vip.
- **doglovers.space / happycats.website:** 301 redirects to the stores, with `Cache-Control: max-age=86400` so a full
  site can replace them later. `/watch/` on doglovers.space is the private family page: never redirect or index it.
- **georgialea.com (GALEA):** a "Just a moment…" check in front of the site (Cloudflare or the host, not the site files)
  answers **403** to every automated visitor, including the Googlebot user agent and `sitemap.xml`. Only the owner can
  change it (Cloudflare → Security). Check its page tags from the server files (`public_html/*.html`) instead.
- **Business cards** (`*.pages.dev`, `/card/`) are never part of an SEO change.
