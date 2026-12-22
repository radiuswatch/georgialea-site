#!/usr/bin/env python3
"""Download the card designer's private files from the App Planet server (this repo is public).

  python3 -I tools/fetch-private.py

Gets portal-data/card-studio-private.tar.gz through portal/design-export.php (same private token as dj-pull.py,
read through cPanel) and unpacks it here: PLAYBOOK.md, private.json (example list), art-templates/ and
cards/pages-dev/ (our finished cards the agent learns from). All of these are git-ignored.
Needs CPANEL_USER / CPANEL_TOKEN (clipnow.vip environment).
"""
import importlib.util, os, sys, tarfile, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("djpull", os.path.join(ROOT, "tools", "dj-pull.py"))
djpull = importlib.util.module_from_spec(spec); spec.loader.exec_module(djpull)

with tempfile.TemporaryDirectory() as tmp:
    dest = os.path.join(tmp, "private.tar.gz")
    djpull.get(djpull.token(), {"kit": "private"}, dest)
    with tarfile.open(dest) as t:
        names = t.getnames()
        if any(n.startswith("/") or ".." in n.split("/") for n in names):
            sys.exit("unsafe path in the private bundle")
        t.extractall(ROOT, filter="data")
print(f"Private card files ready ({len(names)} entries): PLAYBOOK.md, private.json, art-templates/, cards/pages-dev/")
