<?php
/* Spark Studios safety watch (Joseph's safety list, 2026-12-23). Run every hour by the server's schedule:
 *   php watch.php          (add --dry to print what it would do and change nothing)
 * 1. Refunds made in Stripe: takes the matching credits back (as many as the account still has).
 * 2. Chargebacks (disputes): takes the credits back, pauses the account and emails the owner.
 * 2b. Studio Pass: adds the credits for each paid renewal and copies each pass's state (cancelled, card failing) from Stripe.
 *     A refunded or disputed pass payment is handled like a top-up; any referral reward it earned is taken back too.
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
/** A Studio Pass payment, as [uid, credits] (pass.php keeps the list), or []. */
function w_pass_pay(string $pi): array {
  $m = st_read(ST_DATA . '/pass-payments.json', [])[$pi] ?? [];
  return $m ? [$m['uid'], (int)$m['credits']] : [];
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
    $pi = (string)($rf['payment_intent'] ?? '');
    $s = w_session($pi); $pp = $s ? [] : w_pass_pay($pi);
    if (!$s && !$pp) { $state['seen']['rf:' . $rf['id']] = time(); continue; }   // not a studio payment
    if ($s) { $pack = ST_PACKS[$s['metadata']['pack']]; $uid = $s['metadata']['uid']; $full = $pack['credits']; $total = max(1, (int)($s['amount_total'] ?? $pack['cents'])); }
    else { [$uid, $full] = $pp; $total = max(1, (int)(st_stripe('GET', '/v1/payment_intents/' . rawurlencode($pi))['amount'] ?? $rf['amount'])); }
    $credits = (int)round($full * min(1, $rf['amount'] / $total));
    $back = st_ref_reverse($uid, $pi, 'refund', $dry);
    if ($back) $out[] = "refund {$rf['id']}: referral reward taken back ($back)";
    $took = w_take($uid, $credits, 'refund in Stripe: credits taken back', 'stripe-refund:' . $rf['id'], $dry);
    $u = st_user($uid);
    $out[] = "refund {$rf['id']}: take back $credits credits, took $took";
    $mail('', 'Spark Studios: a ' . ($s ? 'top-up' : 'Studio Pass payment') . ' was refunded',
      'A studio ' . ($s ? 'top-up' : 'Studio Pass payment') . ' was refunded in Stripe ($' . number_format($rf['amount'] / 100, 2) . ").\n\nAccount: " . ($u['email'] ?? '?')
      . "\nCredits taken back: $took of $credits" . ($took < $credits ? ' (the rest had already been used)' : '') . '.');
    if (!$dry) $state['seen']['rf:' . $rf['id']] = time();
  }
  // 2. Chargebacks
  $disputes = st_stripe('GET', '/v1/disputes?limit=100&created[gte]=' . $since);
  foreach ($disputes['data'] ?? [] as $d) {
    if (isset($state['seen']['dp:' . $d['id']])) continue;
    $pi = (string)($d['payment_intent'] ?? '');
    $s = w_session($pi); $pp = $s ? [] : w_pass_pay($pi);
    if (!$s && !$pp) { $state['seen']['dp:' . $d['id']] = time(); continue; }
    if ($s) { $uid = $s['metadata']['uid']; $full = (int)ST_PACKS[$s['metadata']['pack']]['credits']; } else [$uid, $full] = $pp;
    st_ref_reverse($uid, $pi, 'chargeback', $dry);
    $took = w_take($uid, $full, 'chargeback: credits taken back', 'stripe-dispute:' . $d['id'], $dry);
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

// 2b. Studio Pass: renewals (paid invoices of studio subscriptions) and each pass's current state.
if (st_config()['stripe_key'] !== '') {
  $invs = st_stripe('GET', '/v1/invoices?status=paid&limit=100&created[gte]=' . (time() - 3 * 86400));
  $n = 0;
  foreach ($invs['data'] ?? [] as $inv) {
    $meta = $inv['parent']['subscription_details']['metadata'] ?? [];
    if (($meta['site'] ?? '') !== 'spark-studio' || isset($state['seen']['inv:' . $inv['id']])) continue;
    if ($dry) { $out[] = "pass invoice {$inv['id']}: would credit"; continue; }
    if (st_pass_credit_invoice((string)$inv['id'], $inv)) { $state['seen']['inv:' . $inv['id']] = time(); $n++; }
  }
  $p = 0;
  foreach (glob(st_dir('users') . '/*.json') ?: [] as $f) {
    $u = st_read($f, []);
    if (empty($u['pass']['sub']) || in_array($u['pass']['status'] ?? '', ['canceled', 'incomplete_expired'], true)) continue;
    if (!$dry) st_pass_sync((string)$u['id']);
    $p++;
  }
  $out[] = "passes: $p checked, $n renewals credited";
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

// 4b. Sales goal (Joseph, 2026-12-26: "Make the sales reach $5k"): paid studio sales this month (credit packs and Studio Pass,
// live payments only, less refunds). One email at $4,000 (get ready) and one at $5,000 (time to start the scale-up kit,
// docs/spark-studio/scale-up). Read from the ledger; amounts in cents.
$month = date('Y-m'); $sales = 0; $paid = 0;
$packC = []; foreach (ST_PACKS as $p) $packC['top-up ' . $p['label'] . ' (live)'] = $p['cents'];
$passC = []; foreach (ST_PASSES as $p) $passC['Studio Pass ' . $p['label'] . ' (live)'] = $p['cents'];
if ($fh = @fopen(ST_DATA . '/ledger.jsonl', 'r')) {
  while (($ln = fgets($fh)) !== false) {
    if (strpos($ln, '"t":"' . $month) === false) continue;
    $r = json_decode($ln, true); if (!$r) continue;
    $why = (string)($r['why'] ?? ''); $ref = (string)($r['ref'] ?? '');
    if (str_starts_with($ref, 'stripe:') && isset($packC[$why])) { $sales += $packC[$why]; $paid++; }
    elseif (str_starts_with($ref, 'stripe-inv:') && isset($passC[$why])) { $sales += $passC[$why]; $paid++; }
    elseif (str_starts_with($ref, 'stripe-refund:')) $sales += (int)$r['delta'];   // credits taken back, about 1 cent each
  }
  fclose($fh);
}
$out[] = 'sales ' . $month . ': $' . number_format($sales / 100, 2) . " ($paid payments)";
foreach ([400000 => 'get ready', 500000 => 'goal'] as $lvl => $kind) {
  if ($sales < $lvl || !empty($state['sales'][$month][$lvl])) continue;
  $amt = '$' . number_format($sales / 100, 2);
  if ($kind === 'goal') $mail('', "Spark Studios reached \$5,000 in sales this month ($amt)",
    "Studio sales this month: $amt from $paid payments (credit packs and Studio Pass).\n\n"
    . "This is the point we set to start the scale-up kit: apply for the bigger accounts with the picture, video and voice "
    . "companies, ask YouTube for more uploads a day, and check hosting. The list and steps are in docs/spark-studio/scale-up. "
    . "Ask Claude to start the scale-up kit.");
  else $mail('', "Spark Studios is close to \$5,000 in sales this month ($amt)",
    "Studio sales this month: $amt from $paid payments. At \$5,000 you'll get another email to start the scale-up kit.");
  if (!$dry) $state['sales'][$month][$lvl] = time();
}
if (isset($state['sales'])) $state['sales'] = array_filter($state['sales'], fn($k) => $k >= date('Y-m', strtotime('-2 months')), ARRAY_FILTER_USE_KEY);

// 5. Cloud storage: creations older than 3 days move to Cloudflare R2 (off until the keys are saved in the admin).
if (empty($dry)) { $r = st_offload(1); /* 1 day (Joseph 2026-12-30: plan 91% full; was 3) */ $out[] = !empty($r['off']) ? 'cloud: off' : "cloud: moved {$r['moved']} ({$r['freed_mb']} MB), {$r['failed']} failed, {$r['in_cloud']} files / {$r['cloud_gb']} GB there"; }

// 6. Security alerts (2026-12-31): visitor logs and site security events, emails the owner about anything serious.
if (empty($dry)) { try { require_once __DIR__ . '/sec-watch.php'; $sr = sw_run(false); $out[] = 'security: ' . $sr['new'] . ' new alerts, ' . $sr['probes_today'] . ' blocked tries today'; } catch (Throwable $e) { $out[] = 'security: ' . $e->getMessage(); } }

// Forget handled Stripe items after 30 days.
$state['seen'] = array_filter($state['seen'], fn($t) => $t > time() - 30 * 86400);
if (!$dry) st_write($stateF, $state);
echo date('c'), ' ', implode(' | ', $out), "\n";
