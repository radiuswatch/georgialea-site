#!/usr/bin/env python3
"""Twice-weekly security check of every site and platform (Joseph, 2026-12-07: Monday and Thursday at midnight).

Read-only: it never changes, deletes or uploads a site file, a card or any data. It prints a plain-English report.
Run from the repo root:   python3 tools/security/check.py            (report to stdout)
                          python3 tools/security/check.py --json     (machine-readable)
Needs CPANEL_USER / CPANEL_TOKEN (cloud environment variables). The report never prints keys, tokens or secrets:
findings name the file or setting, not its value. Do not commit reports (this repo is public); they are kept on the
server in /home1/thrypjmy/security-watch/reports/.
"""
import base64, json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request

CP = "https://cpanel.clipnow.vip"
HOME = "/home1/thrypjmy"
SITES = ["georgialea.com", "appplanetusa.com", "clipnow.vip", "doglovers.space", "happycats.website",
         "ejspro.georgialea.com", "tabzero.georgialea.com", "sites.appplanetusa.com"]
# Sites whose bare home page is not a page on purpose (2026-12-07): tabzero has no index (the app is dispatch.html),
# sites.appplanetusa.com only serves partner sites under their own paths.
EXPECTED_HOME = {"tabzero.georgialea.com": 403, "sites.appplanetusa.com": 404}
MAIL_DOMAINS = ["georgialea.com", "appplanetusa.com", "clipnow.vip", "doglovers.space"]
# Paths that must never be readable from the web.
PROBES = ["/.git/HEAD", "/.env", "/config.json", "/error_log", "/.htaccess", "/phpinfo.php", "/info.php",
          "/wp-config.php", "/backup.zip", "/backup.sql", "/.DS_Store", "/composer.json", "/package.json",
          "/server-status", "/.user.ini", "/php.ini", "/portal-data/", "/clipnow-data/"]
# Cron jobs we put there ourselves (command text, partial match). Anything else is reported.
KNOWN_CRONS = ["mitchell/deadline-alerts.php", "admin/cron.php", "admin/views-cron.php", "portal/stripe-sync.php",
               "church-push-tick.sh", "portal/creator-poster.php", "portal/creator-replies.php", "security-watch",
               "studio/followup.php", "portal/design-alarm.php", "backup-jobs/nightly-backup.php", "studio/watch.php",
               "backup-jobs/nightly-cleanup.php",
               "studio/movie-preview.php", "studio/health.php"]  # both added 2026-12-31 (movie previews, daily tools check)
KNOWN_FTP = {"thrypjmy", "thrypjmy_logs", "ftp", "anonymous"}
# Private folders: must exist outside public_html.
PRIVATE = ["portal-data", "clipnow-data", "family-videos", "site-backups", "security-watch", "card-studio",
           "design-uploads"]
RISKY_NAME = re.compile(r"(\.(sql|bak|old|orig|swp|zip|tar|tgz|gz|7z|rar|pem|key|env|sqlite|db)$)|(^\.env)|"
                        r"(backup|dump|passwords?|secret|credentials?)", re.I)
SKIP_DIRS = {".tmb", ".well-known", "cgi-bin", "node_modules"}

findings = []   # (level, area, text)   level: HIGH / MEDIUM / LOW / OK
def add(level, area, text): findings.append((level, area, text))


def cp(path, params=None, api2=None, timeout=60):
    """cPanel UAPI (path like 'Ftp/list_ftp') or API2 (api2=(module, func))."""
    hdr = {"Authorization": f"cpanel {os.environ['CPANEL_USER']}:{os.environ['CPANEL_TOKEN']}", "Cookie": "humans_21909=1", "User-Agent": "curl/8.5.0"}   # the panel refuses Python's default identity (406)
    if api2:
        q = {"cpanel_jsonapi_apiversion": "2", "cpanel_jsonapi_module": api2[0], "cpanel_jsonapi_func": api2[1], **(params or {})}
        url = f"{CP}/json-api/cpanel?" + urllib.parse.urlencode(q)
    else:
        url = f"{CP}/execute/{path}" + ("?" + urllib.parse.urlencode(params) if params else "")
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=timeout) as r:
                d = json.load(r)
            return d["cpanelresult"]["data"] if api2 else d.get("data")
        except Exception:
            if i == 2: raise
            time.sleep(3 * (i + 1))


