<?php
/* Spark Studios safety watch (Joseph's safety list, 2026-12-23). Run every hour by the server's schedule:
 *   php watch.php          (add --dry to print what it would do and change nothing)
 * 1. Refunds made in Stripe: takes the matching credits back (as many as the account still has).
 * 2. Chargebacks (disputes): takes the credits back, pauses the account and emails the owner.
 * 3. Many creations failing in the last 24 hours: emails the owner (once a day).
 * 4. The hosting plan's disk quota 85% full or more: emails the owner (once a day).
 * It only reads Stripe; it never refunds or charges anyone. Not reachable from the web. */
declare(strict_types=1);
if (PHP_SAPI !== 'cli') { http_response_code(404); exit; }
require __DIR__ . '/lib.php';

$dry = in_array('--dry', $argv, true);
$stateF = ST_DATA . '/watch.json';
$state = st_read($stateF, ['seen' => [], 'mailed' => []]);
$out = [];
$mail = function (string $kind, string $subject, string $text) use (&$state, $dry, &$out) {
  $today = date('Y-m-d');
  if ($kind !== '' && ($state['mailed'][$kind] ?? '') === $today) return;   // at most one email of each kind a day
  $out[] = "EMAIL: $subject";
  if ($dry) return;
  foreach ((array)st_config()['admin_emails'] as $to) st_mail((string)$to, $subject, $text . "\n\n(Sent by the studio's hourly safety watch.)");
  if ($kind !== '') $state['mailed'][$kind] = $today;
};

/** The studio checkout behind a payment, or [] if the payment is not a studio top-up. */
function w_session(string $pi): array {
  if ($pi === '') return [];
  $r = st_stripe('GET', '/v1/checkout/sessions?payment_intent=' . rawurlencode($pi) . '&limit=1');
  $s = $r['data'][0] ?? [];
  return (!empty($s['metadata']['uid']) && isset(ST_PACKS[$s['metadata']['pack'] ?? ''])) ? $s : [];
}
/** Take up to $n credits back; returns how many were taken. */
function w_take(string $uid, int $n, string $why, string $ref, bool $dry): int {
  $u = st_user($uid);
  if (!$u || $n <= 0) return 0;
  $take = min($n, (int)$u['credits']);
  if ($dry || $take <= 0) return $take;
  return st_credit($uid, -$take, $why, $ref) ? $take : 0;
}

if (st_config()['stripe_key'] !== '') {
  $since = time() - 3 * 86400;
  // 1. Refunds
  $refunds = st_stripe('GET', '/v1/refunds?limit=100&created[gte]=' . $since);
  foreach ($refunds['data'] ?? [] as $rf) {
    if (($rf['status'] ?? '') !== 'succeeded' || isset($state['seen']['rf:' . $rf['id']])) continue;
    $s = w_session((string)($rf['payment_intent'] ?? ''));
    if (!$s) { $state['seen']['rf:' . $rf['id']] = time(); continue; }   // not a studio payment
    $pack = ST_PACKS[$s['metadata']['pack']]; $uid = $s['metadata']['uid'];
    $total = max(1, (int)($s['amount_total'] ?? $pack['cents']));
    $credits = (int)round($pack['credits'] * min(1, $rf['amount'] / $total));
    $took = w_take($uid, $credits, 'refund in Stripe: credits taken back', 'stripe-refund:' . $rf['id'], $dry);
    $u = st_user($uid);
    $out[] = "refund {$rf['id']}: take back $credits credits, took $took";
    $mail('', 'Spark Studios: a top-up was refunded',
      'A studio top-up was refunded in Stripe ($' . number_format($rf['amount'] / 100, 2) . ").\n\nAccount: " . ($u['email'] ?? '?')
      . "\nCredits taken back: $took of $credits" . ($took < $credits ? ' (the rest had already been used)' : '') . '.');
    if (!$dry) $state['seen']['rf:' . $rf['id']] = time();
  }
  // 2. Chargebacks
  $disputes = st_stripe('GET', '/v1/disputes?limit=100&created[gte]=' . $since);
  foreach ($disputes['data'] ?? [] as $d) {
    if (isset($state['seen']['dp:' . $d['id']])) continue;
    $s = w_session((string)($d['payment_intent'] ?? ''));
    if (!$s) { $state['seen']['dp:' . $d['id']] = time(); continue; }
    $pack = ST_PACKS[$s['metadata']['pack']]; $uid = $s['metadata']['uid'];
    $took = w_take($uid, (int)$pack['credits'], 'chargeback: credits taken back', 'stripe-dispute:' . $d['id'], $dry);
    if (!$dry) st_locked('credits', function () use ($uid, $d) { $u = st_user($uid); if ($u) { $u['suspended'] = 'chargeback ' . $d['id'] . ' ' . date('c'); st_save_user($u); } });
    $u = st_user($uid);
    $out[] = "dispute {$d['id']}: took $took credits, account paused";
    $mail('', 'Spark Studios: a chargeback was opened (account paused)',
      'A customer opened a chargeback on a studio top-up ($' . number_format($d['amount'] / 100, 2) . ', reason: ' . ($d['reason'] ?? '?') . ").\n\nAccount: " . ($u['email'] ?? '?')
      . "\nCredits taken back: $took. The account is paused so it can't create.\n\nAnswer the chargeback in your Stripe dashboard (Payments, then Disputes). "
      . 'To unpause the account later, remove "suspended" from its account file.');
    if (!$dry) $state['seen']['dp:' . $d['id']] = time();
  }
}

