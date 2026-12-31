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

## 2026-12-31: faster (Joseph: "Yes")
The plan was back at 9.4 of 10.7 GB a day after the studio offload fix: social post videos (2.8 GB) waited 14 days.
Now: posted files 2 days after their last post, unused files 3 days, and booked posts whose file the posting service
already holds (`up_job` or `yt_id` set) right away (the poster restores any of them from the archive if it must resend).
First run: 208 files, 1,112 MB archived; the plan went to about 8.2 GB used (77%). Still on the server: booked posts not
handed over yet (~620 MB), preview pages in concepts/ (~1 GB), lip-check program, full-show episodes, backups.
Old script: site-backups/cleanup-2026-12-31-before-2day/.
- **Preview pages (Joseph, 2026-12-31: "Yes older than 3 days"):** 28 folders in `appplanetusa/concepts/` whose newest file was
  over 3 days old were copied to the archive (`concepts/<folder>/<file>`), then replaced by a short "This preview was archived"
  page. Kept: maya-ugc, plugin-ads, prayday-ads, superhero-scenes (used by live pages) and movie-review-*. 525 MB freed; the plan
  went to about 7.7 GB used (72%). List: `portal-data/archived-concepts.json`. Bring one back: `ar_restore("concepts/<folder>/<file>", dest)`
  for each file (the list has the file count).