def ls(d):
    try: return cp("Fileman/list_files", {"dir": d, "show_hidden": 1}) or []
    except Exception: return None


def get_text(d, f):
    try: return (cp("Fileman/get_file_content", {"dir": d, "file": f}) or {}).get("content", "")
    except Exception: return ""


# The server's firewall answers 406 to short or bot-like identities, so look like a normal browser.
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None
opener = urllib.request.build_opener(NoRedirect)


def fetch(url, n=4096):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*", "Cookie": "humans_21909=1"})
    try:
        r = opener.open(req, timeout=20); return r.status, dict(r.headers), r.read(n)
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers or {}), (e.read(n) if e.fp else b"")
    except Exception as e:
        return None, {}, str(e).encode()


# ---------------------------------------------------------------- 1. websites from the outside
def check_sites():
    for s in SITES:
        st, h, _ = fetch(f"http://{s}/")
        loc = {k.lower(): v for k, v in h.items()}.get("location", "")
        if st is None: add("OK", s, "plain http:// not checkable from this session's network (https checked below)")
        elif st in (301, 302, 307, 308) and loc.startswith("https://"): pass
        elif st == 403 and "cloudflare" in str(h).lower(): pass
        else: add("MEDIUM", s, f"http:// does not redirect to https:// (status {st})")
        st, h, body = fetch(f"https://{s}/")
        if st is None: add("HIGH", s, "site did not answer on https"); continue
        if st == 403 and "cloudflare" in str(h).lower():
            add("OK", s, "behind Cloudflare's bot challenge: outside path checks are blocked by Cloudflare (good), headers checked on the challenge page")
        elif st >= 500: add("HIGH", s, f"home page returns server error {st}")
        elif st >= 400 and EXPECTED_HOME.get(s) != st: add("MEDIUM", s, f"home page returns {st}")
        hl = {k.lower(): v for k, v in h.items()}
        miss = [n for n, k in [("HSTS", "strict-transport-security"), ("X-Content-Type-Options", "x-content-type-options"),
                               ("X-Frame-Options/CSP frame-ancestors", "x-frame-options"), ("Referrer-Policy", "referrer-policy")]
                if k not in hl and not (k == "x-frame-options" and "frame-ancestors" in hl.get("content-security-policy", ""))]
        if miss: add("LOW", s, "missing security headers: " + ", ".join(miss))
        if re.search(r"PHP/\d", hl.get("x-powered-by", "")): add("LOW", s, "server announces its PHP version (X-Powered-By)")
        for p in PROBES:
            st, h, body = fetch(f"https://{s}{p}", 2048)
            if st == 200 and body and not re.search(rb"<html|<!doctype", body[:400], re.I):
                add("HIGH", s, f"{p} is readable from the web ({len(body)}+ bytes)")
            elif st == 200 and p.endswith("/") and b"Index of" in body:
                add("HIGH", s, f"{p} shows a folder listing")
        for p in ["/assets/", "/images/", "/uploads/", "/portal/"]:
            st, h, body = fetch(f"https://{s}{p}", 4096)
            if st == 200 and b"Index of /" in body: add("MEDIUM", s, f"{p} shows a folder listing (turn off Indexes)")


# ---------------------------------------------------------------- 2. server files
def check_files():
    pub = ls(HOME)
    names = {f["file"] for f in pub or []}
    for d in PRIVATE:
        if d not in names and d in ("portal-data", "clipnow-data", "security-watch"):
            add("MEDIUM", "server", f"private folder {d} not found outside public_html")
    # Walk public_html (names only) for files that should not be on a public web server.
    todo, seen, risky, big_logs, dirs = [HOME + "/public_html"], 0, [], [], 0
    while todo and dirs < 900:
        d = todo.pop(); items = ls(d); dirs += 1
        if items is None: continue
        for f in items:
            p = f"{d}/{f['file']}"; rel = p.replace(HOME + "/public_html/", "")
            if f["type"] == "dir":
                if f["file"] not in SKIP_DIRS: todo.append(p)
                continue
            seen += 1
            if f["file"] == "error_log":
                if int(f.get("size", 0)) > 5_000_000: big_logs.append(f"{rel} ({int(f['size'])//1_000_000} MB)")
                continue
            if f["file"].startswith(".htaccess") and f["file"] != ".htaccess":   # Apache never serves .ht* files
                add("LOW", "server", f"old server-config copy {rel} (not readable from the web; can be tidied up)"); continue
            if RISKY_NAME.search(f["file"]) and not f["file"].endswith((".js", ".css", ".png", ".jpg", ".svg", ".webp", ".mp4")):
                risky.append(rel)
            if f["file"].endswith((".php", ".phtml", ".phar")) and re.search(r"/(uploads?|images|img|media|files)/", "/" + rel):
                add("HIGH", "server", f"PHP file inside an upload/image folder: {rel}")
    if risky: add("MEDIUM", "server", f"{len(risky)} file(s) in public_html with backup/secret-like names: " + "; ".join(risky[:25]) + (" ..." if len(risky) > 25 else ""))
    if big_logs: add("LOW", "server", "large PHP error logs (look for repeated errors or attacks): " + "; ".join(big_logs[:10]))
    add("OK", "server", f"looked at {seen} files in {dirs} folders under public_html")
    if dirs >= 900: add("LOW", "server", "folder walk stopped at 900 folders; rest not checked")


