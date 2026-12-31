#!/usr/bin/env bash
# Movie preview helper for the automatic run (docs: movie/RUNBOOK.md). The movie admin key never leaves the server:
# every step that needs it runs there (tools/marketing/ck.sh), so this container never reads movie-orders/admin.key.
#   auto.sh pending              orders that are waiting for their free preview (no emails shown)
#   auto.sh paid                 paid orders waiting for their full movie (make_movie.py; no emails shown)
#   auto.sh mark-paid KEY NOTE   after a Shopify order with "Movie order: KEY" is found paid: status paid (no email)
#   auto.sh hero KEY             put the child's photo in the Brand Vault as "Movie hero <first 5 of KEY>" (prints its picture)
#   auto.sh unhero KEY           take that photo out of the Brand Vault again (run it as soon as the previews are made)
#   auto.sh review KEY REAL.mp4 CARTOON.mp4
#                                put both clips on a private App Planet page for Joseph (noindex, random address) and
#                                keep a server copy for posting; prints the page link
#   auto.sh post KEY [nomail]    ONLY after Joseph says OK: post the Real preview (no email), then the Cartoon preview
#                                (emails the customer unless "nomail"); deletes the review page and the server copies
set -euo pipefail
cd "$(dirname "$0")/../.."
source tools/cpanel/cpanel.sh >/dev/null
STUDIO=/home1/thrypjmy/public_html/appplanetusa/studio
TMP=/home1/thrypjmy/studio-data/tmp
CONCEPTS=/home1/thrypjmy/public_html/appplanetusa/concepts
OWNER=loTjysFyvVtY
run() { local B; B=$(mktemp); cat > "$B"; bash tools/marketing/ck.sh "$STUDIO" "$B"; rm -f "$B"; }
key_ok() { [[ "${1:-}" =~ ^[A-Za-z0-9]{10,40}$ ]] || { echo "bad order key"; exit 1; }; }
up() { UPDIR="$1" NODE_USE_ENV_PROXY=1 NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt node tools/cpanel/upload.mjs "${@:2}" >/dev/null; }
case "${1:-}" in
  pending) run <<'EOF'
$n = 0;
foreach (glob('/home1/thrypjmy/movie-orders/orders/*/order.json') ?: [] as $f) {
  $o = json_decode((string)file_get_contents($f), true) ?: []; $d = dirname($f);
  if (($o['status'] ?? '') !== 'new' || glob("$d/preview*.*")) continue;
  if (preg_match('/^MOVIETEST/i', (string)($o['code'] ?? ''))) continue;
  $n++; $age = (int)round((time() - strtotime((string)($o['created'] ?? 'now'))) / 60);
  $rv = is_file('/home1/thrypjmy/studio-data/tmp/mv_' . basename($d) . '_page.txt') ? ' | review waiting for Joseph' : '';
  $ma = json_decode((string)@file_get_contents('/home1/thrypjmy/studio-data/tmp/mvauto_' . basename($d) . '.json'), true) ?: [];
  if (($ma['stage'] ?? '') === 'declined') $rv = ' | Joseph declined the preview: leave it';
  elseif ($rv === '' && $ma && ($ma['stage'] ?? '') !== 'failed') $rv = ' | being made automatically (' . ($ma['stage'] ?? '?') . ')';
  if ($ma && ($ma['stage'] ?? '') === 'failed') $rv .= ' | automatic preview stopped: ' . ($ma['error'] ?? '?');
  echo basename($d), ' | ', $o['adventure'] ?? '?', ' | hero ', $o['child']['hero'] ?? '?', ' | photo ', is_file("$d/photo.jpg") ? 'yes' : 'NO', ($o['more_kids'] ?? []) ? ' | CHILDREN ' . (1 + count($o['more_kids'])) : '', " | waiting {$age} min$rv\n";
}
echo $n ? '' : "No movie orders waiting.\n";
EOF
  ;;
  paid) run <<'EOF'
