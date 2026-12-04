# Home buttons on every page (2026-12-04)

Joseph: "check all my websites pages and the pages that open a new page make sure they have a back to home button on all forms and in the stores also".

## Check
- `python3 crawl.py https://appplanetusa.com/ https://clipnow.vip/` crawls each site (same host, up to 400 pages) and lists pages with no link home.
- `node vis.cjs URL...` (phone size, 390 wide) lists the *visible* home/back links on each page. Run it from the repo root so Playwright resolves.
- georgialea.com sits behind a Cloudflare challenge, so its files were checked on the server instead.

## Findings and fixes
- **ClipNow:** every page has Home in the bottom tab bar (or the header). Nothing to change.
- **App Planet USA main forms:** `intake.html`, `book.html`, `card-order.html`, `request.html`, `advertise.html` and
  `partner-program.html` only had the logo (intake's "Back" button shows after sending). Each now has a green
  `🏠 Home` pill in the top bar (`.lux-home`, styled in `lux-forms.css`).
- **Client / admin / partner login (portal `page_top()` in lib.php):** `🏠 Home` in the bar. App Planet pages link to
  appplanetusa.com, and white-label partner pages link to the partner's own site (no App Planet branding).
- **Stores (portal `creator-store.php` `st_head()` → `st_home_btn()`):** a white `🏠 Home` button at the top left,
  opposite "Sign in · My orders":
  - store front, personalized form and My orders → the store (a creator's home is their store; doglovers.space opens it);
  - creator link pages (`/doglovers/`, `/catlovers/`, `/zuri/` …, creator-shop.php `cs_page()`) → their store;
  - Sell here, fundraiser start, fundraiser group page and listing pages → appplanetusa.com.
  - A group's fundraiser shop (`/fundraiser/?f=CODE`) is the parents' home page, so it has no button.
- **GALEA:** every page had Home except `frontdesk.html` (the chat page), which now has "← Back to home".
- **Not changed:** `portal/thanks.php` (the neutral white-label thank-you page shows no branding on purpose),
  digital business cards (customer property), and the client / demo sites in other public_html folders.

Backups: `site-backups/*-2026-12-04-before-home-button.*` and `site-backups/galea-frontdesk-2026-12-04-before-home-button.html`.

Note: `my-orders.php?c=doglovers` returning 409 to curl is Bluehost's `humans_21909` bot check, not an error; browsers pass it.

## One button per page (Joseph, 2026-12-04: "We only need it at the top of the page just one place each page", "It need to be on dog pages also")
Removed the second back links so each page has exactly one Home button, at the top:
- intake "Back to App Planet USA" (shown after sending), book.html bottom back link, card-order top back link,
  partner-program "← App Planet USA", the privacy/terms footer "Home";
- store "← All my links", personalized "← Back to the store", My orders "← <Creator> Store";
- the download page's bottom "Back to the store" links (it now has a fixed 🏠 Home at the top left).
Pages whose single top link already existed (ai-spokesperson, church-websites, marketing, webdesign, privacy, terms: "← App Planet USA") keep it.
Backups: `site-backups/*-2026-12-04-before-one-home-button.*`, `creator-store-2026-12-04-before-store-home.php`.
