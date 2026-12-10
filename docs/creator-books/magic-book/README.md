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