// Stripe (2026-12-29): first turn paid any order whose parent paid on Stripe but closed the page before coming back.
require_once '/home1/thrypjmy/public_html/doglovers-space/movie/lib.php';
if (stripe_key() !== '' && ($s = stripe_sweep())) echo "Stripe: $s order(s) turned paid\n";
$n = 0;
foreach (glob('/home1/thrypjmy/movie-orders/orders/*/order.json') ?: [] as $f) {
  $o = json_decode((string)file_get_contents($f), true) ?: []; $d = dirname($f);
  if (!in_array($o['status'] ?? '', ['paid', 'in_production'], true) || glob("$d/movie.*")) continue;
  if (preg_match('/^MOVIETEST/i', (string)($o['code'] ?? ''))) continue;
  $n++; $paid = ''; foreach (array_reverse($o['history'] ?? []) as $h) if (($h['status'] ?? '') === 'paid') { $paid = $h['at']; break; }
  $age = $paid ? (int)round((time() - strtotime($paid)) / 3600) : -1;
  echo basename($d), ' | ', $o['adventure'] ?? '?', ' | ', $o['style'] ?? '?', ' | ', $o['status'], ' | photo ', is_file("$d/photo.jpg") ? 'yes' : 'NO',
    $age >= 0 ? " | paid {$age} h ago" : '', "\n";
}
echo $n ? '' : "No paid movies waiting.\n";
EOF
  ;;
  mark-paid) key_ok "${2:-}"; K=$2; NOTE=$(printf '%s' "${3:-Shopify order}" | tr -cd 'A-Za-z0-9 #._-' | cut -c1-80); run <<EOF
\$admin = trim((string)@file_get_contents('/home1/thrypjmy/movie-orders/admin.key'));
\$o = json_decode((string)@file_get_contents('/home1/thrypjmy/movie-orders/orders/$K/order.json'), true) ?: [];
if (!\$o) { echo "no such order\n"; return; }
if (in_array(\$o['status'] ?? '', ['paid', 'in_production', 'awaiting_approval', 'delivered'], true)) { echo "already ", \$o['status'], "\n"; return; }
\$ch = curl_init('https://doglovers.space/movie/admin/api.php'); curl_setopt_array(\$ch, [CURLOPT_POST => true, CURLOPT_RETURNTRANSFER => true,
  CURLOPT_HTTPHEADER => ['X-Admin-Key: ' . \$admin], CURLOPT_COOKIE => 'humans_21909=1',
  CURLOPT_POSTFIELDS => ['a' => 'status', 'k' => '$K', 'status' => 'paid', 'note' => 'paid: $NOTE']]);
\$r = (string)curl_exec(\$ch); echo 'HTTP ', curl_getinfo(\$ch, CURLINFO_HTTP_CODE), ' ', substr(\$r, 0, 120), "\n";
EOF
  ;;
  hero) key_ok "${2:-}"; K=$2; run <<EOF
require_once __DIR__ . '/lib.php'; require_once __DIR__ . '/movie-kids.php';
\$dir = '/home1/thrypjmy/movie-orders/orders/$K'; if (!is_file("\$dir/photo.jpg")) { echo "no photo\n"; return; }
\$name = 'Movie hero ' . substr('$K', 0, 5);
foreach (st_user('$OWNER')['chars'] ?? [] as \$c) if (\$c['name'] === \$name) { echo "already in vault: ", ST_SITE, '/m/', \$c['file'], "\n"; return; }
\$t = ST_DATA . '/tmp/mvhero_' . bin2hex(random_bytes(4)) . '.jpg'; @mkdir(dirname(\$t), 0700, true);
\$nk = mvk_sheet(\$dir, \$t); echo "children in the hero picture: \$nk (left to right in order)\n";   // 2-3 children: photos side by side
\$r = st_char_add('$OWNER', \$name, \$t, 'jpg', 'char'); @unlink(\$t);
if (empty(\$r['ok'])) { echo 'failed: ', \$r['error'] ?? '?', "\n"; return; }
foreach (st_user('$OWNER')['chars'] ?? [] as \$c) if (\$c['name'] === \$name) echo "added \$name: ", ST_SITE, '/m/', \$c['file'], "\n";
EOF
  ;;
  unhero) key_ok "${2:-}"; K=$2; run <<EOF
require_once __DIR__ . '/lib.php';
\$name = 'Movie hero ' . substr('$K', 0, 5); \$gone = 0;
st_locked('credits', function () use (\$name, &\$gone) { \$x = st_user('$OWNER');
  foreach (\$x['chars'] ?? [] as \$c) if (\$c['name'] === \$name) { @unlink(ST_PUB . '/' . basename(\$c['file'])); \$gone++; }
  \$x['chars'] = array_values(array_filter(\$x['chars'] ?? [], fn(\$c) => \$c['name'] !== \$name)); st_save_user(\$x); });
