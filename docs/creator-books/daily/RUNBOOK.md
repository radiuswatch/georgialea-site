# Daily dog + cat books and a poster: 30 days, Dec 3, 2026 to Jan 1, 2027

Joseph (2026-12-03): "create 2 books and poster every day for the next 30 days dogs and cats making them all very different".
Approved: **"Go 3390"** for 30-page books. Do not spend beyond it.

**Cut to 1 week (Joseph, 2026-12-03: "Cut the books to 1 week to save credits for now"): only days 1-7 (Dec 3-9) are made.
Budget for the week: 791 credits (7 x 113). After day 7, tell Joseph the week is finished and delete the daily scheduled task.
Days 8-30 stay in plan.py in case Joseph restarts the run.**

Each day **N** (day 1 = Dec 3, day 30 = Jan 1) makes:
- one Dog Lovers book `doglovers{5+N}`;
- one Cat Lovers book `catlovers{2+N}`;
- one poster: a dog poster on odd days (`dlposter…`), a cat poster on even days (`clposter…`).

Titles, styles, themes and poster subjects are fixed in `plan.py`. The ledger is `days/` plus `ledger.json`.

**Credits per day: about 113.**
- 60 pages at 1.75 each.
- 2 covers at 2 each.
- The poster art (high quality, 2k) at 2.
- The 4k upscale at 2.

Redos come out of the same 3390. Allow at most 4 page redos a day. If a day would push the total in `ledger.json` over 3390, stop and tell Joseph.

## Steps for day N
1. **Check the ledger.**
   - Read `ledger.json`. If day N is already done, stop.
   - If day 7 is done (or N > 7), tell Joseph the week is finished and delete the daily scheduled task.
   - Check the Higgsfield balance: you need at least 120 credits.
2. **Write the page subjects.**
   - `python3 make.py N info` shows the two books.
   - Write `days/dNN.json` as `{"dog": [30 subjects], "cat": [30 subjects]}`.
   - Each subject is one short scene that fits the book's theme and audience. All 30 are different, and none copies a subject from an earlier day (grep `days/`).
   - Kids books: simple scenes. Adult books: richer scenes.
3. **Make the art.**
   - `python3 make.py N requests` gives the 63 requests. Send them with Higgsfield `generate_image_batch`, at most 12 per call.
   - Wait with `jobs_wait`, then download each result into `W/raw/<index>.png`, with `W = <scratchpad>/daily/dNN`.
   - Upscale the poster (index 701) to 4096 x 4096 with `upscale_image` and save it as `raw/801.png`.
   - Record every job ID in `days/dNN-jobs.tsv`.
4. **Check the art.**
   - Look at contact sheets of all 60 pages. Each page must be clean black line art, have no text or letters, show a correct animal (right number of legs, eyes and tails), and fit its book.
   - Redo the bad ones, up to 4 a day.
   - Check that both covers and the poster have no text.
5. **Build.** Run `python3 make.py N build W`. It writes, in the book folders under `W/out/`:
   - the KDP `interior.pdf`;
   - the KDP full-wrap `cover.pdf`;
   - `listing.txt`;
   - the store PDF.

   In `W/up/` it writes the media, store pictures and `ids.json`. Look at both `front-hi.png` covers.
6. **Server.** Follow the golden rules in CLAUDE.md and the cPanel helpers in `tools/cpanel`.
   - Back up `portal-data/creators.json` and `creator-store.json` to `site-backups/<name>-<date>-before-daily-dayNN`, then verify with cmp.
   - Upload `W/up/media/*` to `portal-data/creators` and `W/up/store/*` to `portal-data/store` with `upload.mjs`.
   - Get fresh copies of both JSON files with `cp_get` and run `python3 make.py N merge W creators.json creator-store.json`.
   - Re-check that the server copies are unchanged, then save the `.new` files back with `cp_save` under their real names
     (`cp_save $PD creators.json creators.json.new`). `creators.json` is over 1 MB since 2026-12-06: `cp_get`/`cp_save` handle
     that by themselves (see `tools/cpanel/README.md`); make sure each save prints `saved`.
   - Check that both stores load (`/doglovers/store/`, `/catlovers/store/`) and show the new items.
7. **Record.**
   - Add the day to `ledger.json` (`{"day": N, "date", "books", "poster", "credits"}`).
   - Commit `days/`, the ledger and the listings: copy `W/out/*/listing.txt` to `listings/dNN-<slug>.txt`.
   - Push and fast-forward main.
8. **Report** to Joseph in 3-4 lines:
   - the 2 book titles and the poster;
   - the store links;
   - the credits used today and in total.

   Send him the two front covers and the poster picture.
9. **KDP package, same day** (Joseph, 2026-12-15: "When a new book is created go ahead then and build the files for kdp so it will
   be done ahead of time"). Step 5 already built them; they only live in the scratch folder, so deliver them before the session ends:
   - For each book, check `interior.pdf` (66 pages, 8.5x11) and `cover.pdf` (full wrap, spine = pages x 0.002252 in) with `pdfinfo`,
     and look at a page and the cover.
   - Upload them to Joseph's Google Drive folder **KDP Ready Books** (folder id `1Bg-kuEzB7GkN4JY8sFHMLvjyr6XIyEv9`,
     made 2026-12-15): one subfolder per book named after the title, holding `interior.pdf`, `cover.pdf` and `listing.txt`.
     The Drive connector takes at most about 7.5 MB per file; if a file is bigger, say so and ask Joseph before shrinking it.
     The folder is shared (reader) with the Gmail address Joseph uses for KDP, so new files show up there by themselves.
   - Say in the report that the KDP files are in the KDP Ready Books folder.

The rules still apply: AI-generated art is labeled in the books, PDFs are download only, there are no income or health claims, and there are no prices inside the art.
