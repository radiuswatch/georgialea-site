# Emma & Bailey's Bible Adventures (coloring book)

Joseph 2026-12-14: "Let's create a Christian coloring book that has Emma and Bailey as a part of all the major biblical stories" -> "Go 40".
- 30 pages (15 Old Testament, 15 New Testament), GPT Image 2.6 high, 3:4, refs: Emma & Bailey picture C
  (job a2b3646d-...), Jesus (job 7fd10255-...). God shown only as light. Crucifixion left out (Last Supper -> empty tomb).
- Each page: title, short KJV verse + reference, page number. Built in the Higgsfield sandbox (~/bible/build.py):
  art upscaled 3x, thresholded, laid out at 2550x3300 (letter, 300 dpi, 1-bit).
- Book PDF (32 pages: title page, "This book belongs to", 30 pages): Higgsfield media ebd60f12-5af2-4c8f-a116-0cb89be32c39.
- Credits 46.35 -> about 8.85 (30 x 1.25).
- Cover and store listing: done, see below.
- Cover (Joseph "Do the cover and place it in the store"): GPT Image 2.6 job c06e7a90-..., title added in the sandbox.
  Store PDF = color cover + 32 pages (33 pages), out/digital.pdf (gitignored; Higgsfield media cbe17119-...).
- In the Dog Lovers store since 2026-12-14: item bible1, $9.99, library #343 (media 64b5986963), released 2026-12-14
  (release.py upload; previews: cover, title page, manger page 17, Eden, Abraham). Credits 46.35 -> 7.60 (31 images).
- Still possible: KDP paperback (needs a wrap cover built from out/cover.png).

## KDP paperback (2026-12-14, Joseph: "Make the Bible book a KDP paperback")
- `pdfimages -png out/digital.pdf out/pg/p` and save `out/cover.png` as `out/cover.jpg` (quality 90, keeps cover.pdf about 3 MB), then `python3 kdp.py && node kdp-render.cjs` -> `out/kdp/interior.pdf`
  (66 pages, 8.5 x 11, no bleed: title, copyright, belongs-to, 30 stories with blank backs, "Great job!" page) and
  `out/kdp/cover.pdf` (wrap 17.3986 x 11.25 in, spine 0.1486 in, no spine text; back keeps the lower right clear for the barcode).
- Listing text: `kdp-listing.txt` (series Emma & Bailey book 2, $9.99). Files sent to Joseph to upload on KDP; no credits used.
- When it is live: add the Amazon link to store item bible1.

## Ad (2026-12-14, Joseph "Go 2")
- Emma's lines: seed_audio with her sample 59ad5db9 (job 12422109), 27.3 s. Bark: Epidemic Sound "Labradoodle, Bark Twice 02"
  (Higgsfield media 3e269b56). Music: the content-gap Shorts bed. Pages, color-in and end card built in `ad/` (frames.py, build.sh).
- 28.6 s ad + Amazon parent ad v6 = 53.7 s, -17.5 LUFS, #ad and AI-generated labels. Verse card: Matthew 19:14 (KJV, as in the book).
- Manger color-in: autocolor.py gave Emma a green face; recolored by hand (skin.py + fixes): Emma (186,132,96), Mary, Joseph,
  Baby Jesus skin tones, Bailey cream with a pink tongue. Joseph: "Emma face is green", then "a bit lighter".
- Scheduled 2026-12-14 (Joseph "Yes schedule it" / "Everywhere but TikTok"): portal media d3322ee600; posts 7315911321 (Facebook)
  and 87e464f0ca (Instagram) Mon Dec 14 9:00 PM ET, 39bc8ecfac (YouTube) Thu Dec 17 8:30 PM ET (YouTube already had 8 on Dec 14-16).
  Backup: site-backups/creators-2026-12-14-before-bible-ad.json. TikTok: Joseph posts it himself.
- KDP (2026-12-14): Joseph is filling in the listing; series "emma & bailey" book #2 (main content); free KDP ISBN 9798152503050, imprint Independently published.
- Joseph published the paperback on KDP 2026-12-14 (in review, up to 72 hours). When live: add the Amazon link to store item bible1 and the Author Central page.
- Amazon Author Page URL (Joseph 2026-12-15, Author Central): amazon.com/author/emmaandbailey (Amazon says it goes live shortly). Use it as the "All Emma & Bailey books on Amazon" link once it loads.
- Amazon (2026-12-15): paperback live at https://www.amazon.com/dp/B0HW4CCG2Q. Store item bible1 `amazon` set ("Order the printed book on Amazon" button live, checked on the phone view). Backup site-backups/creator-store-2026-12-15-before-bible-amazon.json.
