# Cat Lovers personalized coloring book (2026-12-03)

Joseph: "Add the banner on cat store for personalized books same as dog store" and "Design the wallpaper of the cats store with yarn and cat toys".

- Store item `clcustom` ($9.99, `pers: true`) in `portal-data/creator-store.json` (`store-item-clcustom.json`); cover `item-clcustom.jpg` and preview `prev-clcustom.jpg`.
- Order page `appplanetusa.com/catlovers/personalized/` (`page-catlovers-personalized-index.php`).
- CS_PAGES catlovers: `'wall' => 'yarn'` (new `cs_yarn_svg`: yarn balls, toy mice, feather wands, bells), `'pers' => 'clcustom'`, `'pet' => 'cat'`.
  The personalized page, checkout name and emails now say dog or cat from `cs_pet()`.
- Mock-cover pictures for the book picker: `public_html/appplanetusa/ai-creators/catlovers/personalized/art-<book>.jpg` (269x360) and `pg-<book>-1..3.jpg` (146x195).
  New cat books need these too (palette in the PAL map in `st_pers_page`).
- `cs_sweep` (5-minute cron via creator-poster.php) now sends a paid personalized order automatically when `portal-data/pers/<order>-book.pdf`
  is complete (ends with %%EOF and untouched for 2 minutes).
- Sample cover: `../../doglovers/personalized/cover.py --pet cat --book 1 --art 601.png --pagefiles a.png,b.png,c.png ...`
- Backups: site-backups/creator-shop-2026-12-03-before-cat-personalized.php, creator-store-…, creator-store-2026-12-03-before-clcustom.json.
