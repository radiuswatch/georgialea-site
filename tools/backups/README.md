# Nightly server backup

`nightly-backup.php` runs every night at 2:37 AM server time (cPanel cron) from
`/home1/thrypjmy/backup-jobs/nightly-backup.php`, logging to `backup-jobs/backup.log`.

- `studio-data` and `security-watch` are copied whole (accounts, credit ledger, orders, books).
- `portal-data`, `clipnow-data` and `design-uploads` keep their records (JSON, settings, orders, posts)
  and skip media and files over 5 MB (creator videos and pictures can be made again).
- Zips go to `/home1/thrypjmy/site-backups/nightly/backup-YYYY-MM-DD.zip` (outside public_html, mode 600);
  the newest 3 are kept (Joseph, 2026-12-28: "Keep the last 3 nightly backups on the server").
- After each run it checks the studio credit ledger is inside; if anything fails, the studio admins get an email.

First run 2026-12-22: 105 MB, 1,757 files; restore test passed (all 443 JSON records readable,
ledger identical to the live copy).

Restore one file: download the zip with `cp_get`/cPanel File Manager, unzip, and copy the file back
after downloading the live copy first (golden rule 1). Never overwrite live data without a fresh backup.

## Weekly copy to Google Drive (off the server)

Every Sunday a scheduled task in the owner's session copies the newest backup's records to the private Drive folder
"Server backups (private - do not share)" (folder id 1dyLWXdjvtYuxVQTA-WwjMS6bPiODMyMe). The Drive connector only takes
files up to about 7 MB, so the copy holds the records (accounts, credit ledger, orders, posts, settings: about 1.5 MB),
not pictures, videos, books or fonts, which stay in the 3 nightly server backups.

Steps (the scheduled task follows these):
1. `tools/backups/fetch-latest.sh <scratchpad>/bk` downloads and checks the newest nightly zip.
2. `python3 -I tools/backups/drive-pack.py <that zip> <scratchpad>/bk/drive` makes `backup-DATE-records-partNofM.zip`
   files under 6 MB each (each opens on its own) and prints `path sha256 size`.
3. Upload each part to the folder with the Drive connector (`create_file`, `base64Content` = `sha256:<hash>:<path>`,
   `disableConversionToGoogleType` true), then download it back and compare the sha256.
4. Keep the newest 8 weeks in the folder: trash older `backup-*-records-*` files there.
5. Delete the local files. Never share the folder: the files hold customer emails and service keys.

First copy 2026-12-22: 1,543 files, 1.5 MB, Drive copy checked byte for byte.
