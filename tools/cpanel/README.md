# Server helpers (cPanel API)

Both read `CPANEL_USER` and `CPANEL_TOKEN` from the cloud environment. No secrets live in this repo.

- `cpanel.sh` — `source tools/cpanel/cpanel.sh`, then `cp_list DIR`, `cp_get DIR FILE`, `cp_save DIR FILE LOCALFILE` (text files),
  `cp_mkdir PARENT NAME`. Use `cp_get` only for text (JSON, HTML, PHP): binary files come back damaged.
  Files over 1 MB (portal-data/creators.json since 2026-12-06): `cp_get` switches to API 2 `Fileman::viewfile` and `cp_save`
  to an upload that it reads back and compares; nothing changes for the caller. Don't use cPanel's `/download` URL: the token
  gets 403 there.
- `cp_forwarder NAME` — sends NAME@appplanetusa.com through the mail relay (`tools/mail-relay/`) to the owner inbox. Standing rule (Joseph, 2026-12-03): every new creator gets one, without asking.
- `upload.mjs` — binary uploads (videos, images, PDFs). See the header for the command.

Key paths: ClipNow docroot `/home1/thrypjmy/public_html/website_05f463c5`, ClipNow data `/home1/thrypjmy/clipnow-data`,
App Planet portal `/home1/thrypjmy/public_html/appplanetusa/portal`, portal data `/home1/thrypjmy/portal-data`
(`creators.json`, `creators/<id>.mp4|pdf|jpg`), creator galleries `/home1/thrypjmy/public_html/appplanetusa/ai-creators/<creator>/`,
backups `/home1/thrypjmy/site-backups` (name them `<what>-YYYY-MM-DD-before-<change>`, then read them back and compare).
Binary files on the server can't be downloaded with this token; keep local masters of anything you upload.

## Server PHP is cached: give each one-off script a new name
The server caches PHP files (opcache). Uploading new code over a script you already ran can still run the **old**
code for a while (2026-12-21: a rebuild ran the previous script and remade the old video). For one-off check/build
scripts, use a new file name every time (e.g. `ck-<job>-<token>.php`), and afterwards overwrite it with
`<?php http_response_code(404);` and confirm the 404. Real site files are fine: their own version numbers move on.

## Disk cleanup 2026-12-29 (Joseph: "Yes")
The hourly watch warned the plan was 90% full (9.7 of 10.7 GB). Biggest user: `portal-data/creators` (social post files, 3 GB).
Deleted only (a) files whose posts were all published already (172 files, 1,079 MB; their media records now carry
`file_removed`) and (b) files no post and no media-library entry used (130 files, 222 MB). Kept: waiting posts' files,
library files, Spark customer creations (`studio/m`), the full-show episodes (`family-videos`), backups.
Result: about 8.4 GB used (about 78%). Post records backed up first: site-backups/creators-2026-12-29-before-media-cleanup/.
It fills again as posts add files: repeat the same cleanup, or get a bigger plan.
