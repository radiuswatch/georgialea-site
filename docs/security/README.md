# Security

- `BUILD-CHECKLIST.md`: what every build must cover (standing rule 26).
- Alerts: sites write attack signs with `sec_event()` (`tools/security/sec_event.php`, server copy in
  `/home1/thrypjmy/security/`, log `events.log` there, mode 600). `studio/sec-watch.php` runs every hour from `studio/watch.php`,
  reads the visitor logs (`/home1/thrypjmy/access-logs`) and the event log, and emails the owner at once about: a private file
  that really downloads (re-checked live), 30+ refused sign-in/admin requests from one address, 300+ attack requests from one
  address, 3+ wrong admin keys/codes, and any "high" event (repeat free trial, self-referral, forged payment notice). Blocked
  bot scans are one line in the daily tools check (`studio/health.php`).
- Wired so far: Spark Studios (rate limits, admin codes), movie (producer key, free preview form), ClipNow (rate limits,
  admin codes, repeat trials, same-card commissions). New builds add their own `sec_event` calls (checklist item 21).
- Review of 2026-12-31 (20 attacks): fixes in the commits of that day; backups of the replaced live files in
  `/home1/thrypjmy/site-backups/health-20261231/`.
- DNS check of 2026-12-31: all DNS is at Bluehost (ns1/ns2.bluehost.com; Cloudflare holds no zones). No forgotten subdomains: every
  name points at our server (50.6.108.209) or at mail services in use (Brevo DKIM, Resend send/rsend for ClipNow, Titan mail for
  georgialea.com). Found: mlslisting.store answers with Bluehost's 204.11.56.246 "Page cannot be displayed" instead of our server
  (registration issue at Bluehost, Joseph to check). The daily tools check (studio/health.php section 10) now checks every site name
  and outside record; add new names to its lists.

### Blocked addresses
- 2027-01-01: 35.220.229.97 (Google Cloud scanner; 556 requests to sparkstudiosai.com on 2026-12-31 hunting for .env and .git
  files, all refused). Joseph: "Yes block it". Blocked with cPanel IP Blocker (UAPI `BlockIP/add_ip`), which writes
  `deny from` into public_html/.htaccess, so it covers every site on the account. Undo: `BlockIP/remove_ip?ip=...`.
- 2027-01-01: 35.205.8.35 (Google Cloud scanner; 1,345 requests to clipnow.vip on 2027-01-01 around 1 am, all refused; the only
  normal answers were the public home page and two public scripts). Blocked the same way.
