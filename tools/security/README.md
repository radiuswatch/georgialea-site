# Site security tools

## Nightly file-change alarm (`integrity.php`), live since 2026-12-04
- On the server at `/home1/thrypjmy/security-watch/` (outside public_html), cron `13 1 * * *` server time (3:13 AM ET):
  `cd /home1/thrypjmy/security-watch && /usr/local/bin/php integrity.php >> run.log 2>&1`.
- Hashes every code file under `public_html` (php, html, js, css, .htaccess, ini, svg ...; about 500 files) and compares
  with the night before. New, changed or deleted files, PHP in upload folders and known malware patterns
  (eval/base64, gzinflate, `$_POST[...]()`, long hex or charcode strings) are emailed to the addresses in
  `security-watch/notify.txt` (server only, not in this public repo). The `history.log` beside it keeps every report.
- After our own deploys the next morning's email lists the files we changed; that is expected. Lines marked `!!` are
  never expected: check and quarantine those files (`/home1/thrypjmy/quarantine/`), never just delete them.
- Modes: no argument = nightly run; `--accept` saves the current files as good; `--report` / `--scan` print only.
- First scan 2026-12-04: 506 code files, nothing dangerous. Read-only: it never changes a site file (cards included).

## Already in place before
- Public forms: honeypot field + per-connection rate limit (`portal/ratelimit.php`, 2026-11-23).
- GitHub: secret scanning and push protection are on for this repo; a local scan of all files and history found no keys.
- Email: SPF, DKIM and DMARC exist for appplanetusa.com, clipnow.vip, georgialea.com and doglovers.space.
  Open: doglovers.space DMARC is `p=none` (should be `p=quarantine` like the others); georgialea.com has a stray
  DMARC text on the root name (harmless, can be deleted). DNS edits need Joseph's OK.
