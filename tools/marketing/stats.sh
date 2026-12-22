#!/bin/bash
# Spark Studios numbers for the last 24 hours and in total. Counts only: never prints emails or names.
D=$(cd "$(dirname "$0")" && pwd); B=$(mktemp)
cat > "$B" <<'PHP'
require_once __DIR__ . '/lib.php';
$since = time() - 86400; $users = glob(st_dir('users') . '/*.json'); $new = 0; $paid = 0;
foreach ($users as $f) { $u = json_decode((string)file_get_contents($f), true) ?: [];
  $c = strtotime($u['created'] ?? '') ?: filemtime($f); if ($c >= $since) $new++;
  if (!empty($u['paid']) || !empty($u['purchases']) || (int)($u['spent'] ?? 0) > 0) $paid++; }
$ev = []; $fh = @fopen(st_dir('') . '/events.jsonl', 'r');
if ($fh) { while (($l = fgets($fh)) !== false) { $j = json_decode($l, true); if ($j && strtotime($j['t'] ?? '') >= $since) $ev[$j['e'] ?? '?'] = ($ev[$j['e'] ?? '?'] ?? 0) + 1; } fclose($fh); }
$jobs = 0; foreach (glob(st_dir('jobs') . '/*.json') as $f) if (filemtime($f) >= $since) $jobs++;
echo "accounts total: " . count($users) . "\nnew accounts (24h): $new\naccounts that ever paid: $paid\ncreations (24h): $jobs\n";
arsort($ev); echo "events (24h): " . json_encode($ev) . "\n";
PHP
bash "$D/ck.sh" /home1/thrypjmy/public_html/appplanetusa/studio "$B"; rm -f "$B"
