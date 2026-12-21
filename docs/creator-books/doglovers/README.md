# Dog Lovers coloring books (5 books, 2026-12-03)

Creator **Dog Lovers** (TikTok @dog.lovers476, Instagram @mydoglovers220). Store: https://appplanetusa.com/doglovers/store/

Five original books, each 40 AI-drawn designs, $9.99. They're original books in the five top-selling dog coloring styles, not copies of any existing book:

| # | Book | Style |
|---|------|-------|
| 1 | Cozy Paws | bold & easy, adults/teens |
| 2 | Dog Breed Mandalas | detailed mandala portraits of 40 breeds |
| 3 | Golden Hearts | realistic Golden Retriever scenes |
| 4 | Puppy Playtime | big & simple, kids 4-8 |
| 5 | Dogs Doing Human Things | funny scenes |

Each book is sold two ways:
- **Store PDF** (42 pages: cover, info page, 40 designs). Sold on the Dog Lovers store with the usual stamped one-time download.
- **Amazon KDP paperback**: 8.5x11 in, no bleed, white paper, black and white. The interior PDF has 86 pages with one design per page and blank backs. Use a full-wrap cover PDF (spine 0.1937 in, no spine text) and list it at $9.99.

KDP has no public upload API, so Joseph publishes on kdp.amazon.com using `listings/<book>.txt`. When a book is live, paste its Amazon link into Admin → Creators → Store → the book → "Printed book on Amazon". That shows the button "📦 Order the printed book on Amazon" (portal change, see `portal-creator-store.diff`).

## Rebuild
Art: Higgsfield `gpt_image_2_6`, 3:4, medium quality, 2k, 1.75 credits each (covers: high). Job IDs are in `ids.tsv` (index → job), where:
- 101-140 are book 1 pages, 201-240 book 2, and so on through 501-540;
- 601-605 are the covers;
- 901 is the avatar and 902 the banner.

Result URLs follow `https://d8j0ntlcm91z4.cloudfront.net/user_.../hf_<date>_<time>_<job>.png`; `find.py` locates them, and `get.sh`/`fetch.sh` download them to `raw/`.

1. `python3 prep.py`: converts `raw/` to `pages/<index>.png` (2235x2994, 1-bit, 300 DPI).
2. `python3 build.py`: writes the HTML and `listing.txt` to `out/<n>-<slug>/`.
3. `node render.cjs`: produces `interior.pdf` (KDP), `cover.pdf` (KDP full wrap 17.4437x11.25 in), `digital.pdf` (store) and `front-hi.png`. Fonts come from Google Fonts.
4. `python3 store.py`: writes the store cover and 5 previews (marked PREVIEW) to `store/`.
5. Server: upload the PDFs to `portal-data/creators/<media id>.pdf` (IDs in `media-ids.json`) and the pictures to `portal-data/store/`. Then run `python3 merge.py creators.json creator-store.json` on fresh server copies and save the `.new` files back. It refuses to run twice.

The FPDI download stamping was tested on the largest PDF (25 MB, 42 pages): 0.1 s, 57 MB of memory.

## Ads (2026-12-02)
`ads/`: TikTok photo slideshows (no credits; uses the book art), one intro post and one per book.
- `slides.py` → `render-slides.cjs` renders `out-ads/<post>/tt-NN.jpg` (1080x1920) and `ig-NN.jpg` (1080x1350).
- `posts.py` adds the posts as approved TikTok posts to creators.json. The media IDs are in `ads-media.json`.
- Schedule: intro Dec 2 22:15 ET, then books 1-5 on Dec 3-7 at 18:00 ET.
- Joseph posts the Instagram copies by hand, using `instagram-captions.txt`.

## Posters (2026-12-02)
- Joseph's 4 puppy photos were upscaled to 4096² with Higgsfield (jobs 372c55db, 262ee9a8, 82868956, 97267f27; 8 credits).
- Store items `dlposter1-4` at $3.69. Each is a 2-page PDF: the full poster, plus a letter-size page. Media IDs are in `ads/poster-media-ids.json`.
- Ad: `ads/slides-posters.py` → `render-posters.cjs`, a TikTok slideshow scheduled for Dec 3 at 12:30 ET.

## Domain (2026-12-03)
- `doglovers.space` is registered in Joseph's Bluehost account and uses Bluehost nameservers.
- It is a cPanel add-on domain, with docroot `public_html/doglovers-space`.
- Its `.htaccess` (copy in `domain/htaccess.txt`) sends visitors to https://appplanetusa.com/doglovers/store/ with a 302 redirect. The redirect leaves `/.well-known/` reachable so AutoSSL can issue the certificate.

## Bone wallpaper (2026-12-03)
The Dog Lovers store and link page have a tiled bone background (soft gold bones on the dark purple). Code: `cs_bones_svg()` and
`cs_wall()` in portal/creator-shop.php, turned on by `'wall' => 'bones'` in the doglovers CS_PAGES entry; `st_head()` in
creator-store.php takes it as a new last argument. Other creators are unchanged. Diff: `portal-bone-wallpaper.diff`,
screenshot `bone-wallpaper-store.png`. Backups: site-backups/appplanet-portal-creator-{shop,store}.php-2026-12-03-before-bone-wallpaper.

