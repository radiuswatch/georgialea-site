#!/bin/bash
# Download the newest nightly backup zip from the server and check it opens.
#   tools/backups/fetch-latest.sh <local folder>   -> prints: <path> <sha256> <size bytes>
set -e
R=$(cd "$(dirname "$0")/../.." && pwd); OUT=${1:?folder}; mkdir -p "$OUT"
B=$(mktemp); cat > "$B" <<'PHP'
$all = glob('/home1/thrypjmy/site-backups/nightly/backup-*.zip') ?: []; sort($all); $f = end($all);
if (!$f) { http_response_code(500); exit; }
header('Content-Type: application/octet-stream'); header('X-Backup-Name: ' . basename($f)); readfile($f);
PHP
TMP="$OUT/latest.part"
bash "$R/tools/marketing/ck.sh" /home1/thrypjmy/public_html/appplanetusa/studio "$B" > "$TMP"; rm -f "$B"
python3 - "$TMP" <<'PY'
import sys, zipfile
z = zipfile.ZipFile(sys.argv[1]); bad = z.testzip()
assert bad is None, f"damaged file in backup: {bad}"
assert 'studio-data/ledger.jsonl' in z.namelist(), "studio records missing"
PY
NAME=$(python3 -c "import zipfile,sys,re;c=zipfile.ZipFile(sys.argv[1]).comment.decode();print('backup-'+re.search(r'\d{4}-\d\d-\d\d',c).group(0)+'.zip')" "$TMP")
mv "$TMP" "$OUT/$NAME"
echo "$OUT/$NAME $(sha256sum "$OUT/$NAME" | cut -c1-64) $(stat -c %s "$OUT/$NAME")"
