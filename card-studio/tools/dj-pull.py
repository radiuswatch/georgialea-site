#!/usr/bin/env python3
"""Pull a design job Joseph took over (Admin -> Designs -> Take Over) so we can finish it together.

  python3 -I tools/dj-pull.py <job id>

Saves to card-studio/jobs/<job id>/: job.json (order answers, notes, history), uploads/ (what the customer sent)
and draft-v<n>/ (the agent's latest draft, if any). Then finish the design with the PLAYBOOK rules and send it
back with tools/dj-push.py; it returns to Admin -> Designs for Joseph's Approve.
Uses the private token in portal-data/dj-export-token.txt (read through cPanel, never saved here).
Needs CPANEL_USER / CPANEL_TOKEN (clipnow.vip environment).
"""
import json, os, re, subprocess, sys, urllib.parse

CP = "https://cpanel.clipnow.vip"
SITE = "https://appplanetusa.com/portal/design-export.php"
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "jobs")


def run(args):
    return subprocess.run(["curl", "-sS", "-b", "humans_21909=1", "-m", "120"] + args, capture_output=True)


def token():
    auth = f"Authorization: cpanel {os.environ['CPANEL_USER']}:{os.environ['CPANEL_TOKEN']}"
    out = run(["-H", auth, f"{CP}/execute/Fileman/get_file_content?dir=/home1/thrypjmy/portal-data&file=dj-export-token.txt"]).stdout
    t = ((json.loads(out or b"{}").get("data") or {}).get("content") or "").strip()
    if not re.fullmatch(r"[a-f0-9]{40}", t):
        sys.exit("No export token yet: open Admin once (or wait for the cron), then try again.")
    return t


def get(tok, query, dest=None):
    args = ["-H", f"X-DJ-Token: {tok}", "-f", f"{SITE}?{urllib.parse.urlencode(query)}"]
    if dest:
        args = ["-o", dest] + args
    r = run(args)
    if r.returncode:
        sys.exit(f"download failed ({query}): {r.stderr.decode()[:200]}")
    return r.stdout


def main():
    if len(sys.argv) != 2 or not re.fullmatch(r"[a-f0-9]{10}", sys.argv[1]):
        sys.exit(__doc__)
    jid = sys.argv[1]
    tok = token()
    job = json.loads(get(tok, {"job": jid}))
    d = os.path.join(ROOT, jid)
    os.makedirs(os.path.join(d, "uploads"), exist_ok=True)
    with open(os.path.join(d, "job.json"), "w") as f:
        json.dump(job, f, indent=1, ensure_ascii=False)
    for i, name in enumerate(job.get("upload_names", [])):
        get(tok, {"job": jid, "u": i}, os.path.join(d, "uploads", re.sub(r"[^A-Za-z0-9._-]", "_", name)))
    if job.get("drafts"):
        last = job["drafts"][-1]
        vd = os.path.join(d, f"draft-v{last['v']}")
        os.makedirs(vd, exist_ok=True)
        for name in last.get("files", []):
            get(tok, {"job": jid, "v": last["v"], "f": name}, os.path.join(vd, os.path.basename(name)))
    print(f"Pulled {job['service']} job {jid}: {job.get('title')} (order {job.get('ref')}), status {job.get('status')}")
    print(f"  into {d}")
    for k, v in job.get("inputs", {}).items():
        print(f"  {k}: {v}")
    for n in job.get("notes", []):
        print(f"  Joseph's note (v{n.get('v')}): {n.get('note')}")
    if job.get("partner"):
        print("  PARTNER ORDER: show only the partner's brand, never App Planet USA.")
    if job.get("no_showcase"):
        print("  DO NOT LIST: never in the gallery, card strip or marketing.")


if __name__ == "__main__":
    main()