## Personalized coloring book + My orders (2026-12-03)
**What buyers get:** they upload 1-10 photos (their dog, kids, family), type a name, occasion (Birthday / Holiday / School /
Just because), an optional cover banner and "from" line, and pick which book's dog designs to mix in. $9.99 through Stripe.
**Downloadable PDF only, nothing printed or shipped** (Joseph's rule: say it on the card, banner, page, checkout and emails).
We email the finished PDF within 48 hours (CS_PERS_HOURS).

- Order page: https://appplanetusa.com/doglovers/personalized/ (st_pers_page in creator-store.php). Glowing banner at the top
  of the Dog Lovers store; store item `dlcustom` (pers: true). Dog Lovers store tabs: Coloring Books + Posters only
  (CS_PAGES 'cats'); posters moved to the new 'posters' category.
- Data: portal-data/pers-orders.json (orders), portal-data/pers/<order>-<n>.jpg (photos, private), portal-data/pers/<order>-book.pdf
  (finished book). Paid orders show in Admin → Creators → Store → Personalized coloring books (photos open there, admins only).
- **My orders:** https://appplanetusa.com/portal/my-orders.php?c=doglovers. Buyers sign in with only their email (6-digit code,
  own codes in portal-data/buyer-codes.json, session key `buyer`, never the client portal), see every order, get a fresh
  download link (max 10 per order), and start a new personalized book. Linked from the stores, order page, download page and emails.
  Joseph (2026-12-03): always tell buyers "Your orders are always in My orders" (store line under the header, book cards, order page,
  download page, every email).
- **Credits per order:** Joseph's standing OK (2026-12-03, "go 8 credits"): up to 8 credits per paid personalized order (about 0.75 per photo page).
- Diff of the portal changes: `portal-personalized-and-my-orders.diff`; new files in `personalized/`.

### Making a book (each paid order)
1. Admin → Creators → Store → Personalized coloring books: read the order, open the photos (or fetch portal-data/pers/<order>-N.jpg with tools/cpanel).
2. Turn each photo into a coloring page (Higgsfield image edit with the photo as reference: "clean black-and-white coloring-book
   line art, bold outlines, no shading, white background"). This costs credits: get Joseph's "Go N credits" first.
3. Cover (photo and dog art side by side, nothing covers the dogs):
   `python3 personalized/cover.py --book 4 --name Emma --banner "Happy 7th Birthday!" --from "With love from Mom" --photo photo-1.jpg --raw <coloring page pngs> --font personalized/LilitaOne-Regular.ttf --out cover.html`
   then `node personalized/render-cover.cjs cover.html cover.jpg cover.pdf`. School names like "Ms. Lopez's Class" stay as typed.
4. Book: cover, then the photo pages, then designs from the chosen book to about 40 pages (same page setup as build.py), as one PDF.
5. Upload it as portal-data/pers/<order>-book.pdf (UPDIR=/home1/thrypjmy/portal-data/pers node tools/cpanel/upload.mjs …) and press
   **Upload and send** with no file chosen; the buyer gets a one-time link and the order shows Ready in My orders.

Backups: site-backups/appplanetusa-portal-{creator-shop,creator-store,creator-download,store-img}.php-2026-12-03-before-personalized,
…-before-my-orders, creator-store.json-2026-12-03-before-personalized and -before-new-cover.

## Movies tab (2026-12-19)
Joseph: "Let's add a tab for movies on the dog store that takes them to this site." The sticky tabs at the top of the Dog
Lovers store are now 📚 Books · 🖼️ Posters · 🎬 Movies; Movies goes to https://doglovers.space/movie/ (the personalized
Emma and Bailey movie site). Dog Lovers only; Cat Lovers keeps Books + Posters. Code: portal/creator-store.php (tabs block
before st_countdown), diff `portal-movies-tab-2026-12-19.diff`, screenshot `shots/movies-tab-phone.png`.
Backup: site-backups/appplanetusa-portal-creator-store.php-2026-12-19-before-movies-tab.

## Emma and Bailey Color the Seasons (2026-12-21)
Joseph: "add that book to the dog store for sale $3.69". Made in Spark Studios with Joseph's saved Emma and Bailey characters
(studio job j1bbof5m9lcTu3l9). Store item `dlemma1`, $9.99 (was $3.69; Joseph 2026-12-21: "All coloring books $9.99 and reading picture books $3.69"), media `a63cd279cd.pdf`: 23 pages (cover, title, copyright, 20 pages
to color), built from the studio's KDP files. Cover and 5 PREVIEW pictures are in portal-data/store. Backups:
site-backups/creators.json-2026-12-21-before-emma-coloring and creator-store.json-2026-12-21-before-emma-coloring.
The KDP interior and cover PDFs (8.5x11, 42 pages) are at appplanetusa.com/studio/m/j1bbof5m9lcTu3l9-interior.pdf and -cover.pdf.

## Picture Books tab + Emma and Bailey and the Runaway Kite (2026-12-21)
Joseph: "All coloring books $9.99 and reading picture books $3.69", then "Yes" to a Picture Books tab.
- Live portal: new category `'picture' => 'Picture Books'` in ST_CATS (creator-store.php); Dog Lovers CS_PAGES cats are now
  coloring, picture, posters (creator-shop.php). Backups: site-backups/creator-{store,shop}.php-2026-12-21-before-picture-tab.
- Store item `dlkite1`, $3.69, cats ['picture'], media `d548b82ed0.pdf` (24 pages: cover, title, copyright, 20 story pages, The End),
  made from studio job 0bXTJL9HqBTeUTqy. The card picture is 900x1200: the square cover on a blurred background, because store cards are tall.
- Page 14 said "his tail... he agreed" (Bailey is a girl). It was fixed in the studio job and the book rebuilt on the server, so the KDP files are correct too.
- Backups of the store lists: site-backups/{creators,creator-store}.json-2026-12-21-before-kite.

## One "sell your product" box (2026-12-21)
Joseph: "These two buttons are the same keep the top one". The lower "Sell your digital product here" box (section.cta) was removed
from live portal/creator-store.php, so every creator store now shows only the yellow "Have a digital product? Sell it here." banner. Backup:
site-backups/creator-store.php-2026-12-21-before-one-sell-box.
