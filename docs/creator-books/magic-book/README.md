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
