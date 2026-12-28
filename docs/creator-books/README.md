# AI creator books (Dec 2026)

Sources for the three books added to the creator stores on 2026-12-02:

| Folder | Book | Store item | Price |
|---|---|---|---|
| `darius/` | The Mechanics of Old Money & the New Money System (25 pp) | `darius2` | $6.66 |
| `elena/` | The Mindset of Becoming a Wife in 2027 (25 pp) | `elena2` | $3.33 |
| `zuri/` | OMAD: The One Meal A Day Reset, a gentle 1-to-30-day plan (24 pp) | `zuri2` | $9.99 |

Build: `python3 build.py && node render.cjs` in a folder (Playwright Chromium; fonts load from Google Fonts).
`cover.jpg` is a new Higgsfield photo of the creator (Darius on a yacht, Elena at a wedding, Zuri meditating on a beach).

Rules these follow: AI-generated creator label, no income / weight-loss / cure claims, never the word "therapy",
OMAD = ONE meal a day (never a no-food fast), safety page first. Every book in the store needs a reader preview
(cover + sample pages marked PREVIEW), made in Admin → Creators → Store → "Make preview".

## Solomon Reed (4th creator, Dec 2, 2026) — natural living, off grid

| Folder | Book | Store item | Price |
|---|---|---|---|
| `solomon-gut/` | Root & Gut: The Old Ways to a Happier Gut (26 pp) | `solomon1` | $9.99 |
| `solomon-remedies/` | 25 Old-Time Remedies: Plant Wisdom for Everyday Comfort (29 pp) | `solomon2` | $9.99 |

