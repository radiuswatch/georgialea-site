#!/bin/bash
# Run a one-off PHP snippet on the server and remove it right after (the house "ck" pattern).
#   ck.sh <server dir> <php body file>     (body = PHP code without "<?php"; it runs after the token check)
# The script is saved as ck-mk-<random>.php, called once with a random token, then overwritten with a 404 stub.
set -e
R=$(cd "$(dirname "$0")/../.." && pwd); source "$R/tools/cpanel/cpanel.sh" >/dev/null
DIR=$1; BODY=$2; W=$(mktemp -d); T=$(python3 -c "import secrets;print(secrets.token_hex(16))")
N=ck-mk-$(python3 -c "import secrets;print(secrets.token_hex(5))").php
{ echo "<?php"; echo "if ((\$_GET['t'] ?? '') !== '$T') { http_response_code(404); exit; }"; echo "header('Content-Type: text/plain'); set_time_limit(900);"; cat "$BODY"; } > "$W/$N"
cd "$W"; cp_save "$DIR" "$N" "$N" >/dev/null
case "$DIR" in */appplanetusa/portal) URL=https://appplanetusa.com/portal;; */doglovers-space/movie) URL=https://doglovers.space/movie;; */appplanetusa/studio) URL=https://sparkstudiosai.com;; *) echo "unknown dir"; exit 1;; esac
curl -s -m 900 -b humans_21909=1 -A "Mozilla/5.0 (iPhone)" "$URL/$N?t=$T"
echo '<?php http_response_code(404);' > "$N"; cp_save "$DIR" "$N" "$N" >/dev/null
[ "$(curl -s -b humans_21909=1 -A 'Mozilla/5.0 (iPhone)' -o /dev/null -w '%{http_code}' "$URL/$N?t=$T")" = 404 ] || echo "WARNING: $N not neutralized"
rm -rf "$W"
