# Free download of the month (Joseph, 2026-12-27)

"Let's pick a new coloring book as our free download of the month and let it run for 30 days then automatically choose another."

- Dog Lovers and Cat Lovers each give away one coloring book for 30 days, no code needed: `/doglovers/free/`, `/catlovers/free/`.
- When a month ends, the next visit picks another book on its own (`cf_month_next` in portal `creator-free.php`): only coloring
  books (no posters, novels, personalized books), never the same book twice in a row, every book once before any repeats,
  Christmas books only picked in November.
- Shown on: a red banner under the 30% off ticker on both stores, and a button on the link page (`/doglovers/`).
- Claims are recorded like the old free codes (amount 0, `free` = `MONTH-<STORE>-<YYYYMMDD>`), get the normal download email,
  and never count as sales. Admin → Creators → free-book tile shows visitors and claims per month.
- Data: `portal-data/free-month.json` (current pick, used list, past months). To change this month's book early, edit `item`
  there (or delete the store's entry and the next visit picks a new one).
- First picks (2026-12-27 to 2027-01-25): Dog Lovers "My First Puppies", Cat Lovers "Stained Glass Cats".
- Files: `creator-free.php` (live copy), `portal-store-and-links.diff` (store banner + link-page wording),
  `catlovers-free-index.php` (new page stub at public_html/appplanetusa/catlovers/free/index.php).
  Backup: site-backups/portal-2026-12-27-before-free-of-month/
