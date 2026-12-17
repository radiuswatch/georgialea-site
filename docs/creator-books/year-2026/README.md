# Emma & Bailey's Amazing 2026: A Year Around the World (coloring book)

Joseph 2026-12-17: "Let's do a special edition 2027 new years coloring book highlighting the big events of 2026 around the world" -> "Go 40".
- 30 pages + color cover, GPT Image 2.6 high, 3:4 (880x1168), ref: Emma & Bailey picture (a2b3646d-...). Prompts: `req.json`, `cover.json`;
  titles and captions: `captions.json`. No text, logos, team names or real people in the art (fans wave plain flags).
- Facts checked before writing captions: Artemis II (April), Roman telescope (Aug 30), eclipse Aug 12 (Spain/Iceland),
  robot half marathon in Beijing (Apr 19, 50:26), BepiColombo at Mercury (Nov 21), Winter Games Milano-Cortina (Feb),
  48-team World Cup, Spain 1-0 Argentina a.e.t. (July 19, MetLife), Venezuela first WBC (Mar 17), Knicks title after 53 years,
  youngest F1 champion at 20, America 250 (July 4). Page 6 caption kept general (no "record" claim).
- Credits: 1745.95 -> 1707.20 (31 images x 1.25 = 38.75).
- Layout: `build.py` (Higgsfield sandbox ~/y2026): 2550x3300, 1-bit pages with title, balanced caption and page number;
  title page, "This book belongs to", "My best memory of 2026 / My wish for 2027" page; "HAPPY NEW YEAR 2027!" outline letters in page 30's banner (Joseph asked for "Happy New Year 2027"); cover footer "AMAZING 2026 COLORING BOOK" in gold (Joseph 2026-12-17).
  Store PDF `out/digital.pdf` (34 pages: color cover + 33; gitignored; Higgsfield file 3d3b4f41-...).
- KDP: `pdfimages -png out/digital.pdf out/pg/p`, cover.jpg from p-000, then `python3 kdp.py && node kdp-render.cjs`
  -> interior.pdf (68 pages, 8.5 x 11, no bleed) and cover.pdf (wrap 17.4031 x 11.25 in, spine 0.1531 in, no spine text).
  Listing: `kdp-listing.txt` (series Emma & Bailey book 3, $9.99 suggested). Uploaded to Drive "KDP Ready Books" / "Emma & Bailey's Amazing 2026".
- In the Dog Lovers store since 2026-12-17 (Joseph "$9.99"): item year2026, $9.99, library #349 (media 60d68d7c0c), via `weekly/release.py upload year-2026/store.json`; previews: cover, title page, Moon (p1), robot run (p7), eclipse (p5). Checked live on the phone view. When the paperback is live: add its Amazon link to item year2026.