# ---------------------------------------------------------------- 3. the nightly file-change alarm
def check_integrity():
    log = get_text(HOME + "/security-watch", "run.log")
    lines = [l for l in log.splitlines() if re.match(r"\d{4}-\d\d-\d\dT", l)]
    if not lines: add("HIGH", "file alarm", "no runs found in security-watch/run.log"); return
    last = lines[-1]
    ts = time.mktime(time.strptime(last[:19], "%Y-%m-%dT%H:%M:%S"))
    if time.time() - ts > 2.2 * 86400: add("HIGH", "file alarm", f"last nightly run is old: {last[:25]}")
    bad = [l for l in lines[-4:] if not re.search(r"\b0 look dangerous", l)]
    if bad: add("HIGH", "file alarm", "recent nightly runs flagged dangerous files: " + " | ".join(bad))
    tail = log.split(lines[-1], 1)[-1]
    if "!!" in tail: add("HIGH", "file alarm", "last run has lines marked !! (see security-watch/run.log)")
    add("OK", "file alarm", "last run: " + last[:120])


# ---------------------------------------------------------------- 4. hosting account settings
def check_account():
    try:
        crons = cp(None, api2=("Cron", "listcron"))
        for c in crons:
            if "command" not in c: continue
            cmd = c["command"]
            if not any(k in cmd for k in KNOWN_CRONS): add("HIGH", "cron", f"unknown cron job: {cmd[:60]}...")
            if re.search(r"[?&](secret|key|token|pass)\w*=", cmd, re.I):
                add("LOW", "cron", "a cron job passes a secret in a web address (it lands in access logs): "
                    + re.sub(r"=([^&\s\"']+)", "=<hidden>", cmd.split("?")[0][-60:]))
    except Exception as e: add("MEDIUM", "cron", f"could not read cron jobs ({type(e).__name__})")
    try:
        for a in cp("Ftp/list_ftp") or []:
            if a["user"] not in KNOWN_FTP: add("HIGH", "ftp", f"unknown FTP account: {a['user']} ({a.get('homedir')})")
        if any(a["type"] == "anonymous" for a in cp("Ftp/list_ftp") or []):
            pf = ls(HOME + "/public_ftp") or []
            if [f for f in pf if f["file"] not in (".", "..", "incoming", ".ftpquota")]: add("MEDIUM", "ftp", "public_ftp (anonymous FTP) has files in it")
    except Exception as e: add("MEDIUM", "ftp", f"could not read FTP accounts ({type(e).__name__})")
    try:
        for h in cp("SSL/installed_hosts") or []:
            exp = h["certificate"].get("not_after"); days = (int(exp) - time.time()) / 86400 if exp else None
            dom = ", ".join(h["domains"][:2])
            if days is None: continue
            if days < 7: add("HIGH", "ssl", f"certificate for {dom} expires in {days:.0f} days")
            elif days < 20: add("MEDIUM", "ssl", f"certificate for {dom} expires in {days:.0f} days (AutoSSL should renew it)")
    except Exception as e: add("MEDIUM", "ssl", f"could not read certificates ({type(e).__name__})")


