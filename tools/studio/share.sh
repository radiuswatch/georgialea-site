#!/usr/bin/env bash
# Short-lived links for photos the studio must read (the studio's tools take a public https photo link).
# Used by the tour builder and the personalized coloring book run (Joseph, 2026-12-24: "everything we have to come from the studio").
#   bash tools/studio/share.sh up FILE...   -> makes a random folder, uploads, prints "KEY" then one https link per file
#   bash tools/studio/share.sh rm KEY       -> deletes that folder and everything in it (run it as soon as the creations start)
# The folder name is 24 random hex characters, it is not listed anywhere, and search engines are told not to index it.
# Customer photos stay there only while the studio fetches them (a few minutes), then they are deleted.
set -euo pipefail
cd "$(dirname "$0")/../.."
source tools/cpanel/cpanel.sh >/dev/null
BASE=/home1/thrypjmy/public_html/appplanetusa/st-tmp
case "${1:-}" in
  up) shift; KEY=$(openssl rand -hex 12)
      cp_mkdir /home1/thrypjmy/public_html/appplanetusa st-tmp >/dev/null 2>&1 || true
      cp_mkdir "$BASE" "$KEY" >/dev/null
      T=$(mktemp); printf 'Header set X-Robots-Tag "noindex, nofollow"\nOptions -Indexes\n' > "$T"; cp_save "$BASE/$KEY" .htaccess "$T" >/dev/null; rm -f "$T"
      UPDIR="$BASE/$KEY" NODE_USE_ENV_PROXY=1 NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt node tools/cpanel/upload.mjs "$@" >/dev/null
      echo "$KEY"; for f in "$@"; do echo "https://appplanetusa.com/st-tmp/$KEY/$(basename "$f")"; done ;;
  rm) KEY="${2:?key}"; [[ "$KEY" =~ ^[0-9a-f]{24}$ ]] || { echo "bad key"; exit 1; }
      B=$(mktemp); printf '$d = "%s/%s"; foreach (glob("$d/{,.}[!.]*", GLOB_BRACE) as $f) @unlink($f); @rmdir($d); echo is_dir($d) ? "still there\\n" : "deleted\\n";\n' "$BASE" "$KEY" > "$B"
      bash tools/marketing/ck.sh /home1/thrypjmy/public_html/appplanetusa/studio "$B" | tail -1; rm -f "$B" ;;
  *) echo "usage: share.sh up FILE... | rm KEY"; exit 1 ;;
esac
