# Admin → Movies tab (App Planet USA portal, 2026-12-19)

Joseph: "I need to add the tab in the admin for movies and add the same site tracking as I did for home tours".

The portal lives only on the server (`public_html/appplanetusa/portal`, not in this repo). Copies here:
- `movies-admin.php`: the whole new file (uploaded as `portal/movies-admin.php`).
- `portal-movies-tab-2026-12-19.diff`: the small changes to `admin.php` (tab route) and `lib.php` (`admin_tabs`: Movies tab with a
  badge for movies waiting for approval).
- Backups on the server: `site-backups/admin.php.2026-12-19-before-movies-tab`, `site-backups/lib.php.2026-12-19-before-movies-tab`.

What the tab shows (read-only; reads `/home1/thrypjmy/movie-orders`):
- **Waiting for your approval**, with a link to each movie's review page (Approve / Redo there).
- **Sales**: Today, Last 7 days, This month (Eastern), All time, Movies sold, Free / test movies, Free previews made, latest 15 sales.
  A movie counts as sold from its first `paid` history entry. The amount is the `$12.34` in its note; a note with "test" in it
  (e.g. MOVIETEST100) counts as free; otherwise $39.99. So mark payments like `producer.sh status KEY paid "Shopify #1004, $39.99"`.
- **Site tracker**: 7/30/90 days, visitors, each click, previews made, paid movies, sales per 100 visitors, visitors per day, sources.
- **All orders**: started, child, adventure, style, status, customer email, Open link.

The tracker itself is on the movie site (`movie/track.php`, `track_js()` in `movie/lib.php`), same method as the Home Tours tracker.