# ---------------------------------------------------------------- 5. email spoofing protection (SPF / DKIM / DMARC)
def check_mail():
    for z in MAIL_DOMAINS:
        try: recs = cp("DNS/parse_zone", {"zone": z}) or []
        except Exception: add("MEDIUM", "email", f"{z}: could not read DNS"); continue
        txt = {}
        for r in recs:
            if r.get("record_type") == "TXT":
                name = base64.b64decode(r["dname_b64"]).decode().rstrip(".")
                txt.setdefault(name.split(".")[0] if name != z else "@", []).append("".join(base64.b64decode(x).decode() for x in r["data_b64"]))
        spf = [t for t in txt.get("@", []) + txt.get(z.split(".")[0], []) if t.startswith("v=spf1")]
        dmarc = [t for t in txt.get("_dmarc", []) if t.startswith("v=DMARC1")]
        if not spf: add("MEDIUM", "email", f"{z}: no SPF record")
        elif spf[0].endswith("+all"): add("HIGH", "email", f"{z}: SPF allows anyone (+all)")
        if not any(k.endswith("_domainkey") for k in txt) and "default" not in txt: add("MEDIUM", "email", f"{z}: no DKIM key found")
        if not dmarc: add("MEDIUM", "email", f"{z}: no DMARC record")
        elif re.search(r"p=none", dmarc[0]): add("LOW", "email", f"{z}: DMARC is p=none (spoofed mail is not blocked; p=quarantine needs Joseph's OK)")


# ---------------------------------------------------------------- 6. this public repo
SECRET_RX = re.compile(r"(sk_live_[0-9A-Za-z]{10,}|rk_live_[0-9A-Za-z]{10,}|whsec_[0-9A-Za-z]{10,}|AKIA[0-9A-Z]{16}|"
                       r"AIza[0-9A-Za-z_\-]{35}|ghp_[0-9A-Za-z]{30,}|github_pat_[0-9A-Za-z_]{30,}|xox[abp]-[0-9A-Za-z\-]{10,}|"
                       r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----|sk-ant-[0-9A-Za-z\-_]{20,}|sk-[A-Za-z0-9]{32,})")
def check_repo():
    root = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
    files = subprocess.run(["git", "-C", root, "ls-files"], capture_output=True, text=True).stdout.split("\n")
    hits = []
    for f in files:
        p = os.path.join(root, f)
        if not f or not os.path.isfile(p) or os.path.getsize(p) > 3_000_000: continue
        try: s = open(p, encoding="utf-8", errors="ignore").read()
        except Exception: continue
        if SECRET_RX.search(s): hits.append(f)
        if re.search(r"(^|/)(\.env|config\.json|upload-post\.json|cj-key\.txt|links\.json|notify\.txt)$", f): hits.append(f + " (private file name)")
    if hits: add("HIGH", "repo", "possible secrets in tracked files: " + "; ".join(sorted(set(hits))[:20]))
    else: add("OK", "repo", f"no key patterns in {len(files)} tracked files")
    r = subprocess.run(["gh", "api", "repos/{owner}/{repo}"], capture_output=True, text=True, cwd=root)
    try:
        sa = json.loads(r.stdout).get("security_and_analysis") or {}
        for k in ("secret_scanning", "secret_scanning_push_protection"):
            if (sa.get(k) or {}).get("status") == "disabled": add("HIGH", "github", f"{k.replace('_', ' ')} is OFF")
        a = subprocess.run(["gh", "api", "repos/{owner}/{repo}/secret-scanning/alerts?state=open"], capture_output=True, text=True, cwd=root)
        n = len(json.loads(a.stdout)) if a.returncode == 0 and a.stdout.startswith("[") else None
        if n: add("HIGH", "github", f"{n} open secret-scanning alert(s) on GitHub")
    except Exception: add("LOW", "github", "could not read GitHub security settings")


def main():
    t0 = time.time()
    for fn in (check_sites, check_files, check_integrity, check_account, check_mail, check_repo):
        try: fn()
        except Exception as e: add("MEDIUM", fn.__name__, f"check could not finish ({type(e).__name__}: {str(e)[:80]})")
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2, "OK": 3}
    findings.sort(key=lambda x: order[x[0]])
    if "--json" in sys.argv: print(json.dumps([dict(level=a, area=b, text=c) for a, b, c in findings], indent=1)); return
    cnt = {k: sum(1 for f in findings if f[0] == k) for k in order}
    print(f"Security check {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}: {cnt['HIGH']} high, {cnt['MEDIUM']} medium, "
          f"{cnt['LOW']} low ({time.time() - t0:.0f} s)")
    for lv, area, text in findings: print(f"[{lv}] {area}: {text}")

if __name__ == "__main__": main()
