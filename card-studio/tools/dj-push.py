#!/usr/bin/env python3
"""Send a design we finished by hand back to Admin -> Designs for Joseph's Approve.

  python3 -I tools/dj-push.py <job id> --summary "What changed" [--preview https://x.pages.dev/] file1.png file2.pdf ...

Uploads the files and a meta.json to /home1/thrypjmy/portal-data/design-inbox/<job id>/<stamp>/ (above the web root).
The portal imports it on the next Admin page view (or the cron): it becomes the job's next draft, marked
"finished with Claude", and waits for Joseph's Approve. Nothing is published or emailed to the customer.
Optional --check "Rule:pass" (repeatable) adds Rules Checker lines; "Rule:fail" marks a known gap.
Needs CPANEL_USER / CPANEL_TOKEN (clipnow.vip environment).
"""
import argparse, json, os, re, subprocess, sys, tempfile, time

CP = "https://cpanel.clipnow.vip"
INBOX = "/home1/thrypjmy/portal-data/design-inbox"
OK_EXT = {"png", "jpg", "jpeg", "webp", "gif", "pdf", "mp4", "html", "zip", "vcf", "txt", "md", "svg"}


def curl(args):
    auth = f"Authorization: cpanel {os.environ['CPANEL_USER']}:{os.environ['CPANEL_TOKEN']}"
    return subprocess.run(["curl", "-sS", "-b", "humans_21909=1", "-m", "180", "-H", auth] + args, capture_output=True, text=True).stdout


def mkdir(parent, name):
    curl([f"{CP}/json-api/cpanel?cpanel_jsonapi_apiversion=2&cpanel_jsonapi_module=Fileman&cpanel_jsonapi_func=mkdir&path={parent}&name={name}"])


def upload(folder, path):
    for i in range(3):
        out = curl(["-F", f"dir={folder}", "-F", "overwrite=1", "-F", f"file-1=@{path}", f"{CP}/execute/Fileman/upload_files"])
        if '"succeeded":1' in out:
            return
        time.sleep(4 * (i + 1))
    sys.exit(f"upload failed: {path}: {out[:200]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job")
    ap.add_argument("--summary", required=True, help="a few lines for Joseph: what was finished or changed")
    ap.add_argument("--preview", default="", help="preview link (https://...), e.g. an unlisted pages.dev deploy")
    ap.add_argument("--check", action="append", default=[], help='"Rule text:pass" or "Rule text:fail"')
    ap.add_argument("--by", choices=["manual", "agent"], default="manual", help="agent = sent by tools/dj-runner.py")
    ap.add_argument("--cost", type=float, default=0.0, help="AI cost of this draft in US$ (agent drafts)")
    ap.add_argument("files", nargs="+")
    a = ap.parse_args()
    if not re.fullmatch(r"[a-f0-9]{10}", a.job):
        sys.exit("job id must be the 10-character id from Admin -> Designs")
    if a.preview and not a.preview.startswith("https://"):
        sys.exit("--preview must start with https://")
    for f in a.files:
        ext = f.rsplit(".", 1)[-1].lower()
        if not os.path.isfile(f) or ext not in OK_EXT:
            sys.exit(f"not a file we can send: {f}")
        if os.path.getsize(f) > 2_000_000:
            sys.exit(f"{f} is over 2 MB (cPanel uploads break above ~2.5 MB): shrink it or send a preview link instead")
    checker = []
    for c in a.check:
        rule, _, res = c.rpartition(":")
        checker.append({"rule": rule.strip() or c, "pass": res.strip().lower() != "fail"})
    stamp = time.strftime("%Y%m%d-%H%M%S")
    mkdir("/home1/thrypjmy/portal-data", "design-inbox")
    mkdir(INBOX, a.job)
    mkdir(f"{INBOX}/{a.job}", stamp)
    dest = f"{INBOX}/{a.job}/{stamp}"
    for f in a.files:
        upload(dest, f)
    with tempfile.TemporaryDirectory() as t:   # meta.json goes last: the portal imports only complete folders
        mp = os.path.join(t, "meta.json")
        with open(mp, "w") as fh:
            json.dump({"summary": a.summary, "preview": a.preview, "checker": checker, "by": a.by, "cost": a.cost}, fh)
        upload(dest, mp)
    print(f"Sent {len(a.files)} file(s) for job {a.job}. It shows in Admin -> Designs for Joseph's Approve "
          "(next Admin page view or cron run).")


if __name__ == "__main__":
    main()
