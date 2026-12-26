# Private archive and nightly cleanup (2026-12-26)

Joseph: "I want to save a copy of everything not just delete it and a nightly clean up would be great".

- **Archive:** Cloudflare R2 bucket `server-archive` (private: no public address). The server writes with the studio's R2 key
  (studio-data/config.json). First 10 GB of R2 storage is free, then about 1.5¢ per GB a month.
- **`nightly-cleanup.php`** (cron 3:17 am server time, log `backup-jobs/cleanup.log`, `--dry` to preview), deployed to
  `/home1/thrypjmy/backup-jobs/` with `archive-lib.php`:
  1. Posting library (`portal-data/creators`): files whose posts have all gone out and whose last post date is 14+ days ago,
     and unused files 14+ days old. Copied to `portal-creators/<file>`, size checked, then removed. Listed in
     `portal-data/archived.json`.
  2. Every nightly backup zip copied to `nightly/` (the backup job keeps 14 nights on the server; the archive keeps all).
  3. One-off backup folders in `site-backups/` 30+ days old: copied to `site-backups/<folder>/`, then removed.
  A file is removed only after the archive holds a copy of the same size; anything that fails stays and emails the owner.
- **Restore:** the poster (`creator-poster.php`, `cr_unarchive`) fetches an archived library file back by itself when a post
  needs it again (tested: save, delete, restore, same file). By hand: `ar_restore($key, $dest)` in `archive-lib.php`.
- First run 2026-12-26: freed 637 MB (288 files archived; 1,163 MB in the archive with the nightly zips). All 626 files used
  by booked posts were still on the server afterwards.
