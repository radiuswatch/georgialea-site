# AI books: reading files build

Builds the customer and KDP files for the three Spark Studios AI books from the Markdown in
`../simply`, `../beginners` and `../pros` and the covers in `../covers`. The book text is never edited:
the build only adds typography (curly quotes, invisible soft hyphens in the print files).

## Rebuild

```
pip install markdown pyphen pikepdf pillow epubcheck   # epubcheck (needs Java) is only for checking
python3 build.py --out /path/to/out                     # all three books
python3 build.py pros --out /path/to/out                # one book
epubcheck /path/to/out/pros/book.epub                   # validate an EPUB
```

Needs Node with `playwright` (Chromium prints the PDFs) and `pdftotext` (poppler) for the layout check.
Without `--out` the files go to `build/out/` (ignored by git). Never commit the output here: this repo is public.

## What it writes (per book, `<out>/<slug>/`)

- `digital.pdf`: download edition. Cover, title page, copyright, linked contents, chapters, back matter;
  bookmarks and page labels match the printed folios.
- `book.epub`: EPUB 3 with cover image, nav and NCX contents; passes epubcheck.
- `kdp/interior.pdf`: KDP paperback interior, 6 x 9 in, no bleed, mirror margins (gutter sized by page count),
  chapters on right-hand pages (blank pages inserted), the two-page checklists laid out as a facing spread.
- `kdp/cover.pdf`: full wrap (back + spine + front), width = 0.25 + 12 + pages x 0.002252 in, height 9.25 in,
  back text from `blurb.md`, lower-right 2 x 1.2 in left clear for the barcode, spine title when 100+ pages.
- `kdp/listing.txt`: title, subtitle, author, description, 7 keywords, 2 BISAC categories.
- `report.json` (in `<out>`): page counts, sizes, sha256, contents page numbers.

## How it works

`build.py` turns each book into one HTML file (`style.css`, fonts in `fonts/`) and prints it with
`render.cjs`. Every section starts on a new page; Chromium's PDF outline gives the page each section
starts on. The script then inserts blank pages (KDP), works out folios (roman front matter, arabic from
Chapter 1), re-prints with the real numbers in the contents, overlays running heads and folios
(a second print), shifts KDP pages toward the outside edge for the gutter, and writes bookmarks,
page labels and metadata with pikepdf. It warns if any text falls outside the text block.

Fonts: EB Garamond (body) and Montserrat (cover lettering), both SIL Open Font License (see `fonts/`);
code samples use the system's JetBrains Mono.

Book order (from each `outline.md`): Simply: note, chapters 1-12, letter, glossary, safety checklist.
Beginners: how to use, chapters 1-15, glossary, checklist. Pros: preface, chapters 1-16, appendix, glossary.

## Where the book text is
The Markdown manuscripts are NOT in this public repo (they are sold). Get the zip from Drive: KDP Ready Books >
"AI Books by Joseph Townsel (3 books)" > "AI Books - manuscript sources (Markdown, 2026-12-27).zip", unzip it into
docs/ai-books/ (it creates simply/, beginners/, pros/; they are git-ignored), then run the build. After editing a book,
upload a new zip to the same Drive folder.
