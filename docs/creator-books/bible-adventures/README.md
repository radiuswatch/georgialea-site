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