echo \$gone ? "removed \$name from the vault\n" : "\$name was not in the vault\n";
EOF
  ;;
  review) key_ok "${2:-}"; K=$2; R=${3:?real.mp4}; C=${4:?cartoon.mp4}
    W=$(mktemp -d); cp "$R" "$W/mv_${K}_real.mp4"; cp "$C" "$W/mv_${K}_cartoon.mp4"
    up "$TMP" "$W/mv_${K}_real.mp4" "$W/mv_${K}_cartoon.mp4"
    P=movie-review-$(openssl rand -hex 6); cp_mkdir "$CONCEPTS" "$P" >/dev/null
    cp "$R" "$W/real.mp4"; cp "$C" "$W/cartoon.mp4"
    printf 'Header set X-Robots-Tag "noindex, nofollow"\nOptions -Indexes\n' > "$W/.htaccess"
    cat > "$W/index.html" <<'HTML'
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Movie preview for review</title>
<style>body{font-family:-apple-system,system-ui,sans-serif;background:#111;color:#fff;margin:0;padding:16px;text-align:center}
h1{font-size:20px}.row{display:flex;flex-wrap:wrap;gap:16px;justify-content:center}figure{margin:0;max-width:340px;width:100%}
video{width:100%;border-radius:14px;background:#000}figcaption{margin:8px 0 18px;font-weight:600}</style></head><body>
<h1>Free preview, waiting for your OK</h1><p>Nothing has been sent to the customer yet.</p>
<div class="row"><figure><video src="real.mp4" controls playsinline preload="metadata"></video><figcaption>Real movie</figcaption></figure>
<figure><video src="cartoon.mp4" controls playsinline preload="metadata"></video><figcaption>Cartoon</figcaption></figure></div>
</body></html>
HTML
    cp_save "$CONCEPTS/$P" .htaccess "$W/.htaccess" >/dev/null; cp_save "$CONCEPTS/$P" index.html "$W/index.html" >/dev/null
    up "$CONCEPTS/$P" "$W/real.mp4" "$W/cartoon.mp4"; rm -rf "$W"
    W=$(mktemp -d); echo "$P" > "$W/mv_${K}_page.txt"; up "$TMP" "$W/mv_${K}_page.txt"; rm -r "$W"   # "post" deletes this page
    echo "https://appplanetusa.com/concepts/$P/" ;;
  post) key_ok "${2:-}"; K=$2; NOTIFY=1; [ "${3:-}" = nomail ] && NOTIFY=0; run <<EOF
\$k = '$K'; \$tmp = '$TMP'; \$api = 'https://doglovers.space/movie/admin/api.php';
\$admin = trim((string)@file_get_contents('/home1/thrypjmy/movie-orders/admin.key'));
if (\$admin === '') { echo "no admin key on the server\n"; return; }
foreach ([['real', 'preview_real', '0'], ['cartoon', 'preview', '$NOTIFY']] as [\$s, \$kind, \$notify]) {
  \$f = "\$tmp/mv_{\$k}_\$s.mp4"; if (!is_file(\$f)) { echo "missing \$s clip, nothing more posted\n"; return; }
  \$ch = curl_init(\$api); curl_setopt_array(\$ch, [CURLOPT_POST => true, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 300,
    CURLOPT_HTTPHEADER => ['X-Admin-Key: ' . \$admin], CURLOPT_COOKIE => 'humans_21909=1',
    CURLOPT_POSTFIELDS => ['a' => 'upload', 'k' => \$k, 'kind' => \$kind, 'notify' => \$notify, 'file' => new CURLFile(\$f, 'video/mp4')]]);
  \$r = (string)curl_exec(\$ch); \$code = curl_getinfo(\$ch, CURLINFO_HTTP_CODE); curl_close(\$ch);
  \$j = json_decode(\$r, true) ?: [];
  echo "\$s: HTTP \$code, status ", \$j['status'] ?? '?', ', emailed ', !empty(\$j['emailed']) ? 'yes' : 'no', "\n";
  if (\$code !== 200) return;
  @unlink(\$f);
}
\$p = trim((string)@file_get_contents("\$tmp/mv_{\$k}_page.txt"));   // the review page goes away once posted
if (preg_match('/^movie-review-[0-9a-f]{12}\$/', \$p)) { \$d = '$CONCEPTS/' . \$p;
  foreach (glob("\$d/{,.}[!.]*", GLOB_BRACE) ?: [] as \$x) @unlink(\$x); @rmdir(\$d); echo is_dir(\$d) ? "review page still there\n" : "review page deleted\n"; }
@unlink("\$tmp/mv_{\$k}_page.txt");
EOF
  ;;
  *) sed -n '2,12p' "$0"; exit 1 ;;
esac
