# Nightly server backup

`nightly-backup.php` runs every night at 2:37 AM server time (cPanel cron) from
`/home1/thrypjmy/backup-jobs/nightly-backup.php`, logging to `backup-jobs/backup.log`.

- `studio-data` and `security-watch` are copied whole (accounts, credit ledger, orders, books).
- `portal-data`, `clipnow-data` and `design-uploads` keep their records (JSON, settings, orders, posts)
  and skip media and files over 5 MB (creator videos and pictures can be made again).
- Zips go to `/home1/thrypjmy/site-backups/nightly/backup-YYYY-MM-DD.zip` (outside public_html, mode 600);
  the newest 14 are kept.
- After each run it checks the studio credit ledger is inside; if anything fails, the studio admins get an email.

First run 2026-12-22: 105 MB, 1,757 files; restore test passed (all 443 JSON records readable,
ledger identical to the live copy).

Restore one file: download the zip with `cp_get`/cPanel File Manager, unzip, and copy the file back
after downloading the live copy first (golden rule 1). Never overwrite live data without a fresh backup.

These backups live on the same server. A copy somewhere else (for example Google Drive) is still to do.
