# Personalized coloring books: automatic maker

Joseph (2026-12-03): "What about the automatic feature for the personalized coloring book", "Can we safeguard that one buyer
isn't getting a lot of the same images", and earlier "as the orders come in I don't have to approve them ... automatically sends them".
Standing OK: **up to 60 studio credits per book** (Joseph, 2026-12-24: "Yes use 500 and 60"). Pages come from Spark Studios
(Joseph 2026-12-24: "I want everything we have to come from the studio") at 6 studio credits each (8 pages = 48, so one or two
redos fit). An order that would need more: stop on it and ask Joseph "Go N". Never more for one order; never for unpaid orders.

A scheduled task runs this every 2 hours. Be quiet when there is nothing to do.

## How it fits together
- Buyer fills the form (dog or cat store → /<store>/personalized/). Three required boxes: their photos / **permission to turn the
  photos into coloring pages with AI tools** / PDF only. The order saves `consent` (v1, time) in `portal-data/pers-orders.json`.
- Stripe payment marks the order `paid`. The 5-minute sweep (creator-shop.php `cs_sweep`) then writes private text copies of the
  photos (`portal-data/pers/<photo>.jpg.b64`), because our cPanel token can only read text. They are deleted once the book is sent.
- This runbook makes `<order>-book.pdf` and uploads it to `portal-data/pers/`. The sweep emails the buyer a one-time link within
  about 5 minutes and the order shows Ready in My orders. Nothing else needs pressing.

## Steps (helper: `docs/creator-books/personalized-auto/pers.py`)
1. `python3 docs/creator-books/personalized-auto/pers.py pending`. No lines: reply only "No personalized orders." and stop.
2. For each order (oldest first), work in `$SCRATCH/pers/<oid>/` (scratchpad, never the repo: photos are customer data):
   1. `pers.py fetch <oid> DIR` gets `order.json` and `photo-N.jpg`. Near-duplicate photos are renamed `.dup` and skipped.
      If it says the `.b64` copies are not there yet, try again next run.
   2. Look at every photo. If a photo is not family-friendly, stop on that order and tell Joseph (do not make anything).
   3. **Photo pages (Spark Studios `edit_photo`, model `gptedit`, 6 studio credits each, max_credits 12):** `bash tools/studio/share.sh up
      DIR/photo-*.jpg` gives a KEY and a short-lived link per photo; call `edit_photo` with `photo_url` = the link, `photo_permission`
      true (the buyer confirmed the rights when ordering) and this prompt:
      "Turn this photo into a children's coloring-book page: clean black-and-white line art, bold smooth outlines, no shading,
      no gray, pure white background, keep the people/pets recognizable and friendly, simple background shapes only."
      Budget: at most 7 photo pages (first child photos, then pet photos), plus **1 "together" page** when the order has both
      (put the first child photo and first pet photo side by side in one picture with ImageMagick `+append`, share it, and ask for
      "...the child and the pet together, hugging, ..."). Poll `check_creation`, download with `node tools/studio/dl.cjs URL FILE`, and run
      `share.sh rm KEY` as soon as every page has finished. Stay within the credits Joseph OKs for the order, redos included.
      Pages come back square (1024 x 1024); cover.py and the page builder fit them. Tested 2026-12-24: clean line art, face kept. Save results as `DIR/line-1.png`, `line-2.png`, ... (together page last).
      Look at each page: a page with gray shading, text, or a changed face gets one redo only if the budget allows.
   4. `pers.py pages <oid> DIR` writes `page-sources.txt` (`<book>:<n> <job id or url>`) for the book the buyer picked, minus
      every design this buyer already received (repeat buyers get other books' designs instead). Resolve job ids to URLs with
      `jobs_wait` (timeout 0, groups of 12; free), download each to `DIR/book/<book>_<n>.png`.
   5. Cover: `python3 docs/creator-books/doglovers/personalized/cover.py --book <1-5 dog / 1-3 cat> [--pet cat] --name "<name>"
      --banner "<banner or the occasion line>" --from "<from>" --photo DIR/photo-1.jpg --raw DIR/book
      --pagefiles <3 of DIR/book/*.png> --art <a 4th DIR/book png> --font docs/creator-books/doglovers/personalized/LilitaOne-Regular.ttf
      --out DIR/cover.html` (for books without a palette in cover.py, add `--palette` with 4 colors from the book), then
      `node docs/creator-books/doglovers/personalized/render-cover.cjs DIR/cover.html DIR/cover.jpg`. Look at it.
   6. `pers.py build DIR`: cover, photo pages (captioned "<name> & <pet name>"), the book's designs up to 40 pages, a
      "Made just for <name>" page. Lookalike pages are dropped, so no design appears twice. Check the page count line.
   7. `pers.py upload DIR`: uploads the PDF and records the designs this buyer got in `portal-data/pers-used.json`
      (keyed by a one-way code of the email, never the email itself).
3. Report to Joseph in one short line per order: first name, store, pages, credits used. Never email buyers yourself.

## Rules
- Customer photos and books never go in the repo, on Drive, or anywhere public. Delete `$SCRATCH/pers/<oid>/` after upload.
- Downloadable PDF only, nothing printed or shipped. Buyers are told "Your orders are always in My orders".
- If the Spark Studios balance (`get_balance`) is under 100, make nothing and tell Joseph (the order promise is 48 hours).
