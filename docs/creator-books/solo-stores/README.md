# Dog Lovers and Cat Lovers show only their own books

Joseph, 2026-12-03: "remove the other creators books from the cat and dog store".

- `ST_SOLO` in `portal/creator-store.php` lists the stores that skip the "More from our creators" section. Right now that is doglovers and catlovers.
- Paid Featured listings still show; the seller pays $9.99 a month for that spot.
- Other creators' stores still show the dog and cat books under "More from our creators".
- Backup: `site-backups/creator-store-2026-12-03-before-solo-stores.php`.

## Undone (2026-12-03, later)
Joseph: "Let's add the other creators books back to both the dog and cat store that's our example for others to post there".
`ST_SOLO` is now `[]`, so both stores show every creator's books again. Backup: site-backups/creator-store-2026-12-03-before-other-books-back.php.
