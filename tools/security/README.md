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

## Twice-weekly full check (`check.py`), Monday and Thursday at midnight ET (Joseph, 2026-12-07)
- `python3 tools/security/check.py` (read-only, about 5-10 minutes). It checks:
  1. Every site from the outside (georgialea.com, appplanetusa.com, clipnow.vip, doglovers.space, happycats.website and the
     ejspro / tabzero / sites subdomains): http -> https redirect, security headers, server errors, and that private paths
     (`.git`, `.env`, `config.json`, `error_log`, backups, `portal-data/`, `clipnow-data/` ...) and folder listings are NOT
     readable from the web.
  2. Server files: walks public_html (names only) for backup/dump/secret-like files and PHP inside upload/image folders;
     private data folders must stay outside public_html.
  3. The nightly file-change alarm (`security-watch/run.log`): ran in the last 2 days, nothing marked dangerous.
  4. Hosting account: unknown cron jobs, unknown FTP accounts, files in anonymous FTP, SSL certificates close to expiry.
  5. Email spoofing protection: SPF, DKIM and DMARC for the four mail domains.
  6. This public repo: key patterns and private file names in tracked files; GitHub secret scanning / push protection on,
     no open alerts.
- Scheduled task trig_018sDRh6X1sd84HwVfjCgF4t (fresh session each run, push notification to Joseph). It has no Supabase
  connector (connectors can't be attached from here); add Supabase to it in claude.ai's scheduled tasks page to include step 2.
- The scheduled session also runs the Supabase security advisors (CourtWatch, RadiusWatch) and compares with the last report.
- Reports are NOT committed (public repo). They are saved on the server in `/home1/thrypjmy/security-watch/reports/`
  (outside public_html) and summarized to Joseph. The check never fixes anything by itself: fixes that touch live sites,
  DNS or databases are proposed and wait for Joseph's OK.
- 2027-01-01 (Joseph: "Yes fix both"): Force HTTPS Redirect turned on for ejspro.georgialea.com and tabzero.georgialea.com
  (cPanel SSL toggle; both now 301 to https, tabzero dispatch.html still opens). `studio/movie-preview.php` and `studio/health.php`
  (our 2026-12-31 cron jobs) added to the known cron list.
- First run 2026-12-07: 0 high, 0 medium, 6 low (report on the server). Expected on purpose: tabzero.georgialea.com has no
  index page (403), sites.appplanetusa.com root is 404, georgialea.com sits behind Cloudflare's bot challenge.

### Supabase fixes (2026-12-07)
- CourtWatch: trigger-only functions can no longer be called through the API; delete_my_account and track_case are
  signed-in only (the app needs them). Triggers checked: still fire.
- RadiusWatch: nearby_registrants and set_geom_from_latlng now have a fixed search_path.
- Left as is: spatial_ref_sys / st_estimatedextent / postgis in public (PostGIS, owned by Supabase).
- Leaked password protection: turned on by Joseph for TabZero on 2026-12-24 (Sign In / Providers → Email); advisor warning gone.
  The other projects have no password sign-in (code or token sign-in), so nothing to turn on there. Was: must be turned on by Joseph in each project's dashboard
  (Authentication → Attack Protection / Password security). There is no tool for it here.

### Supabase fixes, second org (2026-12-24, Joseph: "Yes lock them down")
- prayday, gaejs, TabZero: trigger-only functions (handle_new_user, wall_* , fill_firm_id, guard_profile_privileges,
  stamp_invoice_billed_as, stamp_accessibility) can no longer be called through the API (EXECUTE revoked from public, anon,
  authenticated). TabZero escalate_arrivals too (only the every-minute cron job runs it, as the owner). Checked: triggers still
  attached, cron still succeeds every minute.
- Fixed search_path (public, extensions): gaejs distance_m / billable_minutes / c_fmt_reminder, TabZero distance_m /
  est_road_miles / tonight_start, bondtracker format_ein. distance_m test call still returns the right value.
- The token "Claude security fix" was deleted by Joseph (2026-12-24). Left as is: token-based sign-in functions (callable on
  purpose; they check the token inside), anonymous-sign-in policies on TabZero (riders request rides without an account).

## Leftover copies (2026-12-07)
- `portal/creator-store.php.bak-20261207` was readable on appplanetusa.com (the old rule only blocked names *ending* in `.bak`).
  Moved to `site-backups/creator-store-2026-12-07-bak-found-in-portal.php`.
- Full scan of public_html (166 folders): `.htaccess.bk`, `.htaccess.nfd-backup`, `.htaccess_old` (already blocked, unused)
  moved to `site-backups/public_html-htaccess*-moved-2026-12-07.txt`. The 11 `error_log` files stay (server logs; the host
  blocks them: an existing one answers 403).
- New rule at the end of `public_html/.htaccess` and `public_html/appplanetusa/.htaccess` (Joseph: "Yes, add the rule"):
  `<FilesMatch "(?i)\.(bak|bk|old|orig|save|swp)[-_.][^/]*$"> Require all denied </FilesMatch>`, so dated copies such as
  `x.php.bak-20261207` or `x.html.old.1` are never served. Checked: no live file matched; all sites still 200; clipnow.vip covered.
  Backups: `site-backups/htaccess-{root,appplanetusa}-2026-12-07-before-bak-date-rule.txt`.
- Keep server backups in `site-backups/` (outside public_html), never next to the live file.
