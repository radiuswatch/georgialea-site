# Emma & Bailey: The Magic Book (Coloring Book, Volume 1)

Companion coloring book for the Emma & Bailey series (Joseph, 2026-12-04, "Go 55"): kids color the same Magic Page
Emma colors in each episode. 12 Magic Pages (101-112, the path home) + 12 story scenes (201-212) + color cover (301).

- Images: Higgsfield (GPT Image pages, Nano Banana cover), job ids in `jobs.tsv`. `raw/` and `pages/` (1-bit, 2235x2994)
  are kept out of git (82 MB); regenerate pages from raw with the doglovers prep step if needed.
- `python3 build.py` -> `out/interior.html` (KDP, 56 pages, blank backs), `cover.html` (wrap, spine 0.1261 in),
  `digital.html` (store PDF, 27 pages), `front.html`, `listing.txt`; then `node render.cjs` -> PDFs + `front-hi.png`.
- Store: `store.json` + `../weekly/release.py prepare|upload` (previews were then remade from pages 1, 4, 3, 13, 24).
  Live 2026-12-04 as Dog Lovers store item `magicbook1`, $9.99, library media `1d241ee07e`.
- KDP: Joseph uploads `interior.pdf` + `cover.pdf` with `listing.txt`; then add the Amazon link to the store item.

## Print-shop copies (FedEx Office), until the Amazon book is live
`python3 print.py && node render-print.cjs` -> `out/print/`:
- `fedex-cover.pdf`: 2 pages, full color, 8.75 x 11.25 in (0.125 in bleed; trim to 8.5 x 11): front and back cover.
- `fedex-inside.pdf`: 29 pages, black and white, 8.5 x 11, print one side only (no bleed needed).
- `brochure.pdf`: 2 pages, full color, 11.25 x 8.75 in (0.125 in bleed; trim to 11 x 8.5), letter (C) tri-fold;
  page 1 = outside (flap | back | front), page 2 = inside. QR codes: Dog Lovers store and the YouTube channel (checked by scanning the print file).

## KDP (2026-12-08)
Joseph submitted the paperback on KDP on 2026-12-08 (56-page interior, 17.38 in wrap cover). KDP review takes up to 72 hours.
When it is live: add an "Order the printed book on Amazon" button to the Dog Lovers store item `magicbook1` with the Amazon link
Joseph sends. Episodes may go public only once the book is on Amazon (Emma & Bailey rule).

## Press kit (2026-12-10)
- Live but hidden from Google (noindex): https://doglovers.space/press/ (index.html, release.html, the release PDF rendered from release.html with Playwright, and img/ with the cover, high-res cover, 4 sample pages and the trailer poster). Sources in `press/`.
- doglovers.space `.htaccess` has a `press` exception next to `watch` (diff in `press/`; backup `site-backups/doglovers-space-htaccess-2026-12-10-before-press.txt`).
- Contact: press@doglovers.space, a pipe forwarder through mail-relay/relay.php to the owner inbox.
- The pitches and Atlanta media list are in Joseph's Drive doc "Magic Book – Atlanta Media Plan (private)", not in this repo.
- When the paperback is live: add the Amazon link to the release and page, regenerate the PDF, remove the noindex.

## Channel renamed "Emma and Bailey" (2026-12-10), store PDF waiting for the Amazon link
- Joseph renamed the YouTube channel to "Emma and Bailey" (handle still @Coloryourdog). `build.py` and `print.py` now say
  "Emma and Bailey"; `out/digital.html` and the three print files were updated and re-rendered.
- **The KDP interior (`out/interior.html`/`interior.pdf`) was left as it is ("We love Dogs")** so the Amazon review isn't restarted.
- `qr.py` remakes `out/qr-store.png` and `out/qr-youtube.png` (they had been lost); both scan correctly in the print files.
- **Not uploaded yet (Joseph: hold until the Amazon link is ready).** Saved on the server in `site-backups/magicbook-pending/`:
  `magicbook1-store-pdf-emma-and-bailey.pdf` (new store PDF), `fedex-cover.pdf`, `fedex-inside.pdf`, `brochure.pdf`, and a copy
  of the current live store PDF (`1d241ee07e-2026-12-10-before-channel-name.pdf`).
- When the Amazon link arrives: upload the new store PDF over `portal-data/creators/1d241ee07e.pdf` (same name), add the Amazon
  button to `magicbook1`, update the press kit and captions.

## KDP status (2026-12-11)
- Paperback "Emma & Bailey: The Magic Book: Coloring Book for Kids ..." by Dog Lovers, series "emma & bailey", $9.99,
  **ASIN B0HVMP346W**. Status went In review -> **Publishing** (not live yet). Link once live:
  https://www.amazon.com/dp/B0HVMP346W. Launch steps: see "When the Amazon link arrives" above + docs/emma-bailey/README.md.
- The cover says "Emma & Bailey": once it is on sale, the "EMMA & BAILEY" trademark can claim class 16 as in use (1(a)).
- Joseph 2026-12-11: "Keep February 5th at 7 PM": Episode 1 (HamaVLm6LVQ) premieres Fri 2027-02-05 7:00 PM ET, set in YouTube Studio after the book is live.

## Launch on Amazon (2026-12-11, KDP email "Your paperback book has been published!")
- Store: `magicbook1` has `amazon` = https://www.amazon.com/dp/B0HVMP346W ("Order the printed book on Amazon" button is
  live). Backup `site-backups/creator-store-2026-12-11-before-amazon.json`.
- Press kit: noindex removed, Amazon link on index.html + release.html, release PDF re-rendered (Playwright, base href to the
  live press/ for images). Backups `site-backups/press-index|press-release-2026-12-11-before-amazon.html`,
  `press-release-pdf-2026-12-11-before-amazon.pdf`. The .htaccess `press` exception stays (comment is just outdated).
- Server-side copy of big files: cPanel API 2 `Fileman::fileop op=copy` (sourcefiles/destfiles full paths) copies and
  overwrites on the server, no upload needed.
- New store PDF live 2026-12-11: `magicbook1-store-pdf-emma-and-bailey.pdf` copied over `portal-data/creators/1d241ee07e.pdf`
  (12,389,430 bytes; old copy in `magicbook-pending/1d241ee07e-2026-12-10-before-channel-name.pdf`). A leftover test file
  `magicbook-pending/copytest.pdf` (copy of fedex-inside.pdf) can be deleted.
- Waiting for Joseph's OK: the YouTube/Facebook caption edit of the "on YouTube" ad (TikTok and
  Instagram can't be edited after posting).
- Joseph 2026-12-11 "Make this yellow button a Amazon buy button": the countdown's yellow button (`creator-store.php`
  `st_countdown()` `$buy`) is now "📦 Buy the book on Amazon" -> https://www.amazon.com/dp/B0HVMP346W, on the Dog Lovers
  and Cat Lovers stores. Backup `site-backups/creator-store-2026-12-11-before-amazon-button.php`.

- Caption edit done (Joseph 2026-12-11 "Go captions"): YouTube NqxISLX7BEI description and Facebook 1797884824841663 message now say
  "The printed book is now on Amazon: amazon.com/dp/B0HVMP346W" (both 200, success). One-shot script removed itself. TikTok/Instagram can't be edited.
