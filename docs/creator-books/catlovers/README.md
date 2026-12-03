# Cat Lovers coloring books + posters (2026-12-03)

Creator **Cat Lovers**, the 6th App Planet USA creator and a brand like Dog Lovers.
- Link page: https://appplanetusa.com/catlovers/
- Store: https://appplanetusa.com/catlovers/store/
- No social accounts yet (`ig`/`tt` are empty). Add them in Admin → Creators once Joseph makes them.

| Item | What | Price |
|------|------|-------|
| `catlovers1` Kitten Playtime | big & simple kittens, kids 4-8, 40 pages | $9.99 |
| `catlovers2` Cat Breed Mandalas | 40 breeds in mandala patterns, adults | $9.99 |
| `clposter1` Poster: Yarn Chase | two kittens and a ball of yarn, 4096² | $3.69 |
| `clposter2` Poster: Garden Frolic | three kittens in the flowers, 4096² | $3.69 |

Credits: 80 pages at 1.75, plus 2 covers at 2, plus 2 posters at 2, plus 2 upscales at 2 (about 152 in all; Joseph approved "Go 144" and "Go 8").
No pages had to be redone.

## Rebuild (same pipeline as ../doglovers)
Work in a scratch folder containing these scripts and `raw/<index>.png`.
- Art indexes: 101-140 kids pages, 201-240 mandala pages, 601/602 covers, 701/702 posters, 801/802 the 4k poster upscales.
- Job IDs are in `ids.tsv`. `urls.txt` (index, time, job) plus `fetch.sh` downloads them to `raw/`.
- Prompts: `prompts.py`.

1. `for i in $(seq 101 140) $(seq 201 240); do python3 prep.py $i; done`: writes `pages/` (2235x2994, 1-bit).
2. `python3 build.py && node render.cjs`: writes `out/<n>-<slug>/` with interior.pdf (KDP, 86 pages), cover.pdf (full wrap 17.4437x11.25 in, spine 0.1937 in), digital.pdf (store, 42 pages) and front-hi.png.
3. `python3 store.py`: store cover plus 5 PREVIEW pictures. `python3 posters.py`: poster PDFs (page 1 is the 4096² poster, page 2 a letter page) plus a cover and 2 previews.
4. Server:
   - Copy files into `up/media/<id>.<ext>` and `up/store/`, with IDs from `media-ids.json`.
   - Upload with `tools/cpanel/upload.mjs` to `portal-data/creators` and `portal-data/store`.
   - Run `python3 merge.py creators.json creator-store.json` on fresh server copies, then save the `.new` files back. It refuses to run twice.

KDP: Joseph uploads by hand using `listings/*.txt` and the interior/cover PDFs.

## Portal change
Diff: `portal-catlovers-paws.diff`.
- `creator-shop.php` gets a `catlovers` CS_PAGES entry: brand, pink accent `#ff7eb6`, background `#1c1030`, tabs coloring + posters.
- A paw-print wallpaper: `cs_paws_svg()`, with `cs_wall()` now taking `'wall' => 'paws'` as well as `'bones'`.
- Public pages: `pages/` → `public_html/appplanetusa/catlovers/index.php` and `catlovers/store/index.php`.
- Backups are in site-backups, named `*-2026-12-03-before-catlovers` (creator-shop.php, creators.json, creator-store.json).

## Still to do (Joseph)
- **Email:** the pages and receipts use `catlovers@appplanetusa.com`. Add it in cPanel → Forwarders, going to the same inbox as doglovers@. The automatic attempt was blocked by a permission check.
- Make Instagram/TikTok accounts, if wanted.
- Publish the 2 books on KDP.

## Domain (2026-12-03)
- Joseph bought `happycats.website` for the cat store.
- Docroot `public_html/happycats-website` holds a `.htaccess` (copy in `domain/htaccess.txt`). It sends visitors to https://appplanetusa.com/catlovers/store/ with a 302 redirect, and leaves `/.well-known/` reachable so AutoSSL can issue the certificate.
- The cPanel add-on domain (AddonDomain::addaddondomain, subdomain `happycats`) waits for the new domain's nameservers to show up publicly. Retried automatically.