// 3. Failure spike: creations changed in the last 24 hours
$n = 0; $bad = 0; $why = [];
foreach (glob(st_dir('jobs') . '/*.json') ?: [] as $f) {
  if (filemtime($f) < time() - 86400) continue;
  $j = st_read($f, []);
  if (($j['created'] ?? $j['t'] ?? '') !== '' && strtotime((string)($j['created'] ?? $j['t'])) < time() - 86400) continue;
  if (!in_array($j['status'] ?? '', ['done', 'failed'], true)) continue;
  $n++;
  if ($j['status'] === 'failed') { $bad++; $e = mb_substr((string)($j['error'] ?? ''), 0, 90); $why[$e] = ($why[$e] ?? 0) + 1; }
}
$out[] = "last 24h: $n finished, $bad failed";
if ($bad >= 5 && $bad / max(1, $n) >= 0.3) {
  arsort($why);
  $mail('fail', "Spark Studios: $bad of $n creations failed today",
    "$bad of the last $n creations failed (everyone was refunded automatically).\n\nMost common errors:\n"
    . implode("\n", array_map(fn($k, $v) => "$v x $k", array_keys(array_slice($why, 0, 5, true)), array_slice($why, 0, 5, true)))
    . "\n\nOften this means the AI service balance is low or the service is having trouble.");
}

// 4. Disk space: the hosting plan's quota (10 GB), not the server's free space, is what runs out.
$q = (string)@shell_exec('quota -w 2>/dev/null');
$used = 0; $lim = 0;
foreach (preg_split('/\n/', $q) as $line) if (preg_match('/^\s*\S+\s+(\d+)\*?\s+(\d+)\s+(\d+)/', $line, $m) && (int)$m[1] > $used) { $used = (int)$m[1] * 1024; $lim = (int)($m[3] ?: $m[2]) * 1024; }
if ($lim > 0) {
  $left = $lim - $used; $pct = round(100 * $used / $lim);
  $out[] = 'disk: ' . round($used / 1e9, 1) . ' of ' . round($lim / 1e9, 1) . " GB used ($pct%)";
  if ($pct >= 85) $mail('disk', "Spark Studios: the hosting plan is $pct% full",
    'The hosting plan has used ' . round($used / 1e9, 1) . ' GB of its ' . round($lim / 1e9, 1) . ' GB (' . round($left / 1e9, 1) . " GB left).\n\n"
    . "When it is full, new creations, orders and emails can't be saved. Old creations and old backups are the usual things to clear.");
}

// 5. Cloud storage: creations older than 3 days move to Cloudflare R2 (off until the keys are saved in the admin).
if (empty($dry)) { $r = st_offload(); $out[] = !empty($r['off']) ? 'cloud: off' : "cloud: moved {$r['moved']} ({$r['freed_mb']} MB), {$r['failed']} failed, {$r['in_cloud']} files / {$r['cloud_gb']} GB there"; }

// Forget handled Stripe items after 30 days.
$state['seen'] = array_filter($state['seen'], fn($t) => $t > time() - 30 * 86400);
if (!$dry) st_write($stateF, $state);
echo date('c'), ' ', implode(' | ', $out), "\n";
