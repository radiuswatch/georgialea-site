# Emma & Bailey's USA 2027 (4 coloring books)

Joseph, 2026-12-27: "add a series of the USA 2027 coloring books to add to the store" (Go 2,400 credits ($24.00)).
Spent about 900 credits ($9.00): 140 pages + 4 covers + 3 redos in Spark Studios (GPT Image 2, Emma and Bailey from the Brand Vault).

Books (content.py -> books/*.json): states (50 pages), holidays (30, real 2027 dates), parks (30), landmarks (30).

Build (work dir holds raw/<slug>/p<n>.jpg and raw/covers/<slug>.jpg):
- `MONTSERRAT=<Montserrat[wght].ttf> python3 build.py <slug> <work>`: color cover + pages + digital.pdf (cover art is cropped from the top so Emma and Bailey stay whole).
- `python3 kdp.py <slug> <work>` then `node kdp-render.cjs <work>/out/<slug>/kdp`: KDP interior (8.5x11, no bleed) + wrap cover + listing.txt. KDP price $8.99.
- Interiors are over the Drive connector's ~7 MB limit; they were saved with their page pictures stored as grayscale (states as 4-bit gray). That's lossless for the line art.

Checked by eye: every page. Redone: Kwanzaa (kinara had 9 candles, now 7), Chimney Rock and Fort McHenry (came out as sandcastles).

Store: Dog Lovers, $3.69 each, items usa2027states / usa2027holidays / usa2027parks / usa2027landmarks (library #649-652),
via `weekly/release.py upload usa-2027/store.json <out>` (store.json points at the scratch PDFs; not committed).
KDP files: Drive "KDP Ready Books" > "Emma & Bailey's USA 2027 (4 coloring books)" (1WU6mql0greQamRaHzoQjPr-Z3zFvaF-1). Emailed to Joseph 2026-12-27 with both novels' folders.
Novels (The Lighthouse Key, The Listing): store price $6.99 since 2026-12-27 (Joseph).
Amazon (2026-12-27): 50 States Road Trip is live, ASIN B0HXZH6354, ISBN 9798157561987 (store button added). Joseph also
sent ISBN 9798157573003: that is American Landmarks, live as ASIN B0HXZNYM5V (store button added 2026-12-28).