Solomon is NOT a doctor or naturopath (no credentials). Remedies are traditional comfort practices for minor complaints only;
every herb/remedy lists who should avoid it, interactions and when to see a doctor; never cure/treat/detox claims.
His face is original (Joseph's "Tyson Beckford" reference was used only as a type, never as a likeness).

## KDP files for every new book (Joseph, 2026-12-15)
"When a new book is created go ahead then and build the files for kdp so it will be done ahead of time" and "Make a folder for
all kdp ready books". Every new book (daily run, one-off like Bible Adventures, Emma & Bailey) gets its KDP `interior.pdf`,
full-wrap `cover.pdf` and `listing.txt` built the same day and uploaded to the Google Drive folder **KDP Ready Books**
(`1Bg-kuEzB7GkN4JY8sFHMLvjyr6XIyEv9`), one subfolder per book. See `daily/RUNBOOK.md` step 9. For an older daily book whose
files are gone, rebuild with `python3 daily/kdp_only.py NN dog <workdir>` (it needs the page art in `<workdir>/raw/`).
Already in the folder: Cozy Paws, Dog Breed Mandalas, Golden Hearts, Puppy Playtime, Dogs Doing Human Things (zips),
Kawaii Puppies, My First Puppies, Bible Adventures, Amazing 2026, Emma and Bailey Color the Seasons and Emma and Bailey and the Runaway Kite (2026-12-21, made in Spark Studios; the connector stops at about 7 MB, so the coloring interior is stored as 1-bit black and white (1.6 MB) and the picture book's at JPEG quality 42 (6.9 MB). Same pages and sizes, and the words are still sharp; the full-quality files are in the studio's book zip); Zentangle Dogs has its listing only (interior 10.3 MB, cover 9.8 MB are too big for the connector).

### KDP ISBNs (free KDP ISBN, imprint Independently published)
| Book | ISBN | Date |
|---|---|---|
| Emma & Bailey's Bible Adventures | 9798152503050 | 2026-12-14 (published, amazon.com/dp/B0HW4CCG2Q) |
| Kawaii Puppies | 9798152867879 | 2026-12-15 |

KDP series rule (2026-12-15): the "emma & bailey" series holds only books starring Emma and Bailey (Magic Book, Bible Adventures). Dog Lovers books such as Kawaii Puppies stay out of it. KDP limits new paperback titles per week; the limit resets Sunday 00:00 UTC (Saturday 7 PM ET).

### Stores: other creators show only their newest book (Joseph 2026-12-17)
"Not the dog lovers book just the other creators." portal/creator-store.php (live only), section "More from our creators":
one card per other creator, their newest book (posters only if they have no book), tapping it opens
/<creator>/store/?src=<this store>; button "Visit store ›". The store's own books are unchanged. Applies to every store.
Dog Lovers store: about 25 cards became 5. The links page (/doglovers/) was briefly changed to "newest book only" and
put back the same day. Backup: site-backups/creator-store.php-2026-12-17-before-newest-per-creator.php

### Dog Lovers store follow buttons (Joseph 2026-12-17)
"Add the buttons for the other social media on the dog store I only see Facebook" -> `ST_SOCIAL['doglovers']` in live
portal/creator-store.php now has Facebook, Instagram (@mydoglovers220), TikTok (@dog.lovers476) and YouTube (@Coloryourdog,
new red 'yt' look). "Make them uniform in size" -> every follow button is 158px wide, centered (2 per row on a phone, no
sideways scroll). Backups: site-backups/creator-store.php-2026-12-17-before-dog-social.php and -before-uniform-buttons.php.

## Novels tab + "The Lighthouse Key" in every store (2026-12-21)
- Joseph: "Put it in the store $19.99" / "Add novel tab to every store and add the book", author "Joseph Townsel", PDF + Kindle file.
- Book: Spark Studios novel job IrOfiuYatyVcocIl, remade with author Joseph Townsel (new cover art). 122 pages, 6x9, 37,107 words.
- Items (one per store, cats ['novel'], "$19.99", `author` field = byline on the card): zurilk1, dariuslk1, elenalk1, solomonlk1,
  dllk1, cllk1. Each has its own media copy in portal-data/creators/<id>.pdf plus `"epub": "<id>.epub"` on the media record.
- portal/creator-store.php: ST_CATS 'novel' => 'Novels'; 📖 Novels tab and section; novels never count as a creator's
  "newest book" in "More from our creators"; card byline uses the item's `author` when set; note says "PDF + Kindle file (EPUB)".
- portal/creator-shop.php: doglovers and catlovers 'cats' include 'novel'.
- portal/creator-download.php: when the media has an epub, a second button "Download for Kindle (EPUB)" (&f=epub), not stamped;
  it uses the same one-time link, so the buyer gets both on the same device within the 15-minute retry window.
- Backups: site-backups/*-2026-12-21-before-novels (php) and *-2026-12-21-before-novel (json).
- Download names: The-Lighthouse-Key.pdf and The-Lighthouse-Key.epub in every store (media "name").
- KDP Ready Books / "The Lighthouse Key" (Drive folder 1foHlmFDdSVzsZz5M6xti4Ppi6A0T3oOo, 2026-12-21): interior.pdf (122 pages,
  6x9, no bleed), paperback-cover.pdf (122 pages, white paper), book.epub, ebook-cover.jpg, listing.txt (title, subtitle,
  description, categories, 7 keywords, AI disclosure, suggested prices $4.99 eBook / $12.99 paperback). Joseph uploads in KDP.

## "The Listing" (novel, 2026-12-22)
- Suspense novel by Joseph Townsel, 60 chapters, about 90,000 words. Written in this repo's session from a master prompt + stage plan.
- Drive folder "The Listing (novel)" 132vJYYBPRJY_ykwFmUf-NQ0J3h02FzH9: EPUB, 6x9 PDF (320 pages), DOCX, source chapters zip.
- Share page (noindex): appplanetusa.com/concepts/the-listing/ (server folder public_html/appplanetusa/concepts/the-listing/:
  index.html, cover.jpg, The-Listing.epub, The-Listing-6x9.pdf). Not in any store.
- Cover (Go 3, 2026-12-22): option 4, phone recording the house, one lit window. Options page concepts/the-listing/covers/.
  Drive: "The Listing - Kindle cover.jpg" (1600x2560), "The Listing - paperback cover (6x9, 320 pages).pdf" (12.97 x 9.25 in,
  spine 0.721 in white paper, barcode box left blank for KDP). EPUB now has the cover inside.
- In the stores (Joseph 2026-12-22: "Put it in all the same stores $16.99" / "Not the dog and cats stores"): items zuritl1,
  dariustl1, elenatl1, solomontl1 (cats ['novel'], $16.99, author Joseph Townsel, released 2026-12-21 because the server
  date was still the 21st). Media 7baa0a6c82 / 38a585c979 / 96c9a94214 / a8ce4f3b3f ("The-Listing.pdf" + epub). Cover
  item-<id>.jpg (900x1200), previews prev-<id>-1..5.jpg = PDF pages 1-5. Not in Dog Lovers or Cat Lovers.
  Backups: site-backups/creator-store.json- and creators.json-2026-12-22-before-listing. Server stamp test: 320 pages OK.

## Prices (Joseph, 2026-12-26: "Update all to $3.69 coloring books and posters")
Dog Lovers and Cat Lovers site downloads: every coloring book (23) and every poster (10) is $3.69 (books were $9.99,
posters $3.69; a short step through $3.99 the same day). Unchanged: The Lighthouse Key novel $16.99, Personalized
Coloring Book $9.99, Runaway Kite picture book $3.69. Amazon prices untouched. The 30% off for 3+ items still applies.
Prices live per item in portal-data/creator-store.json (`price`); backup site-backups/creator-store-json-2026-12-26-before-coloring-399.json.
- Discount (Joseph, 2026-12-26: "30% off on any order over $50.00", "Update the banner also"): Dog/Cat cart is now 30% off any
  cart of $50.00+ at full prices (was 3+ items). portal/creator-store.php (live only): ST_BUNDLE_MIN_CENTS 5000, st_bundle_on(),
  cart bar says "Add $X more for 30% off", scrolling banner "30% OFF any order of $50 or more". creator-shop.php: new Stripe
  coupon BUNDLE30OVER50 ("30% off orders $50+"); carts started before ST_BUNDLE_SWITCH under the old 3+ rule still deliver.
  Tested: 13 items $47.97 no discount; 15 items $55.35 -> $38.74 at Stripe. Backups: site-backups/portal-creator-{store,shop}.php-2026-12-26-before-50-discount.

## Store tabs on iPhone (fixed 2026-12-28)
Joseph: "buttons not working when I tap them" on the Dog Lovers store. With four tabs (Books, Novels, Posters, Movies) the
sticky bar was wider than a phone, so the page could be dragged sideways and Safari took taps on the bar as drags; a jump that
did happen landed far down (the lazy pictures above the section loaded and pushed it away, often onto the contact form).
Fix in portal/creator-store.php (live; diff in portal-tabs-iphone-fix.diff, backup site-backups/creator-store.php-2026-12-28-before-tab-fix):
the bar slides sideways inside itself (overflow-x, smaller text with 4 tabs), and a small script scrolls to the section and
corrects the spot for ~2 s while pictures load (stops if the person touches the screen). Tested iPhone SE / 14 / iPad: every
tab lands right under the bar; page no wider than the screen.
The Listing is on Zuri, Darius, Elena and Solomon only (Joseph 2026-12-22: "Not the dog and cats stores"), so Dog Lovers shows 1 novel.
