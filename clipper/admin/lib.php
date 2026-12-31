<?php
/**
 * ClipNow admin: shared code for the admin portal (admin/index.php), the daily
 * late-payment job (admin/cron.php) and the customer billing link (billing.php).
 *
 * Settings and records live OUTSIDE the public web folder, in ~/clipnow-data/:
 *   config.json   admin password hash, Stripe secret key, email settings
 *   notices.json  which late subscriptions were sent which notices
 *   log.jsonl     one line per notice sent (or failed)
 * Set CLIPNOW_HOME to point somewhere else (used for local testing).
 */
if (count(get_included_files()) === 1) { http_response_code(404); exit; }

define('CN_HOME', getenv('CLIPNOW_HOME') ?: dirname(__DIR__, 3));
define('CN_DATA', CN_HOME . '/clipnow-data');
define('CN_SITE', getenv('CLIPNOW_SITE') ?: 'https://clipnow.vip');
define('CN_BRAND', 'ClipNow');

// Plan names by price in cents (monthly and yearly). Keys match the site's data-plan values.
const CN_PLANS = [
  'starter' => ['name' => 'Silver',   'cents' => [999, 9990]],
  'pro'     => ['name' => 'Gold',     'cents' => [1999, 19990]],
  'agency'  => ['name' => 'Platinum', 'cents' => [3999, 39990, 9999, 99990]], // 99.99 was the launch price
  'corporate' => ['name' => 'Corporate', 'cents' => [29999]],                // monthly only, no trial
];
const CN_LATE = ['past_due', 'unpaid'];

/* ---------- Storage ---------- */

function cn_read(string $file, $default) {
  $p = CN_DATA . '/' . $file;
  if (!is_file($p)) return $default;
  $j = json_decode((string)file_get_contents($p), true);
  return is_array($j) ? $j : $default;
}

function cn_write(string $file, array $data): void {
  if (!is_dir(CN_DATA)) mkdir(CN_DATA, 0700, true);
  $p = CN_DATA . '/' . $file;
  $tmp = $p . '.' . bin2hex(random_bytes(4));
  file_put_contents($tmp, json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES));
  chmod($tmp, 0600);
  rename($tmp, $p);
}

/** Emails that can sign in to the admin portal (6-digit code by email). Kept in the private server config, not in code. */
function cn_admin_emails(): array {
  return array_values(array_filter(array_map(fn($x) => strtolower(trim((string)$x)), (array)(cn_config()['admin_emails'] ?? [])), fn($x) => filter_var($x, FILTER_VALIDATE_EMAIL)));
}

/* Admin roles (Joseph, 2026-12-08: "a dropdown roles for users partner that they can't change any keys or make changes to
   anything"). ONE list for both ClipNow Admin and the App Planet USA admin: /home1/thrypjmy/portal-data/admin-roles.json.
   The owners (Settings → Who can sign in here, ADMIN_EMAILS in App Planet) always have full access and manage the list.
   'viewer' = View only (Partner): sees every page except Settings; nothing can be saved, changed or deleted (blocked on the
   server, not only hidden). 'admin' = full admin. Codes for people on this list go only to their own inbox. */
const CN_ROLES = ['viewer' => 'View only (Partner)', 'admin' => 'Full admin'];
function cn_roles_file(): string { return CN_HOME . '/portal-data/admin-roles.json'; }
/** email => ['role' => 'viewer'|'admin', 'added' => ISO date, 'by' => email] */
function cn_roles(): array {
  $j = is_file(cn_roles_file()) ? json_decode((string)file_get_contents(cn_roles_file()), true) : [];
  $out = [];
  foreach ((array)($j['users'] ?? []) as $em => $r) {
    $em = strtolower(trim((string)$em));
    if (filter_var($em, FILTER_VALIDATE_EMAIL) && is_array($r) && isset(CN_ROLES[$r['role'] ?? ''])) $out[$em] = $r;
  }
  return $out;
}
/** 'owner', 'admin', 'viewer' or '' (no access). */
function cn_admin_role(string $em): string {
  $em = strtolower(trim($em));
  if ($em === '') return '';
  if (in_array($em, cn_admin_emails(), true)) return 'owner';
  return (string)(cn_roles()[$em]['role'] ?? '');
}
/** Change the shared list under a lock (same lock file as App Planet's store_update). $fn(&$users) returns a message. */
function cn_roles_update(callable $fn): string {
  $f = cn_roles_file();
  if (!is_dir(dirname($f))) @mkdir(dirname($f), 0750, true);
  $lk = @fopen("$f.lock", 'c'); if (!$lk) return 'The server would not let us save the list. Nothing was changed.';
  flock($lk, LOCK_EX);
  try {
    $j = is_file($f) ? json_decode((string)file_get_contents($f), true) : [];
    if (!is_array($j)) $j = [];
    $users = (array)($j['users'] ?? []);
    $msg = $fn($users);
    $j['users'] = $users;
    $tmp = "$f." . bin2hex(random_bytes(4));
    if (@file_put_contents($tmp, json_encode($j, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES)) === false || !@rename($tmp, $f)) { @unlink($tmp); return 'The server would not let us save the list. Nothing was changed.'; }
    @chmod($f, 0600);
    return (string)$msg;
  } finally { flock($lk, LOCK_UN); fclose($lk); }
}

function cn_config(): array {
  // Read once per request (load, 2026-12-01): it was parsed from disk on every call, many times per request.
  if (isset($GLOBALS['cn_config_cache'])) return $GLOBALS['cn_config_cache'];
  $c = cn_read('config.json', []);
  $c += [
    'admin_hash'   => '',
    'stripe_key'   => '',
    'from_email'   => 'helpdesk@clipnow.vip',
    'from_name'    => CN_BRAND,
    'reply_to'     => 'helpdesk@clipnow.vip',
    'auto_notices' => true,
    'schedule'     => [0, 3, 7],   // days after a membership goes late
    'secret'       => '',
  ];
  if ($c['secret'] === '') { $c['secret'] = bin2hex(random_bytes(32)); cn_write('config.json', $c); }
  return $GLOBALS['cn_config_cache'] = $c;
}

function cn_save_config(array $c): void { cn_write('config.json', $c); unset($GLOBALS['cn_config_cache']); }

function cn_log(array $entry): void {
  if (!is_dir(CN_DATA)) mkdir(CN_DATA, 0700, true);
  $entry = ['at' => time()] + $entry;
  file_put_contents(CN_DATA . '/log.jsonl', json_encode($entry, JSON_UNESCAPED_SLASHES) . "\n", FILE_APPEND | LOCK_EX);
}

function cn_recent_log(int $n = 100): array {
  $p = CN_DATA . '/log.jsonl';
  if (!is_file($p)) return [];
  $lines = array_slice(file($p, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES), -$n);
  return array_reverse(array_values(array_filter(array_map(fn($l) => json_decode($l, true), $lines))));
}

/* ---------- Stripe ---------- */

/** $version: the Stripe API version for this one request (ClipNow's reads are written for 2024-06-20). */
function cn_stripe(string $method, string $path, array $params = [], string $version = '2024-06-20'): array {
  $key = cn_config()['stripe_key'];
  if ($key === '') throw new RuntimeException('Stripe secret key is not set yet. Add it under Settings.');
  $base = getenv('CLIPNOW_STRIPE_BASE') ?: 'https://api.stripe.com';
  $url = $base . $path;
  $q = preg_replace('/%5B\d+%5D/', '%5B%5D', http_build_query($params));
  $ch = curl_init();
  $opts = [
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT => 30,
    CURLOPT_USERPWD => $key . ':',
    CURLOPT_HTTPHEADER => ['Stripe-Version: ' . $version],
  ];
  if ($method === 'GET') { $opts[CURLOPT_URL] = $url . ($q ? "?$q" : ''); }
  else { $opts[CURLOPT_URL] = $url; $opts[CURLOPT_POST] = true; $opts[CURLOPT_POSTFIELDS] = $q; }
  curl_setopt_array($ch, $opts);
  $body = curl_exec($ch);
  $code = curl_getinfo($ch, CURLINFO_HTTP_CODE);
  $err = curl_error($ch);
  curl_close($ch);
  if ($body === false) throw new RuntimeException("Couldn't reach Stripe: $err");
  $j = json_decode($body, true);
  if ($code >= 400 || !is_array($j)) throw new RuntimeException('Stripe: ' . ($j['error']['message'] ?? "HTTP $code"));
  return $j;
}

/**
 * The Stripe account is shared with App Planet USA (creator store: book sales, $9.99/month store listings). Those charges carry
 * metadata 'kind' (creator_product, store_listing, ...); ClipNow's never do. Joseph 2026-12-03: "why is it showing the test book
 * and post I bought as Silver and other" (a store listing is $9.99/month, the same price as Silver).
 */
function cn_is_clipnow(array $meta): bool { return empty($meta['kind']); }

/** Every ClipNow subscription in the Stripe account, newest first, with customer and latest invoice. */
function cn_subscriptions(): array {
  $all = []; $after = null;
  do {
    $p = ['status' => 'all', 'limit' => 100, 'expand' => ['data.customer', 'data.latest_invoice']];
    if ($after) $p['starting_after'] = $after;
    $page = cn_stripe('GET', '/v1/subscriptions', $p);
    foreach ($page['data'] as $s) if (cn_is_clipnow($s['metadata'] ?? [])) $all[] = cn_shape($s);
    $after = $page['data'] ? end($page['data'])['id'] : null;
  } while (!empty($page['has_more']) && count($all) < 5000);
  return $all;
}

/** Flatten a Stripe subscription into what the portal shows. */
function cn_shape(array $s): array {
  $price = $s['items']['data'][0]['price'] ?? [];
  $cents = (int)($price['unit_amount'] ?? 0) * (int)($s['items']['data'][0]['quantity'] ?? 1);
  $interval = $price['recurring']['interval'] ?? 'month';
  $plan = cn_plan_name($s['metadata']['plan'] ?? '', (int)($price['unit_amount'] ?? 0), $price['nickname'] ?? '');
  // Apply a coupon (e.g. the 100%-off family code) so revenue and the price shown are what's really billed.
  $coupon = $s['discount']['coupon'] ?? null;
  $listCents = $cents;
  if ($coupon) {
    if (!empty($coupon['percent_off'])) $cents = (int)round($cents * (100 - (float)$coupon['percent_off']) / 100);
    elseif (!empty($coupon['amount_off'])) $cents = max(0, $cents - (int)$coupon['amount_off']);
  }
  $cust = is_array($s['customer'] ?? null) ? $s['customer'] : ['id' => $s['customer'] ?? ''];
  $inv = is_array($s['latest_invoice'] ?? null) ? $s['latest_invoice'] : [];
  return [
    'id'          => $s['id'],
    'status'      => $s['status'],
    'late'        => in_array($s['status'], CN_LATE, true),
    'cancel_at_end' => !empty($s['cancel_at_period_end']),
    'customer_id' => $cust['id'] ?? '',
    'email'       => $cust['email'] ?? '',
    'name'        => $cust['name'] ?? '',
    'plan'        => $plan,
    'plan_key'    => cn_plan_key($s['metadata']['plan'] ?? '', (int)($price['unit_amount'] ?? 0)),
    'interval'    => $interval,
    'cents'       => $cents,
    'list_cents'  => $listCents,
    'promo_id'    => (string)($s['discount']['promotion_code'] ?? ''),
    'coupon'      => $coupon ?($coupon['name'] ?: ($coupon['percent_off'] ? $coupon['percent_off'] . '% off' : 'Discount')) : '',
    'currency'    => strtoupper($price['currency'] ?? 'usd'),
    'created'     => (int)($s['created'] ?? 0),
    'period_end'  => (int)($s['current_period_end'] ?? 0),
    'trial_end'   => (int)($s['trial_end'] ?? 0),
    'canceled_at' => (int)($s['canceled_at'] ?? 0),
    'due_cents'   => (int)($inv['amount_remaining'] ?? $inv['amount_due'] ?? 0),
    'invoice_url' => $inv['hosted_invoice_url'] ?? '',
    'late_since'  => (int)($inv['status_transitions']['finalized_at'] ?? $inv['created'] ?? 0),
    'livemode'    => !empty($s['livemode']),
  ];
}

/** 'starter' | 'pro' | 'agency' | 'corporate' | '' for a subscription's price. */
function cn_plan_key(string $key, int $unitCents): string {
  if (isset(CN_PLANS[$key])) return $key;
  foreach (CN_PLANS as $k => $p) if (in_array($unitCents, $p['cents'], true)) return $k;
  return '';
}

function cn_plan_name(string $key, int $unitCents, string $nickname): string {
  if (isset(CN_PLANS[$key])) return CN_PLANS[$key]['name'];
  foreach (CN_PLANS as $p) if (in_array($unitCents, $p['cents'], true)) return $p['name'];
  return $nickname !== '' ? $nickname : 'Other';
}

function cn_money(int $cents, string $cur = 'USD'): string {
  return ($cur === 'USD' ? '$' : "$cur ") . number_format($cents / 100, 2);
}

/* ---------- Sales by month (paid Stripe invoices) ---------- */

/** Plans in stacking order (bottom to top) and their chart color slot. */
const CN_SALES_PLANS = ['Silver' => 1, 'Gold' => 2, 'Platinum' => 3, 'Corporate' => 4];

/**
 * Money collected in the last 12 months: one row per paid invoice, [date 'Y-m-d', plan name, dollars].
 * Free invoices (trials, family codes) are left out. Cached for 10 minutes so the dashboard stays fast.
 */
function cn_sales_rows(bool $fresh = false): array {
  $mode = str_contains((string)(cn_config()['stripe_key'] ?? ''), '_test_') ? 'test' : 'live';
  $c = cn_read('sales-chart.json', []);
  if (!$fresh && ($c['mode'] ?? '') === $mode && ($c['v'] ?? 1) === 2 && ($c['at'] ?? 0) > time() - 600) return $c['rows'] ?? [];
  $since = strtotime(date('Y-m-01') . ' -11 months'); $rows = []; $after = null; $n = 0;
  do {
    $p = ['status' => 'paid', 'limit' => 100, 'created' => ['gte' => $since]];
    if ($after) $p['starting_after'] = $after;
    $page = cn_stripe('GET', '/v1/invoices', $p);
    foreach ($page['data'] as $i) {
      $paid = (int)($i['amount_paid'] ?? 0); if ($paid <= 0) continue;
      // ClipNow only sells subscriptions: one-time App Planet purchases (no subscription) and App Planet listings are not ClipNow sales
      if (empty($i['subscription']) || !cn_is_clipnow($i['subscription_details']['metadata'] ?? [])) continue;
      $line = $i['lines']['data'][0]['price'] ?? [];
      $plan = cn_plan_name('', (int)($line['unit_amount'] ?? 0), (string)($line['nickname'] ?? ''));
      $when = (int)($i['status_transitions']['paid_at'] ?? 0) ?: (int)($i['created'] ?? 0);
      $rows[] = [date('Y-m-d', $when), isset(CN_SALES_PLANS[$plan]) ? $plan : 'Other', round($paid / 100, 2)];
    }
    $after = $page['data'] ? end($page['data'])['id'] : null;
  } while (!empty($page['has_more']) && ++$n < 50);
  cn_write('sales-chart.json', ['at' => time(), 'mode' => $mode, 'v' => 2, 'rows' => $rows]);   // v2: ClipNow only
  return $rows;
}

/**
 * Stacked bar chart of money collected per month (last 12 months), by plan, as inline SVG.
 * Hover or tab to a month for its breakdown; "Show as a table" has the same numbers as text.
 */
function cn_sales_chart(array $rows): string {
  $e = fn($s) => htmlspecialchars((string)$s, ENT_QUOTES, 'UTF-8');
  $usd = fn($v) => '$' . number_format((float)$v, 2);
  $months = []; $start = strtotime(date('Y-m-01') . ' -11 months');
  for ($i = 0; $i < 12; $i++) $months[date('Y-m', strtotime("+$i months", $start))] = [];
  $cats = array_keys(CN_SALES_PLANS);
  foreach ($rows as [$d, $c, $v]) {
    $m = substr((string)$d, 0, 7); if (!isset($months[$m])) continue;
    if (!isset(CN_SALES_PLANS[$c])) { $c = 'Other'; if (!in_array('Other', $cats, true)) $cats[] = 'Other'; }
    $months[$m][$c] = ($months[$m][$c] ?? 0) + (float)$v;
  }
  $tot = array_map('array_sum', $months); $max = max($tot ?: [0]);
  $step = 25; if ($max > 0) { $raw = $max / 4; $p = 10 ** floor(log10($raw)); foreach ([1, 2, 2.5, 5, 10] as $k) if ($k * $p >= $raw) { $step = $k * $p; break; } }
  $top = $step * 4;
  $W = 720; $H = 250; $L = 58; $R = 8; $T = 22; $B = 26; $pw = $W - $L - $R; $ph = $H - $T - $B;
  $slot = $pw / 12; $bw = min(34, $slot * 0.56);
  $y = fn($v) => $T + $ph - $v / $top * $ph;
  $short = fn($v) => $v >= 1000 ? '$' . rtrim(rtrim(number_format($v / 1000, 1), '0'), '.') . 'k' : '$' . number_format($v, fmod($v, 1) ? 2 : 0);   // cents when there are any ($9.99, not $10)
  $svg = '';
  for ($g = 0; $g <= 4; $g++) { $gy = round($y($g * $step), 1);
    $svg .= '<line class="sc-grid' . ($g ? '' : ' sc-base') . '" x1="' . $L . '" x2="' . ($W - $R) . '" y1="' . $gy . '" y2="' . $gy . '"/>'
      . '<text class="sc-ax" x="' . ($L - 8) . '" y="' . ($gy + 4) . '" text-anchor="end">' . $e($short($g * $step)) . '</text>'; }
  $i = 0; $peak = $max > 0 ? array_search($max, $tot, true) : null; $cur = date('Y-m');
  foreach ($months as $m => $vals) {
    $cx = $L + $slot * $i + $slot / 2; $x = round($cx - $bw / 2, 1); $acc = 0.0;
    $present = array_values(array_filter($cats, fn($c) => ($vals[$c] ?? 0) > 0)); $last = end($present);
    foreach ($present as $c) {
      $v = $vals[$c]; $y1 = $y($acc + $v); $y0 = $y($acc); $acc += $v;
      $gap = ($c === $last || $y0 - $y1 < 5) ? 0 : 2; $y1 += $gap; $hgt = max(1, $y0 - $y1);   // 2px gap above each lower piece (when it's tall enough); bars sit on the baseline
      $cls = 'sc-s' . (CN_SALES_PLANS[$c] ?? 0);
      if ($c === $last && $hgt > 4) { $r = 4; $svg .= '<path class="' . $cls . '" d="M' . $x . ' ' . round($y1 + $hgt, 1) . 'V' . round($y1 + $r, 1) . 'q0 -' . $r . ' ' . $r . ' -' . $r . 'h' . round($bw - 2 * $r, 1) . 'q' . $r . ' 0 ' . $r . ' ' . $r . 'V' . round($y1 + $hgt, 1) . 'Z"/>'; }
      else $svg .= '<rect class="' . $cls . '" x="' . $x . '" y="' . round($y1, 1) . '" width="' . round($bw, 1) . '" height="' . round($hgt, 1) . '"/>';
    }
    if ($tot[$m] > 0) $svg .= '<text class="sc-tot' . ($m === $peak ? ' sc-peak' : '') . '" x="' . round($cx, 1) . '" y="' . round($y($tot[$m]) - 6, 1) . '" text-anchor="middle">' . $e($short($tot[$m])) . '</text>';
    $svg .= '<text class="sc-ax' . ($m === $cur ? ' sc-now' : '') . '" x="' . round($cx, 1) . '" y="' . ($H - 8) . '" text-anchor="middle">' . $e(date('M', strtotime("$m-01"))) . '</text>';
    $tip = date('F Y', strtotime("$m-01")) . '|' . implode('|', array_map(fn($c) => $c . ':' . number_format($vals[$c], 2), $present)) . '|Total:' . number_format($tot[$m], 2);
    $svg .= '<rect class="sc-hit" x="' . round($L + $slot * $i, 1) . '" y="' . $T . '" width="' . round($slot, 1) . '" height="' . $ph . '" data-tip="' . $e($tip) . '" tabindex="0"><title>' . $e(date('F Y', strtotime("$m-01")) . ': ' . $usd($tot[$m])) . '</title></rect>';
    $i++;
  }
  $used = array_values(array_filter($cats, fn($c) => array_sum(array_column($months, $c)) > 0)) ?: array_keys(CN_SALES_PLANS);
  $legend = '<div class="sc-legend">' . implode('', array_map(fn($c) => '<span><i class="sc-s' . (CN_SALES_PLANS[$c] ?? 0) . '"></i>' . $e($c) . '</span>', $used)) . '</div>';
  $tbl = '<details class="sc-table"><summary>Show as a table</summary><div class="scroll"><table><thead><tr><th>Month</th>' . implode('', array_map(fn($c) => '<th class="num">' . $e($c) . '</th>', $used)) . '<th class="num">Total</th></tr></thead><tbody>';
  foreach (array_reverse($months, true) as $m => $vals) $tbl .= '<tr><td>' . $e(date('M Y', strtotime("$m-01"))) . '</td>' . implode('', array_map(fn($c) => '<td class="num">' . $e($usd($vals[$c] ?? 0)) . '</td>', $used)) . '<td class="num"><b>' . $e($usd($tot[$m])) . '</b></td></tr>';
  $tbl .= '</tbody></table></div></details>';
  $empty = $max > 0 ? '' : '<p class="sc-empty">No payments in the last 12 months yet. Bars appear here as members pay.</p>';
  return '<div class="card sc"><div class="sc-head"><h2>Sales by month</h2><span class="sub">money collected, last 12 months</span></div>' . $legend
    . '<div class="sc-wrap">' . $empty . '<svg class="sc-svg" viewBox="0 0 ' . $W . ' ' . $H . '" role="img" aria-label="Money collected per month for the last 12 months, by plan. The same numbers are in the table below.">' . $svg . '</svg><div class="sc-tip" hidden></div></div>' . $tbl . '</div>';
}

/* ---------- Family codes (single-use, 100% off Platinum) ---------- */

/** The 100%-off-forever Platinum coupon (metadata purpose=family). Created on first use. */
function cn_family_coupon(): string {
  foreach (cn_stripe('GET', '/v1/coupons', ['limit' => 100])['data'] as $c) {
    if (($c['metadata']['purpose'] ?? '') === 'family' && !empty($c['valid'])) return $c['id'];
  }
  $platinum = '';
  foreach (cn_stripe('GET', '/v1/products', ['active' => 'true', 'limit' => 100])['data'] as $p) {
    if (($p['metadata']['plan'] ?? '') === 'agency') { $platinum = $p['id']; break; }
  }
  if ($platinum === '') throw new RuntimeException('No Platinum product found in Stripe (a product with metadata plan=agency).');
  $c = cn_stripe('POST', '/v1/coupons', ['percent_off' => 100, 'duration' => 'forever', 'name' => 'Family: Platinum free',
    'applies_to' => ['products' => [$platinum]], 'metadata' => ['purpose' => 'family']]);
  return $c['id'];
}

/** The no-card-needed Platinum sign-up link (payment link with metadata purpose=family), or ''. */
function cn_family_link(): string {
  foreach (cn_stripe('GET', '/v1/payment_links', ['active' => 'true', 'limit' => 100])['data'] as $l) {
    if (($l['metadata']['purpose'] ?? '') === 'family') return $l['url'];
  }
  return '';
}

/** Make a new single-use code. $days = 0 means it never expires. */
function cn_create_family_code(string $note, int $days): array {
  $alphabet = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; // no 0/O or 1/I lookalikes
  for ($try = 0; $try < 5; $try++) {
    $code = 'FAM-';
    for ($i = 0; $i < 6; $i++) $code .= $alphabet[random_int(0, strlen($alphabet) - 1)];
    $p = ['coupon' => cn_family_coupon(), 'code' => $code, 'max_redemptions' => 1,
          'metadata' => ['purpose' => 'family', 'note' => mb_substr($note, 0, 200), 'created_by' => 'admin portal']];
    if ($days > 0) $p['expires_at'] = time() + $days * 86400;
    try { return cn_stripe('POST', '/v1/promotion_codes', $p); }
    catch (RuntimeException $e) { if (!str_contains($e->getMessage(), 'already exists')) throw $e; }
  }
  throw new RuntimeException('Could not make a unique code. Please try again.');
}

/** Every family code, newest first, with who redeemed it (from $subs). */
function cn_family_codes(array $subs): array {
  $coupon = cn_family_coupon();
  $byPromo = [];
  foreach ($subs as $s) if ($s['promo_id'] !== '') $byPromo[$s['promo_id']][] = $s;
  $out = []; $after = null;
  do {
    $q = ['coupon' => $coupon, 'limit' => 100]; if ($after) $q['starting_after'] = $after;
    $page = cn_stripe('GET', '/v1/promotion_codes', $q);
    foreach ($page['data'] as $p) {
      $used = (int)$p['times_redeemed'];
      $expired = !empty($p['expires_at']) && $p['expires_at'] < time();
      $status = $used >= (int)($p['max_redemptions'] ?? PHP_INT_MAX) ? 'used' : ($expired ? 'expired' : (!$p['active'] ? 'off' : 'unused'));
      $who = $byPromo[$p['id']] ?? [];
      $out[] = ['id' => $p['id'], 'code' => $p['code'], 'note' => $p['metadata']['note'] ?? '', 'created' => (int)$p['created'],
                'expires' => (int)($p['expires_at'] ?? 0), 'status' => $status, 'max' => $p['max_redemptions'], 'used' => $used,
                'by' => $who ? ($who[0]['email'] ?: $who[0]['name']) : '', 'by_status' => $who ? $who[0]['status'] : ''];
    }
    $after = $page['data'] ? end($page['data'])['id'] : null;
  } while (!empty($page['has_more']));
  usort($out, fn($a, $b) => $b['created'] <=> $a['created']);
  return $out;
}

/* ---------- Promo codes (single-use, 25% or 50% off the first payment) ---------- */

const CN_PROMO_PCTS = [25, 50];

/** The "X% off the first payment" coupon for ClipNow plans (metadata purpose=promo). Created on first use. */
function cn_promo_coupon(int $pct): string {
  if (!in_array($pct, CN_PROMO_PCTS, true)) throw new RuntimeException('Pick 25% or 50%.');
  foreach (cn_stripe('GET', '/v1/coupons', ['limit' => 100])['data'] as $c) {
    if (($c['metadata']['purpose'] ?? '') === 'promo' && (int)($c['metadata']['pct'] ?? 0) === $pct && !empty($c['valid'])) return $c['id'];
  }
  // Only ClipNow's plans (the Stripe account also sells App Planet USA products).
  $products = [];
  foreach (cn_stripe('GET', '/v1/products', ['active' => 'true', 'limit' => 100])['data'] as $p) {
    if (in_array($p['metadata']['plan'] ?? '', ['starter', 'pro', 'agency', 'corporate'], true)) $products[] = $p['id'];
  }
  if (!$products) throw new RuntimeException('No ClipNow plan products found in Stripe (products with metadata plan=starter/pro/agency/corporate).');
  $c = cn_stripe('POST', '/v1/coupons', ['percent_off' => $pct, 'duration' => 'once', 'name' => "ClipNow $pct% off first payment",
    'applies_to' => ['products' => $products], 'metadata' => ['purpose' => 'promo', 'pct' => (string)$pct]]);
  return $c['id'];
}

/** Make a new single-use promo code: CN25-XXXXXX or CN50-XXXXXX. It never expires. */
function cn_create_promo_code(int $pct, string $note, array $extra = []): array {
  $coupon = cn_promo_coupon($pct);
  $alphabet = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  for ($try = 0; $try < 5; $try++) {
    $code = "CN$pct-";
    for ($i = 0; $i < 6; $i++) $code .= $alphabet[random_int(0, strlen($alphabet) - 1)];
    try {
      return cn_stripe('POST', '/v1/promotion_codes', $extra + ['coupon' => $coupon, 'code' => $code, 'max_redemptions' => 1,
        'metadata' => ['purpose' => 'promo', 'pct' => (string)$pct, 'note' => mb_substr($note, 0, 200), 'created_by' => 'admin portal']]);
    } catch (RuntimeException $e) { if (!str_contains($e->getMessage(), 'already exists')) throw $e; }
  }
  throw new RuntimeException('Could not make a unique code. Please try again.');
}

/** Every 25%/50% promo code, newest first, with who redeemed it (from $subs). */
function cn_promo_codes(array $subs): array {
  $byPromo = [];
  foreach ($subs as $s) if ($s['promo_id'] !== '') $byPromo[$s['promo_id']][] = $s;
  $coupons = [];
  foreach (cn_stripe('GET', '/v1/coupons', ['limit' => 100])['data'] as $c) if (($c['metadata']['purpose'] ?? '') === 'promo') $coupons[] = $c['id'];
  $out = [];
  foreach ($coupons as $coupon) {
    $after = null;
    do {
      $q = ['coupon' => $coupon, 'limit' => 100]; if ($after) $q['starting_after'] = $after;
      $page = cn_stripe('GET', '/v1/promotion_codes', $q);
      foreach ($page['data'] as $p) {
        $used = (int)$p['times_redeemed'];
        $status = $used >= (int)($p['max_redemptions'] ?? PHP_INT_MAX) ? 'used' : (!$p['active'] ? 'off' : 'unused');
        $who = $byPromo[$p['id']] ?? [];
        $out[] = ['id' => $p['id'], 'code' => $p['code'], 'pct' => (int)($p['metadata']['pct'] ?? $p['coupon']['percent_off'] ?? 0), 'note' => $p['metadata']['note'] ?? '',
                  'created' => (int)$p['created'], 'status' => $status, 'used' => $used,
                  'by' => $who ? ($who[0]['email'] ?: $who[0]['name']) : '', 'by_plan' => $who ? $who[0]['plan'] : ''];
      }
      $after = $page['data'] ? end($page['data'])['id'] : null;
    } while (!empty($page['has_more']));
  }
  usort($out, fn($a, $b) => $b['created'] <=> $a['created']);
  return $out;
}

/* ---------- Member sign-in ---------- */
// Members sign in with an emailed one-time link (or automatically after Stripe checkout).
// Sessions and links are stored server-side in ~/clipnow-data/{sessions,logins}/ by the
// SHA-256 of their secret, so the files never contain a usable token.

const CN_MEMBER_COOKIE = 'cn_member';
const CN_SESSION_DAYS = 30;
const CN_LINK_MINUTES = 20;
const CN_ACTIVE = ['active', 'trialing', 'past_due'];

function cn_dir(string $name): string {
  $d = CN_DATA . '/' . $name;
  if (!is_dir($d)) mkdir($d, 0700, true);
  return $d;
}
function cn_token(): string { return rtrim(strtr(base64_encode(random_bytes(32)), '+/', '-_'), '='); }
function cn_token_file(string $dir, string $token): string { return cn_dir($dir) . '/' . hash('sha256', $token) . '.json'; }

/** The member's best subscription across every Stripe customer with this email, or null. */
function cn_member_lookup(string $email): ?array {
  $raw = trim($email); $email = strtolower($raw);
  $customers = [];
  // Stripe's email filter is case-sensitive, but its search isn't. Search can lag up to a
  // minute for brand-new customers, so also try the exact spellings.
  try {
    $q = "email:'" . str_replace(["\\", "'"], ["\\\\", "\\'"], $email) . "'";
    foreach (cn_stripe('GET', '/v1/customers/search', ['query' => $q, 'limit' => 20])['data'] as $c) $customers[$c['id']] = $c;
  } catch (RuntimeException $e) { /* search not available: fall back to exact lookups */ }
  foreach (array_unique([$raw, $email]) as $e) {
    foreach (cn_stripe('GET', '/v1/customers', ['email' => $e, 'limit' => 20])['data'] as $c) $customers[$c['id']] = $c;
  }
  if (!$customers) return null;
  $rank = ['active' => 0, 'trialing' => 1, 'past_due' => 2, 'unpaid' => 3, 'incomplete' => 4, 'paused' => 5, 'canceled' => 6, 'incomplete_expired' => 7];
  $best = null;
  foreach ($customers as $cid => $c) {
    foreach (cn_stripe('GET', '/v1/subscriptions', ['customer' => $cid, 'status' => 'all', 'limit' => 20])['data'] as $s) {
      if (!cn_is_clipnow($s['metadata'] ?? [])) continue;   // an App Planet store listing is not a ClipNow plan
      $s['customer'] = $c; $sh = cn_shape($s);
      if (!$best || ($rank[$sh['status']] ?? 9) < ($rank[$best['status']] ?? 9)) $best = $sh;
    }
  }
  $first = reset($customers);
  $cid = $best['customer_id'] ?? $first['id'];
  return [
    'email' => $email,
    'customer_id' => $cid,
    'data_id' => cn_member_data_id($email, $cid),
    'name' => $best['name'] ?? ($first['name'] ?? ''),
    'plan' => $best['plan'] ?? '',
    'plan_key' => $best['plan_key'] ?? '',
    'status' => $best['status'] ?? 'none',
    'active' => $best ? in_array($best['status'], CN_ACTIVE, true) : false,
    'free' => $best ? ($best['cents'] === 0 && $best['coupon'] !== '') : false,
    'trial_end' => $best['trial_end'] ?? 0,
    'period_end' => $best['period_end'] ?? 0,
    'cancel_at_end' => $best['cancel_at_end'] ?? false,
  ];
}

/** Rate limit sign-in requests: $max per 15 minutes per key. */
/** Security log (rule 26 / sec-watch.php): does nothing when the shared logger is not on this machine (local tests). */
function cn_sec(string $kind, string $detail = '', string $level = 'info'): void {
  static $on = null; if ($on === null) $on = is_file('/home1/thrypjmy/security/sec_event.php') && (require_once '/home1/thrypjmy/security/sec_event.php') !== false;
  if ($on && function_exists('sec_event')) sec_event('clipnow', $kind, $detail, $level);
}
function cn_rate_ok(string $key, int $max): bool {
  $f = cn_dir('rate') . '/' . hash('sha256', $key) . '.json';
  $lk = cn_lock_open($f);   // security (2026-11-23): read-check-write under one lock, so parallel requests can't all slip through
  $hits = array_values(array_filter(cn_json_file($f, []), fn($t) => $t > time() - 900));
  if (count($hits) >= $max) { cn_lock_close($lk); if (count($hits) === $max) cn_sec('rate_limited', explode(':', $key)[0]); return false; }
  $hits[] = time();
  file_put_contents($f, json_encode($hits));
  cn_lock_close($lk);
  return true;
}
/** Site-wide counter for $name in the current hour (UTC), under a lock. True and counted while under $max, else false.
 *  Per-IP limits don't stop a burst from many addresses; this keeps one burst from using up a whole day (2026-11-29). */
function cn_site_cap_ok(string $name, int $max): bool {
  $f = cn_dir('rate') . '/site-' . preg_replace('/[^a-z0-9-]/', '', $name) . '-' . gmdate('Y-m-d-H') . '.json';
  $lk = cn_lock_open($f);
  $n = (int)(cn_json_file($f, ['n' => 0])['n'] ?? 0);
  $ok = $n < $max; if ($ok) file_put_contents($f, json_encode(['n' => $n + 1]));
  cn_lock_close($lk);
  return $ok;
}
/** An exclusive lock beside $f (held until cn_lock_close). */
function cn_lock_open(string $f) { $h = @fopen($f . '.lock', 'c'); if ($h) flock($h, LOCK_EX); return $h; }
function cn_lock_close($h): void { if ($h) { flock($h, LOCK_UN); fclose($h); } }
function cn_json_file(string $f, $default) {
  if (!is_file($f)) return $default;
  $j = json_decode((string)file_get_contents($f), true);
  return is_array($j) ? $j : $default;
}

/** Email a one-time sign-in link if this email belongs to a Stripe customer. Returns true if sent. */
function cn_send_login_link(string $email): bool {
  $m = cn_member_lookup($email);
  if (!$m) return false;
  $token = cn_token();
  $exp = time() + CN_LINK_MINUTES * 60;
  file_put_contents(cn_token_file('logins', $token), json_encode(['email' => $m['email'], 'exp' => $exp]), LOCK_EX);
  // A 6-digit code too, typed into ClipNow in the browser the member is already using (the email
  // app may open links in a different browser).
  $code = str_pad((string)random_int(0, 999999), 6, '0', STR_PAD_LEFT);
  file_put_contents(cn_code_file($email), json_encode(['email' => $m['email'], 'hash' => cn_code_hash($email, $code), 'exp' => $exp, 'tries' => 0, 'token' => $token]), LOCK_EX);
  $link = CN_SITE . '/api/verify.php?t=' . $token;
  $name = trim(explode(' ', $m['name'])[0] ?? '') ?: 'there';
  $spaced = substr($code, 0, 3) . ' ' . substr($code, 3);
  $body = "Hi $name,\n\nYour " . CN_BRAND . " sign-in code is:\n$spaced\n\nType it into " . CN_BRAND . " where you asked to sign in. Or tap the link below to sign in on this device:\n$link\n\n"
    . "The code and link work once and expire in " . CN_LINK_MINUTES . " minutes. If you didn't ask to sign in, you can ignore this email.\n\n"
    . "Thanks,\nThe " . CN_BRAND . " team\n" . CN_SITE . "\n";
  return cn_send_mail($m['email'], 'Your ' . CN_BRAND . ' sign-in code: ' . $code, $body, 'Sign in to ' . CN_BRAND);
}

/** Use a sign-in link once. Returns the email, or null if invalid/expired. */
function cn_use_login_link(string $token): ?string {
  if (!preg_match('/^[A-Za-z0-9_-]{30,}$/', $token)) return null;
  $f = cn_token_file('logins', $token);
  $j = cn_json_file($f, null);
  if (is_file($f)) unlink($f);
  if (!$j || ($j['exp'] ?? 0) < time()) return null;
  $cf = cn_code_file($j['email']);   // the code from the same email can't be used afterwards
  if (is_file($cf)) unlink($cf);
  return $j['email'];
}

/* Sign-in codes: one per email address at a time, stored hashed, 5 tries. */
function cn_code_file(string $email): string { return cn_dir('logins') . '/code-' . hash('sha256', 'code|' . strtolower(trim($email))) . '.json'; }
function cn_code_hash(string $email, string $code): string { return hash_hmac('sha256', strtolower(trim($email)) . '|' . $code, cn_config()['secret']); }
/** Use a sign-in code. Returns [email, ''] on success, or [null, why]. */
function cn_use_login_code(string $email, string $code): array {
  $f = cn_code_file($email);
  $lk = cn_lock_open($f);   // security (2026-11-23): one guess at a time per email
  try { return cn_use_login_code_locked($email, $code, $f); } finally { cn_lock_close($lk); }
}
function cn_use_login_code_locked(string $email, string $code, string $f): array {
  $code = preg_replace('/\D/', '', $code);
  // and at most 20 wrong codes per email per day, however many new codes are requested
  $ff = cn_dir('rate') . '/fails-' . hash('sha256', strtolower(trim($email)) . '|' . gmdate('Y-m-d')) . '.txt';
  if ((int)@file_get_contents($ff) >= 20) return [null, 'Too many wrong codes today. Please try again tomorrow, or contact support.'];
  $j = cn_json_file($f, null);
  if (!$j || ($j['exp'] ?? 0) < time()) { if (is_file($f)) unlink($f); return [null, 'That code has expired. Request a new one.']; }
  if (strlen($code) !== 6 || !hash_equals((string)$j['hash'], cn_code_hash($email, $code))) {
    @file_put_contents($ff, (string)((int)@file_get_contents($ff) + 1));
    $j['tries'] = (int)($j['tries'] ?? 0) + 1;
    if ($j['tries'] >= 5) { unlink($f); return [null, 'Too many wrong codes. Request a new one.']; }
    file_put_contents($f, json_encode($j), LOCK_EX);
    return [null, 'That code isn’t right. Check the email and try again.'];
  }
  unlink($f);
  $lf = cn_token_file('logins', (string)($j['token'] ?? ''));   // the link from the same email can't be used afterwards
  if (($j['token'] ?? '') !== '' && is_file($lf)) unlink($lf);
  return [$j['email'], ''];
}

function cn_start_session(string $email): void {
  $token = cn_token();
  $exp = time() + CN_SESSION_DAYS * 86400;
  file_put_contents(cn_token_file('sessions', $token), json_encode(['email' => strtolower($email), 'created' => time(), 'exp' => $exp]), LOCK_EX);
  setcookie(CN_MEMBER_COOKIE, $token, ['expires' => $exp, 'path' => '/', 'secure' => str_starts_with(CN_SITE, 'https://'), 'httponly' => true, 'samesite' => 'Lax']);
}

/** The signed-in member (with a 20-minute cached Stripe lookup), or null.
 * Load (2026-12-01): was 5 minutes, which meant 4+ Stripe calls per active member every 5 minutes. A forced
 * refresh ($fresh, e.g. right after checkout) is allowed at most once a minute, and if Stripe is busy or down
 * the last good answer is kept instead of signing the member out. */
function cn_current_member(bool $fresh = false): ?array {
  $token = (string)($_COOKIE[CN_MEMBER_COOKIE] ?? '');
  if (!preg_match('/^[A-Za-z0-9_-]{30,}$/', $token)) return null;
  $f = cn_token_file('sessions', $token);
  $s = cn_json_file($f, null);
  if (!$s || ($s['exp'] ?? 0) < time()) { if (is_file($f)) unlink($f); return null; }
  $age = time() - (int)($s['member_at'] ?? 0);
  if (empty($s['member']) || $age > 1200 || ($fresh && $age > 60)) {
    try {
      $s['member'] = cn_member_lookup($s['email']) ?? ['email' => $s['email'], 'active' => false, 'status' => 'none', 'plan' => '', 'plan_key' => '', 'customer_id' => ''];
    } catch (Throwable $e) {
      if (empty($s['member']) || $age > 86400) throw $e;   // nothing usable saved: let the caller report "unavailable"
      return $s['member'];                                   // Stripe busy: keep the saved answer, try again next request
    }
    $s['member_at'] = time();
    file_put_contents($f, json_encode($s), LOCK_EX);
  }
  return $s['member'];
}

function cn_end_session(): void {
  $token = (string)($_COOKIE[CN_MEMBER_COOKIE] ?? '');
  if (preg_match('/^[A-Za-z0-9_-]{30,}$/', $token)) { $f = cn_token_file('sessions', $token); if (is_file($f)) unlink($f); }
  setcookie(CN_MEMBER_COOKIE, '', ['expires' => time() - 3600, 'path' => '/', 'secure' => str_starts_with(CN_SITE, 'https://'), 'httponly' => true, 'samesite' => 'Lax']);
}

/** Reject cross-site POSTs to the member API. */
function cn_same_origin(): bool {
  $o = $_SERVER['HTTP_ORIGIN'] ?? '';
  return $o === CN_SITE;
}

function cn_json_out(array $data, int $code = 200): never {
  http_response_code($code);
  header('Content-Type: application/json');
  header('Cache-Control: no-store');
  echo json_encode($data);
  exit;
}

/* ---------- Auto-posting (Upload-Post) ---------- */
// Each member gets one Upload-Post profile named after their Stripe customer id. Members
// connect their social accounts on Upload-Post's connect page; ClipNow then sends clips
// to Upload-Post, which posts them. The API key never leaves the server.

const CN_POST_PLATFORMS = ['tiktok' => 'TikTok', 'youtube' => 'YouTube Shorts', 'instagram' => 'Instagram Reels', 'facebook' => 'Facebook Reels', 'x' => 'X'];
const CN_POST_MAX_BYTES = 60 * 1048576;

function cn_up(string $method, string $path, array $params = [], bool $multipart = false, array $headers = []): array {
  $key = (string)(cn_config()['uploadpost_key'] ?? '');
  if ($key === '') throw new RuntimeException('Auto-posting isn\'t set up yet.');
  $url = (getenv('CLIPNOW_UP_BASE') ?: 'https://api.upload-post.com/api') . $path;
  $h = array_merge(['Authorization: Apikey ' . $key], $headers);
  $ch = curl_init();
  // Reads are quick; uploads get up to 4 minutes, but never more than the time left in the request (cn_up_deadline).
  $lim = $method === 'GET' ? 30 : 240;
  if (!empty($GLOBALS['cn_up_deadline'])) $lim = max(5, min($lim, (int)$GLOBALS['cn_up_deadline'] - time()));
  $o = [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => $lim, CURLOPT_CONNECTTIMEOUT => min(20, $lim)];
  if ($method === 'GET') { $o[CURLOPT_URL] = $url . ($params ? '?' . http_build_query($params) : ''); }
  else {
    $o[CURLOPT_URL] = $url; $o[CURLOPT_CUSTOMREQUEST] = $method;
    if ($multipart) {
      // $params is a list of [name, value] pairs so names like platform[] can repeat.
      $b = '----clipnow' . bin2hex(random_bytes(12)); $body = '';
      foreach ($params as [$name, $val]) {
        $body .= "--$b\r\n";
        if ($val instanceof CURLFile) {
          $body .= 'Content-Disposition: form-data; name="' . $name . '"; filename="' . $val->getPostFilename() . "\"\r\nContent-Type: " . $val->getMimeType() . "\r\n\r\n" . file_get_contents($val->getFilename()) . "\r\n";
        } else {
          $body .= 'Content-Disposition: form-data; name="' . $name . "\"\r\n\r\n" . $val . "\r\n";
        }
      }
      $body .= "--$b--\r\n";
      $o[CURLOPT_POSTFIELDS] = $body; $h[] = 'Content-Type: multipart/form-data; boundary=' . $b;
    }
    else { $o[CURLOPT_POSTFIELDS] = json_encode($params); $h[] = 'Content-Type: application/json'; }
  }
  $o[CURLOPT_HTTPHEADER] = $h;
  curl_setopt_array($ch, $o);
  $body = curl_exec($ch); $code = curl_getinfo($ch, CURLINFO_HTTP_CODE); $err = curl_error($ch); curl_close($ch);
  if ($body === false) throw new RuntimeException("Couldn't reach the posting service: $err");
  $j = json_decode($body, true);
  if ($code >= 400 || !is_array($j)) {
    $msg = is_array($j) ? ($j['message'] ?? $j['error'] ?? $j['detail'] ?? "HTTP $code") : "HTTP $code";
    $e = new RuntimeException('Posting service: ' . (is_string($msg) ? $msg : json_encode($msg)), $code);
    throw $e;
  }
  return $j;
}

/** How many account sets (one account per platform in each) a plan may connect. Each set is one Upload-Post profile. */
const CN_ACCOUNT_SETS = ['starter' => 1, 'pro' => 1, 'agency' => 3, 'corporate' => 10];
function cn_account_sets(array $member): int {
  if (empty($member['active'])) return 0;
  return CN_ACCOUNT_SETS[$member['plan_key'] ?? ''] ?? 1;
}
/** The member's Upload-Post profile name for one account set (set 1 keeps the original name). */
function cn_up_username(array $member, int $set = 1): string {
  $base = 'cn_' . preg_replace('/[^a-z0-9_]/', '', strtolower(cn_data_id($member)));
  return $set > 1 ? $base . '_s' . $set : $base;
}
/** Every account set the member may use: [set => accounts], from one Upload-Post call. */
function cn_up_sets(array $member): array {
  $max = max(1, cn_account_sets($member));
  $byName = [];
  foreach ((cn_up('GET', '/uploadposts/users')['profiles'] ?? []) as $p) $byName[(string)($p['username'] ?? '')] = $p;
  $out = [];
  for ($i = 1; $i <= $max; $i++) {
    $prof = $byName[cn_up_username($member, $i)] ?? null;
    if ($i > 1 && !$prof) continue;
    $out[$i] = cn_up_accounts($prof);
  }
  cn_acct_names_save($member, $out);
  return $out;
}

/* ---------- Account names for Stats ("By account") ----------
 * Every time ClipNow reads a member's connected accounts, the names are saved here
 * (stats/<data id>.accounts.json: {at, sets: {set: {platform: name}}}) so Stats can say which
 * account each clip's views came from without asking Upload-Post on every page load. */
function cn_acct_names_file(array $m): string { return cn_dir('stats') . '/' . preg_replace('/[^A-Za-z0-9_]/', '', cn_data_id($m)) . '.accounts.json'; }
function cn_acct_names_save(array $m, array $sets): void {
  if (cn_data_id($m) === '') return;
  $names = [];
  foreach ($sets as $i => $accts) foreach ($accts as $p => $a) if (!empty($a['connected'])) $names[(int)$i][$p] = (string)$a['name'];
  @file_put_contents(cn_acct_names_file($m), json_encode(['at' => time(), 'sets' => $names], JSON_UNESCAPED_SLASHES), LOCK_EX);
}
function cn_acct_names(array $m): array { return cn_json_file(cn_acct_names_file($m), ['at' => 0, 'sets' => []]) + ['at' => 0, 'sets' => []]; }

/** The @handle in a post link, when the link has one (TikTok and some YouTube links do). */
function cn_stats_handle_from_url(string $url): string {
  if (preg_match('~tiktok\.com/@([A-Za-z0-9_.]{2,30})~i', $url, $mm)) return '@' . $mm[1];
  if (preg_match('~youtube\.com/@([A-Za-z0-9_.\-]{3,40})~i', $url, $mm)) return '@' . $mm[1];
  if (preg_match('~(?:^|//|\.)(?:x|twitter)\.com/([A-Za-z0-9_]{1,15})/status/~i', $url, $mm)) return '@' . $mm[1];
  return '';
}

/**
 * Which account a clip is on: [key, label, known]. In order: the account the member picked for the
 * clip, the connected account ClipNow posted it to, the @handle in its link. Unknown = 'Account not set'.
 */
function cn_stats_account(array $c, array $names, int $sets): array {
  $p = (string)($c['platform'] ?: 'other');
  $label = trim((string)($c['account'] ?? ''));
  if ($label === '' && ($c['source'] ?? '') === 'autopost') {
    $set = max(1, (int)($c['set'] ?? 1));
    $label = trim((string)($names[$set][$p] ?? ''));
    if ($label === '') $label = cn_stats_handle_from_url((string)($c['url'] ?? ''));
    if ($label === '') $label = $sets > 1 ? 'Account set ' . $set : 'Your connected account';
  }
  if ($label === '') $label = cn_stats_handle_from_url((string)($c['url'] ?? ''));
  if ($label === '') return [$p . '|?', 'Account not set', false];
  return [$p . '|' . mb_strtolower(ltrim($label, '@')), $label, true];
}

/** How many platforms a plan may post to at once (0 = auto-posting not included). */
function cn_post_limit(array $member): int {
  if (empty($member['active'])) return 0;
  return ($member['plan_key'] ?? '') === 'starter' ? 3 : count(CN_POST_PLATFORMS);
}

/** The member's Upload-Post profile and connected accounts, or null if they have none yet. */
function cn_up_profile(string $username): ?array {
  foreach ((cn_up('GET', '/uploadposts/users')['profiles'] ?? []) as $p) {
    if (($p['username'] ?? '') === $username) return $p;
  }
  return null;
}

/** [platform => ['connected' => bool, 'name' => string]] for the platforms ClipNow supports. */
function cn_up_accounts(?array $profile): array {
  $out = [];
  foreach (CN_POST_PLATFORMS as $id => $label) {
    $a = $profile['social_accounts'][$id] ?? '';
    $name = '';
    if (is_array($a)) $name = (string)($a['display_name'] ?? $a['username'] ?? $a['handle'] ?? $a['name'] ?? '');
    elseif (is_string($a)) $name = $a;
    $out[$id] = ['label' => $label, 'connected' => !empty($a), 'name' => $name];
  }
  return $out;
}

/** A link to Upload-Post's connect page for this member (creates their profile first).
 *  With $platform, the page shows only that platform, so it's one tap to its sign-in.
 *  $back is the ClipNow page to return to (a path like "/studio"). */
function cn_up_connect_url(array $member, string $platform = '', string $back = '/studio', int $set = 1): string {
  $set = max(1, min($set, max(1, cn_account_sets($member))));
  $u = cn_up_username($member, $set);
  if (!cn_up_profile($u)) {
    try { cn_up('POST', '/uploadposts/users', ['username' => $u]); }
    catch (RuntimeException $e) {
      cn_log(['sub' => '', 'email' => $member['email'], 'how' => 'autopost', 'ok' => false, 'error' => 'Could not create posting profile: ' . $e->getMessage()]);
      throw new RuntimeException('Auto-posting is at capacity right now. We\'ve been notified. Please try again later.');
    }
  }
  $one = isset(CN_POST_PLATFORMS[$platform]);
  $name = $one ? explode(' ', CN_POST_PLATFORMS[$platform])[0] : '';
  if (!preg_match('#^/(studio|stats|campaigns)?$#', $back)) $back = '/studio';
  $j = cn_up('POST', '/uploadposts/users/generate-jwt', [
    'username' => $u,
    'redirect_url' => CN_SITE . $back . '?connected=' . ($one ? $platform : 'all') . ($set > 1 ? '&set=' . $set : ''),
    'redirect_button_text' => 'Back to ClipNow',
    'logo_image' => CN_SITE . '/brand/clipnow-mark-512.png',
    'platforms' => $one ? [$platform] : array_keys(CN_POST_PLATFORMS),
    'show_calendar' => false,
    'connect_title' => $one ? "Connect $name to ClipNow" : 'Connect your accounts to ClipNow',
    'connect_description' => $one ? "Tap $name below, sign in, and allow access. Then tap Back to ClipNow. ClipNow never sees your password."
      : 'Tap each platform you want ClipNow to post to, sign in, and allow access. Then tap Back to ClipNow.',
  ]);
  $url = $j['access_url'] ?? '';
  if ($url === '') throw new RuntimeException('The posting service didn\'t return a connect link. Please try again.');
  return $url;
}

/** Unlinks one platform from the member's posting profile. */
function cn_up_disconnect(array $member, string $platform, int $set = 1): void {
  if (!isset(CN_POST_PLATFORMS[$platform])) throw new InvalidArgumentException('Unknown platform.');
  $set = max(1, min($set, max(1, cn_account_sets($member))));
  cn_up('DELETE', '/uploadposts/users/social', ['profile_username' => cn_up_username($member, $set), 'social_platform' => $platform]);
}

/** The member's Facebook Page to post Reels to (Upload-Post needs a Page id). */
function cn_up_facebook_page(string $username): string {
  $j = cn_up('GET', '/uploadposts/facebook/pages', ['profile' => $username]);
  $pages = $j['pages'] ?? $j['data'] ?? [];
  foreach ($pages as $p) { $id = (string)($p['page_id'] ?? $p['id'] ?? ''); if ($id !== '') return $id; }
  return '';
}

function cn_post_log(array $member, array $entry): void {
  $f = cn_dir('posts') . '/' . preg_replace('/[^A-Za-z0-9_]/', '', cn_data_id($member)) . '.jsonl';
  file_put_contents($f, json_encode(['at' => time()] + $entry, JSON_UNESCAPED_SLASHES) . "\n", FILE_APPEND | LOCK_EX);
}
/** Where each post really ended up, per request_id, as Upload-Post reported it (final results are kept). */
function cn_post_status_file(array $member): string {
  return cn_dir('posts') . '/' . preg_replace('/[^A-Za-z0-9_]/', '', cn_data_id($member)) . '.status.json';
}
/** Upload-Post's per-platform results for one post, normalized: [['platform','ok','url','error'], ...]. */
function cn_post_results(array $s, bool $learn = true): array {
  $out = [];
  foreach ((array)($s['results'] ?? []) as $res) {
    if (!is_array($res)) continue;
    $out[] = ['platform' => (string)($res['platform'] ?? ''), 'ok' => !empty($res['success']),
      'url' => (string)($res['post_url'] ?? $res['url'] ?? ''),
      'error' => (string)($res['error_message'] ?? $res['error'] ?? $res['message'] ?? '')];
    // Not done yet (no success, no error): the platform is still finishing the post. That isn't a failure.
    $last = &$out[count($out) - 1];
    $last['pending'] = !$last['ok'] && $last['error'] === '' && $last['url'] === '';
    unset($last);
    if ($learn && $out[count($out) - 1]['error'] !== '') cn_learn_cap($out[count($out) - 1]['error']);
  }
  return $out;
}
/** Platforms' own posting limits per account, enforced before we send (posts per rolling 24 hours). */
// x: 5 per 24 h (2026-11-23): X locked a member account for automated-looking activity after bursts of up to 29 posts a day.
const CN_DAILY_CAPS = ['tiktok' => 15, 'x' => 5];
/** Clips sent to the app's drafts/inbox for the member to finish posting by hand (TikTok: about 5 pending per 24 hours). */
const CN_DRAFT_CAPS = ['tiktok' => 5];
/**
 * Daily limits per platform: the known ones above, plus any the posting service has told us about
 * in a refusal ("daily posting cap on instagram (50 posts per 24 hours)"). Learned limits are saved,
 * so ClipNow stops sending what that platform would refuse.
 */
function cn_daily_caps(): array {
  $learned = cn_read('platform-caps.json', []);
  $out = CN_DAILY_CAPS;
  foreach ($learned as $p => $n) if (isset(CN_POST_PLATFORMS[$p]) && (int)$n > 0) $out[$p] = min((int)$n, $out[$p] ?? PHP_INT_MAX);
  return $out;
}
/** Learn a platform's daily limit from a refusal message, if it states one. */
function cn_learn_cap(string $msg): void {
  if (!preg_match('/daily posting cap on ([a-z]+)\s*\((\d+) posts? per 24 hours\)/i', $msg, $mm)) return;
  $p = strtolower($mm[1]); $n = (int)$mm[2];
  if (!isset(CN_POST_PLATFORMS[$p]) || $n < 1 || $n > 1000) return;
  $caps = cn_read('platform-caps.json', []);
  if (($caps[$p] ?? 0) === $n) return;
  $caps[$p] = $n; cn_write('platform-caps.json', $caps);
}
/** Posts to $platform on account set $set in the 24 hours before $t (for spreading posts across accounts). */
function cn_post_recent_count(array $member, string $platform, int $set, int $t): int {
  $n = 0; $t = $t ?: time();
  foreach (cn_post_history($member, 400) as $p) {
    if (!empty($p['cancelled'])) continue;
    if ((int)($p['set'] ?? 1) !== $set || !in_array($platform, (array)($p['platforms'] ?? []), true)) continue;
    $w = (int)(($p['scheduled'] ?? 0) ?: $p['at']);
    if ($w > $t - 86400 && $w <= $t + 86400) $n++;
  }
  return $n;
}
/**
 * Would one more post to $platform at time $t (0 = now) go over that platform's 24-hour limit?
 * Counts this member's posts that weren't refused. Returns [ok, next time that would fit].
 */
function cn_post_cap_check(array $member, string $platform, int $t, int $set = 1, bool $draft = false, string $skipJob = ''): array {
  $cap = $draft ? (CN_DRAFT_CAPS[$platform] ?? 0) : (cn_daily_caps()[$platform] ?? 0);
  $t = $t ?: time();
  if ($cap <= 0) return [true, $t];
  $st = cn_json_file(cn_post_status_file($member), []);
  $times = [];
  foreach (cn_post_history($member, 400) as $p) {
    if (!empty($p['cancelled']) || ($skipJob !== '' && ($p['job_id'] ?? '') === $skipJob)) continue;
    if (!in_array($platform, (array)($p['platforms'] ?? []), true)) continue;
    if ((int)($p['set'] ?? 1) !== $set) continue;   // limits are per account
    if (in_array($platform, (array)($p['draft'] ?? []), true) !== $draft) continue;   // drafts are counted separately
    $res = $st[$p['request_id'] ?? ''] ?? null;
    if ($res && !empty($res['final'])) {
      $mine = array_values(array_filter((array)$res['results'], fn($r) => ($r['platform'] ?? '') === $platform));
      if ($mine && !$mine[0]['ok']) continue;   // refused: doesn't count toward the limit
    }
    $times[] = (int)(($p['scheduled'] ?? 0) ?: $p['at']);
  }
  sort($times);
  $fits = function (int $x) use ($times, $cap): bool {
    $all = $times; $all[] = $x; sort($all);
    foreach (array_merge([$x], array_filter($times, fn($s) => $s > $x && $s < $x + 86400)) as $end) {
      if (count(array_filter($all, fn($y) => $y > $end - 86400 && $y <= $end)) > $cap) return false;
    }
    return true;
  };
  if ($fits($t)) return [true, $t];
  foreach ($times as $y) { $c = $y + 86400 + 60; if ($c > $t && $fits($c)) return [false, $c]; }
  return [false, $t + 86400];
}
function cn_post_history(array $member, int $n = 20): array {
  $f = cn_dir('posts') . '/' . preg_replace('/[^A-Za-z0-9_]/', '', cn_data_id($member)) . '.jsonl';
  if (!is_file($f)) return [];
  $lines = array_slice(file($f, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES), -$n);
  $out = array_reverse(array_values(array_filter(array_map(fn($l) => json_decode($l, true), $lines))));
  // Scheduled posts the member moved or cancelled later (the log itself is append-only).
  $ch = cn_json_file(cn_post_changes_file($member), []);
  if ($ch) foreach ($out as &$p) {
    $c = $ch[(string)($p['job_id'] ?? '')] ?? null;
    if (!$c || ($p['job_id'] ?? '') === '') continue;
    if (!empty($c['scheduled'])) $p['scheduled'] = (int)$c['scheduled'];
    if (!empty($c['cancelled'])) $p['cancelled'] = (int)$c['cancelled'];
  }
  unset($p);
  return $out;
}
/** ~/clipnow-data/posts/<id>.changes.json: {job_id: {scheduled: new time} | {cancelled: when}}. */
function cn_post_changes_file(array $member): string { return cn_dir('posts') . '/' . preg_replace('/[^A-Za-z0-9_]/', '', cn_data_id($member)) . '.changes.json'; }
function cn_post_change(array $member, string $jobId, array $change): void {
  $f = cn_post_changes_file($member);
  $h = fopen($f . '.lock', 'c'); if ($h) flock($h, LOCK_EX);
  $ch = cn_json_file($f, []);
  $ch[$jobId] = $change + ['at' => time()];
  file_put_contents($f, json_encode($ch, JSON_UNESCAPED_SLASHES), LOCK_EX); @chmod($f, 0600);
  if ($h) { flock($h, LOCK_UN); fclose($h); }
}

/* ---------- Update-payment link ---------- */

function cn_billing_link(array $sub, int $days = 30): string {
  $exp = time() + $days * 86400;
  $data = $sub['customer_id'] . '|' . $sub['id'] . '|' . $exp;
  $sig = hash_hmac('sha256', $data, cn_config()['secret']);
  return CN_SITE . '/billing.php?' . http_build_query(['c' => $sub['customer_id'], 's' => $sub['id'], 'e' => $exp, 't' => $sig]);
}

function cn_check_billing_link(string $c, string $s, string $e, string $t): bool {
  if (!ctype_digit($e) || (int)$e < time()) return false;
  $sig = hash_hmac('sha256', "$c|$s|$e", cn_config()['secret']);
  return hash_equals($sig, $t);
}

/* ---------- Notices ---------- */

function cn_notice_email(array $sub): array {
  $name = trim(explode(' ', $sub['name'])[0] ?? '') ?: 'there';
  $due = $sub['due_cents'] > 0 ? cn_money($sub['due_cents'], $sub['currency']) : cn_money($sub['cents'], $sub['currency']);
  $link = cn_billing_link($sub);
  $subject = 'Action needed: update your payment for ' . CN_BRAND . ' ' . $sub['plan'];
  $body = "Hi $name,\n\n"
    . "We couldn't process the payment of $due for your " . CN_BRAND . " {$sub['plan']} membership. "
    . "Your card may have expired or been declined.\n\n"
    . "To keep your membership active, please update your payment details here:\n$link\n\n"
    . "It takes about a minute. Once your payment goes through, nothing else changes.\n\n"
    . "If you have questions, just reply to this email.\n\n"
    . "Thanks,\nThe " . CN_BRAND . " team\n" . CN_SITE . "\n";
  return [$subject, $body];
}

/** The HTML version of an email: the ClipNow logo on top, the text as paragraphs, and the
 *  first link that sits on a line of its own shown as a green button labelled $button. */
function cn_mail_html(string $subject, string $body, string $button = 'Open link'): string {
  $e = fn($s) => htmlspecialchars($s, ENT_QUOTES, 'UTF-8');
  $logo = CN_SITE . '/brand/clipnow-logo-on-light.png';
  $paras = preg_split("/\n\s*\n/", trim($body)); $html = ''; $buttoned = false;
  foreach ($paras as $p) {
    $lines = explode("\n", $p); $out = [];
    foreach ($lines as $ln) {
      $ln = trim($ln);
      if (!$buttoned && preg_match('#^https?://\S+$#', $ln)) {
        $buttoned = true;
        if ($out) { $html .= '<p style="margin:0 0 16px">' . implode('<br>', $out) . '</p>'; $out = []; }
        $html .= '<table role="presentation" cellpadding="0" cellspacing="0" style="margin:6px 0 10px"><tr><td style="border-radius:10px;background:#31C971">'
          . '<a href="' . $e($ln) . '" style="display:inline-block;padding:13px 26px;font:700 16px -apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;color:#06230F;text-decoration:none;border-radius:10px">' . $e($button) . '</a></td></tr></table>'
          . '<p style="margin:0 0 18px;font-size:12.5px;color:#7A857A;word-break:break-all">Or copy this link: <a href="' . $e($ln) . '" style="color:#1E9E55">' . $e($ln) . '</a></p>';
        continue;
      }
      $out[] = preg_replace_callback('#https?://[^\s<]+#', fn($m) => '<a href="' . $m[0] . '" style="color:#1E9E55">' . $m[0] . '</a>', $e($ln));
    }
    if ($out) $html .= '<p style="margin:0 0 16px">' . implode('<br>', $out) . '</p>';
  }
  return '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' . $e($subject) . '</title></head>'
    . '<body style="margin:0;padding:0;background:#F2F5F2">'
    . '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#F2F5F2"><tr><td align="center" style="padding:28px 14px">'
    . '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;background:#ffffff;border-radius:16px;border:1px solid #E1E7E1">'
    . '<tr><td style="padding:26px 30px 8px"><a href="' . $e(CN_SITE) . '"><img src="' . $e($logo) . '" width="150" height="41" alt="ClipNow" style="display:block;border:0;width:150px;height:auto"></a></td></tr>'
    . '<tr><td style="padding:14px 30px 12px;font:16px/1.6 -apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;color:#1B211B">' . $html . '</td></tr>'
    . '</table>'
    . '<p style="margin:16px 0 0;font:12px/1.5 -apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;color:#8A948A">ClipNow · <a href="' . $e(CN_SITE) . '" style="color:#8A948A">clipnow.vip</a></p>'
    . '</td></tr></table></body></html>';
}

/** Sends an email as plain text plus an HTML version with the ClipNow logo. */
function cn_send_mail(string $to, string $subject, string $body, string $button = 'Open link'): bool {
  $c = cn_config();
  $html = cn_mail_html($subject, $body, $button);
  if (getenv('CLIPNOW_MAIL_FILE')) { // local testing: write instead of sending
    file_put_contents(getenv('CLIPNOW_MAIL_FILE'), "To: $to\nSubject: $subject\n\n$body\n-----\n", FILE_APPEND);
    file_put_contents(getenv('CLIPNOW_MAIL_FILE') . '.html', $html);
    return true;
  }
  $from = $c['from_email'];
  $b = 'cn-' . bin2hex(random_bytes(12));
  $headers = [
    'From' => sprintf('%s <%s>', $c['from_name'], $from),
    'Reply-To' => $c['reply_to'] ?: $from,
    'MIME-Version' => '1.0',
    'Content-Type' => 'multipart/alternative; boundary="' . $b . '"',
  ];
  $msg = "This is a multi-part message in MIME format.\r\n\r\n"
    . "--$b\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n" . chunk_split(base64_encode($body)) . "\r\n"
    . "--$b\r\nContent-Type: text/html; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n" . chunk_split(base64_encode($html)) . "\r\n"
    . "--$b--\r\n";
  $enc = '=?UTF-8?B?' . base64_encode($subject) . '?=';
  $t0 = microtime(true);
  // Fast path: Resend's API hands the message straight to the inbox provider (seconds, not minutes).
  if (($c['resend_key'] ?? '') !== '') {
    [$ok, $err, $rid] = cn_resend_send($c, $to, $subject, $body, $html);
    cn_mail_log($to, $subject, 'resend', $ok, $t0, $err, $rid);
    if ($ok) return true;
  }
  // Fallback: the web host's mail queue (can take minutes on shared hosting).
  $ok = mail($to, $enc, $msg, $headers, '-f' . $from);
  cn_mail_log($to, $subject, 'server', $ok, $t0, $ok ? '' : 'mail() refused the message');
  return $ok;
}

/** Send one email through Resend (resend.com). Returns [ok, error, Resend's email id]. */
function cn_resend_send(array $c, string $to, string $subject, string $text, string $html): array {
  $base = getenv('CLIPNOW_RESEND_BASE') ?: 'https://api.resend.com';
  $payload = ['from' => sprintf('%s <%s>', $c['from_name'], $c['from_email']), 'to' => [$to], 'subject' => $subject, 'text' => $text, 'html' => $html];
  if (($c['reply_to'] ?? '') !== '') $payload['reply_to'] = $c['reply_to'];
  $ch = curl_init($base . '/emails');
  curl_setopt_array($ch, [
    CURLOPT_RETURNTRANSFER => true, CURLOPT_POST => true, CURLOPT_TIMEOUT => 12, CURLOPT_CONNECTTIMEOUT => 5,
    CURLOPT_HTTPHEADER => ['Authorization: Bearer ' . $c['resend_key'], 'Content-Type: application/json', 'User-Agent: ClipNow'],
    CURLOPT_POSTFIELDS => json_encode($payload, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE),
  ]);
  $res = curl_exec($ch); $code = curl_getinfo($ch, CURLINFO_HTTP_CODE); $cerr = curl_error($ch); curl_close($ch);
  if ($res === false) return [false, "Couldn't reach Resend: $cerr", ''];
  $j = json_decode((string)$res, true);
  if ($code >= 200 && $code < 300 && !empty($j['id'])) return [true, '', (string)$j['id']];
  return [false, 'Resend: ' . (is_array($j) ? ($j['message'] ?? $j['error'] ?? "HTTP $code") : "HTTP $code"), ''];
}

/**
 * What happened to an email after Resend took it: 'delivered', 'bounced', 'complained' (marked as spam),
 * 'delivery_delayed', 'sent' (still on its way) and so on, or '' if unknown. Final answers are cached;
 * others are re-checked at most once a minute.
 */
function cn_resend_status(string $id): string {
  if (!preg_match('/^[A-Za-z0-9-]{8,80}$/', $id)) return '';
  $cache = cn_read('mail-status.json', []);
  $hit = $cache[$id] ?? null;
  $final = ['delivered', 'bounced', 'complained', 'failed', 'canceled'];
  if ($hit && (in_array($hit['s'], $final, true) || time() - $hit['t'] < 60)) return $hit['s'];
  $c = cn_config(); if (($c['resend_key'] ?? '') === '') return $hit['s'] ?? '';
  $ch = curl_init((getenv('CLIPNOW_RESEND_BASE') ?: 'https://api.resend.com') . '/emails/' . $id);
  curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 6, CURLOPT_CONNECTTIMEOUT => 4,
    CURLOPT_HTTPHEADER => ['Authorization: Bearer ' . $c['resend_key'], 'User-Agent: ClipNow']]);
  $res = curl_exec($ch); $code = curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
  $j = $res !== false && $code === 200 ? json_decode((string)$res, true) : null;
  $st = is_array($j) ? (string)($j['last_event'] ?? '') : '';
  if ($st === '') return $hit['s'] ?? '';
  $cache[$id] = ['s' => $st, 't' => time()];
  if (count($cache) > 300) $cache = array_slice($cache, -200, null, true);
  cn_write('mail-status.json', $cache);
  return $st;
}

/** Keep a short record of each email sent (how, how long, any error) for the admin Settings page. */
function cn_mail_log(string $to, string $subject, string $via, bool $ok, float $t0, string $err, string $rid = ''): void {
  if (!is_dir(CN_DATA)) mkdir(CN_DATA, 0700, true);
  $at = strpos($to, '@'); $masked = $at > 2 ? substr($to, 0, 2) . str_repeat('•', min(6, $at - 2)) . substr($to, $at) : $to;
  $e = ['at' => time(), 'to' => $masked, 'subject' => mb_substr($subject, 0, 80), 'via' => $via, 'ok' => $ok, 'ms' => (int)round((microtime(true) - $t0) * 1000)];
  if ($err !== '') $e['error'] = mb_substr($err, 0, 200);
  if ($rid !== '') $e['rid'] = $rid;
  $p = CN_DATA . '/mail-log.jsonl';
  file_put_contents($p, json_encode($e, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE) . "\n", FILE_APPEND | LOCK_EX);
  if (filesize($p) > 400000) { $lines = array_slice(file($p), -500); file_put_contents($p, implode('', $lines), LOCK_EX); }
}

function cn_mail_recent(int $n = 15): array {
  $p = CN_DATA . '/mail-log.jsonl';
  if (!is_file($p)) return [];
  $lines = array_slice(file($p, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES), -$n);
  return array_reverse(array_values(array_filter(array_map(fn($l) => json_decode($l, true), $lines))));
}

/** Send one late-payment notice and record it. $how is 'auto' or 'manual'. */
function cn_send_notice(array $sub, string $how): array {
  if ($sub['email'] === '') {
    cn_log(['sub' => $sub['id'], 'email' => '', 'how' => $how, 'ok' => false, 'error' => 'customer has no email']);
    return [false, 'This customer has no email address in Stripe.'];
  }
  [$subject, $body] = cn_notice_email($sub);
  $ok = cn_send_mail($sub['email'], $subject, $body, 'Update my payment');
  $state = cn_read('notices.json', []);
  $st = $state[$sub['id']] ?? ['first_seen' => time(), 'sent' => []];
  if ($ok) $st['sent'][] = time();
  $state[$sub['id']] = $st;
  cn_write('notices.json', $state);
  cn_log(['sub' => $sub['id'], 'email' => $sub['email'], 'plan' => $sub['plan'], 'how' => $how, 'ok' => $ok] + ($ok ? [] : ['error' => 'mail() refused the message']));
  return [$ok, $ok ? "Notice sent to {$sub['email']}." : "The server couldn't send the email to {$sub['email']}."];
}

/**
 * The automatic run: send each late membership the next notice on the schedule
 * (by default the day it goes late, then 3 and 7 days later), at most one a day.
 * Memberships that are no longer late are forgotten, so a later lapse starts over.
 */
function cn_run_auto(array $subs, bool $force = false): array {
  $c = cn_config();
  $report = ['checked' => 0, 'sent' => 0, 'failed' => 0, 'no_email' => 0, 'skipped' => !$c['auto_notices'] && !$force];
  if ($report['skipped']) return $report;
  $state = cn_read('notices.json', []);
  $lateIds = [];
  $now = time();
  foreach ($subs as $sub) {
    if (!$sub['late']) continue;
    $lateIds[$sub['id']] = true;
    $report['checked']++;
    if ($sub['email'] === '') { $report['no_email']++; continue; }
    $st = $state[$sub['id']] ?? ['first_seen' => $now, 'sent' => []];
    if (!isset($state[$sub['id']])) { $state[$sub['id']] = $st; cn_write('notices.json', $state); }
    $n = count($st['sent']);
    $schedule = $c['schedule'];
    if ($n >= count($schedule)) continue;
    $dueAt = $st['first_seen'] + (int)$schedule[$n] * 86400;
    $last = $n ? end($st['sent']) : 0;
    if ($now < $dueAt || ($last && $now - $last < 20 * 3600)) continue;
    [$ok] = cn_send_notice($sub, 'auto');
    $report[$ok ? 'sent' : 'failed']++;
    $state = cn_read('notices.json', []);
  }
  foreach (array_keys($state) as $id) if (!isset($lateIds[$id])) unset($state[$id]);
  cn_write('notices.json', $state);
  $fresh = cn_config();
  $fresh['last_auto_run'] = $now;
  cn_save_config($fresh);
  return $report;
}

/* ---------- Campaigns (Platinum only) ----------
 * A Platinum creator posts a campaign: their content, a rate per 1,000 views and an optional
 * budget. Other Platinum members join it, post clips, and report each post's views with a
 * screenshot. The creator approves the views and pays clippers directly (ClipNow never holds
 * money). Stored in ~/clipnow-data/campaigns/<id>.json; screenshots in campaign-shots/.
 */
const CN_CAMP_PLATFORMS = ['tiktok' => 'TikTok', 'youtube' => 'YouTube Shorts', 'instagram' => 'Instagram Reels', 'facebook' => 'Facebook Reels', 'snapchat' => 'Snapchat', 'x' => 'X'];
const CN_CAMP_SHOT_BYTES = 6 * 1048576;

/** Creating campaigns is for Platinum and Corporate (Corporate includes everything in Platinum). */
function cn_is_platinum(?array $m): bool { return $m !== null && !empty($m['active']) && in_array($m['plan_key'] ?? '', ['agency', 'corporate'], true); }
/** Browsing and joining campaigns is for every paying member (Silver, Gold, Platinum, Corporate). */
function cn_camp_can_join(?array $m): bool { return $m !== null && !empty($m['active']) && cn_data_id($m) !== ''; }

/** New campaigns a member may still create this calendar month: null = unlimited (Corporate), else 0-3 (Platinum). */
const CN_PLATINUM_CAMPAIGNS_PER_MONTH = 3;
function cn_camp_quota(array $m): array {
  if (($m['plan_key'] ?? '') === 'corporate') return ['limit' => null, 'used' => 0, 'left' => null, 'resets' => 0];
  $me = strtolower((string)$m['email']);
  $start = mktime(0, 0, 0, (int)date('n'), 1, (int)date('Y'));
  $used = 0;
  foreach (cn_camp_all() as $c) if ($c['owner'] === $me && (int)$c['created'] >= $start) $used++;
  // Campaigns deleted since still count, so deleting doesn't free up a slot.
  $log = cn_read('campaign-starts.json', []);
  $mine = array_values(array_filter($log[$me] ?? [], fn($t) => $t >= $start));
  $used = max($used, count($mine));
  return ['limit' => CN_PLATINUM_CAMPAIGNS_PER_MONTH, 'used' => $used, 'left' => max(0, CN_PLATINUM_CAMPAIGNS_PER_MONTH - $used),
    'resets' => mktime(0, 0, 0, (int)date('n') + 1, 1, (int)date('Y'))];
}
function cn_camp_note_start(string $email): void {
  $log = cn_read('campaign-starts.json', []);
  $cut = time() - 62 * 86400;
  $log[$email] = array_values(array_filter($log[$email] ?? [], fn($t) => $t > $cut));
  $log[$email][] = time();
  cn_write('campaign-starts.json', $log);
}
function cn_camp_id_ok($id): bool { return is_string($id) && (bool)preg_match('/^c[a-z0-9]{12}$/', $id); }
function cn_camp_new_id(): string { return 'c' . substr(bin2hex(random_bytes(8)), 0, 12); }
function cn_camp_file(string $id): string { return cn_dir('campaigns') . '/' . $id . '.json'; }
function cn_camp_load(string $id): ?array { return cn_camp_id_ok($id) ? cn_json_file(cn_camp_file($id), null) : null; }

/** Every campaign, newest first. */
function cn_camp_all(): array {
  $out = [];
  foreach (glob(cn_dir('campaigns') . '/c*.json') ?: [] as $f) { $c = cn_json_file($f, null); if ($c) $out[] = $c; }
  usort($out, fn($a, $b) => ($b['created'] ?? 0) <=> ($a['created'] ?? 0));
  return $out;
}

/** Change a campaign under a file lock. $fn gets the campaign by reference; return a string to refuse. */
function cn_camp_update(string $id, callable $fn): array {
  if (!cn_camp_id_ok($id)) throw new InvalidArgumentException('That campaign doesn\'t exist.');
  $f = cn_camp_file($id);
  if (!is_file($f)) throw new InvalidArgumentException('That campaign doesn\'t exist.');
  $h = fopen($f, 'c+');
  if (!$h || !flock($h, LOCK_EX)) throw new RuntimeException('Busy, please try again.');
  try {
    $c = json_decode((string)stream_get_contents($h), true);
    if (!is_array($c)) throw new RuntimeException('That campaign couldn\'t be read.');
    $err = $fn($c);
    if (is_string($err)) throw new InvalidArgumentException($err);
    $c['updated'] = time();
    ftruncate($h, 0); rewind($h);
    fwrite($h, json_encode($c, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES));
    fflush($h);
    return $c;
  } finally { flock($h, LOCK_UN); fclose($h); }
}

function cn_camp_create(array $c): array {
  $c['id'] = cn_camp_new_id();
  $f = cn_camp_file($c['id']);
  file_put_contents($f, json_encode($c, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES), LOCK_EX);
  chmod($f, 0600);
  return $c;
}

/** Approved views → money owed, in cents, for one clipper or (email '') everyone. */
function cn_camp_owed(array $c, string $email = ''): int {
  $views = 0;
  // approved_views stays counted while a clipper's updated views wait for review
  foreach ($c['submissions'] ?? [] as $s) if ($email === '' || $s['email'] === $email) $views += (int)($s['approved_views'] ?? 0);
  return (int)round($views * (int)$c['rate_cents'] / 1000);
}
function cn_camp_paid(array $c, string $email = ''): int {
  $paid = $c['paid'] ?? [];
  return $email === '' ? (int)array_sum($paid) : (int)($paid[$email] ?? 0);
}
/** Save a campaign cover image: resized to 1280px wide and re-saved as JPEG (strips anything hidden in the file). */
const CN_CAMP_IMG_BYTES = 8 * 1048576;
function cn_camp_save_image(string $id, string $tmp): string {
  $info = @getimagesize($tmp);
  if (!$info || !in_array($info[2], [IMAGETYPE_JPEG, IMAGETYPE_PNG, IMAGETYPE_WEBP], true)) throw new InvalidArgumentException('The cover must be a JPG, PNG or WebP image.');
  [$w, $h] = $info;
  if ($w < 300 || $h < 150) throw new InvalidArgumentException('That image is too small. Use one at least 300 pixels wide (1280 × 720 looks best).');
  $dest = cn_dir('campaign-images') . '/' . $id . '.jpg';
  if (function_exists('imagecreatetruecolor')) {
    $src = match ($info[2]) { IMAGETYPE_JPEG => @imagecreatefromjpeg($tmp), IMAGETYPE_PNG => @imagecreatefrompng($tmp), IMAGETYPE_WEBP => @imagecreatefromwebp($tmp), default => false };
    if (!$src) throw new InvalidArgumentException('That image couldn\'t be read. Try another file.');
    $nw = min(1280, $w); $nh = (int)round($h * $nw / $w);
    $out = imagecreatetruecolor($nw, $nh);
    imagefill($out, 0, 0, imagecolorallocate($out, 11, 13, 11));
    imagecopyresampled($out, $src, 0, 0, 0, 0, $nw, $nh, $w, $h);
    imagejpeg($out, $dest, 84);
    imagedestroy($src); imagedestroy($out);
  } else {
    if ($info[2] !== IMAGETYPE_JPEG) throw new InvalidArgumentException('Please upload a JPG image.');
    copy($tmp, $dest);
  }
  @chmod($dest, 0600);
  return basename($dest);
}

function cn_camp_log(array $entry): void {
  if (!is_dir(CN_DATA)) mkdir(CN_DATA, 0700, true);
  file_put_contents(CN_DATA . '/campaign-log.jsonl', json_encode(['at' => time()] + $entry, JSON_UNESCAPED_SLASHES) . "\n", FILE_APPEND | LOCK_EX);
}

/* ---------- Campaign posts: views tracked automatically ----------
 * When a clipper submits a post, it is linked to a clip in their My stats (the one ClipNow
 * posted, matched by link, or a new one added by link). The views job (every 5 minutes) reads
 * those clips, so the post's views update by themselves, like the Stats page. Posts ClipNow
 * can't read (accounts not connected in Auto-post) still use a typed-in count and screenshot.
 */
/** A post link reduced to compare: host without www/m, path without trailing slash, no query. */
function cn_url_key(string $url): string {
  $p = parse_url(trim($url)); if (!$p || empty($p['host'])) return '';
  $host = preg_replace('/^(www|m|vm|mobile)\./', '', strtolower($p['host']));
  return $host . rtrim((string)($p['path'] ?? ''), '/');
}
/** Find or add the clipper's Stats clip for this post. Returns ['clip' => id, 'auto' => bool, 'views' => int, 'checked' => int]. */
function cn_camp_track(array $m, string $campId, string $platform, string $url): array {
  $lock = cn_stats_lock($m);
  try {
    $s = cn_stats_load($m);
    cn_stats_import($m, $s);
    [$pf, $postId] = cn_stats_parse_url($url);
    $key = cn_url_key($url); $hit = -1;
    foreach ($s['clips'] as $i => $c) {
      if (!empty($c['hidden'])) continue;
      if (($c['url'] ?? '') !== '' && cn_url_key($c['url']) === $key) { $hit = $i; break; }
      if ($postId !== '' && ($c['post_id'] ?? '') === $postId && ($c['platform'] ?? '') === $pf) { $hit = $i; break; }
    }
    if ($hit < 0) {
      $auto = $postId !== '' && (string)(cn_config()['uploadpost_key'] ?? '') !== '';
      $s['clips'][] = ['id' => 'k' . bin2hex(random_bytes(6)), 'source' => 'manual', 'request_id' => '', 'platform' => $pf === 'other' ? $platform : $pf,
        'url' => mb_substr($url, 0, 500), 'post_id' => $postId, 'title' => '', 'views' => 0, 'likes' => null, 'comments' => null,
        'auto' => $auto, 'checked' => 0, 'error' => '', 'history' => [], 'campaign' => ['kind' => 'clipnow', 'id' => $campId], 'posted' => time() - 3600, 'created' => time()];
      $hit = count($s['clips']) - 1;
    } elseif (empty($s['clips'][$hit]['campaign'])) {
      $s['clips'][$hit]['campaign'] = ['kind' => 'clipnow', 'id' => $campId];   // so My stats shows it under the campaign
    }
    $c = $s['clips'][$hit];
    if (!empty($c['auto']) && !$c['checked']) { cn_stats_refresh($m, $s, 1, $c['id']); $c = $s['clips'][$hit]; }
    cn_stats_save($m, $s);
    return ['clip' => $c['id'], 'auto' => !empty($c['auto']), 'views' => (int)$c['views'], 'checked' => (int)$c['checked']];
  } finally { if ($lock) { flock($lock, LOCK_UN); fclose($lock); } }
}
/**
 * Copy tracked views into a campaign's posts. A post whose views grew goes back to "Waiting for review"
 * for the new views (already-approved views still count), the same as a clipper's manual update.
 * Returns true if anything changed.
 */
function cn_camp_sync(array &$c): bool {
  $changed = false; $stats = [];
  foreach ($c['submissions'] as &$s) {
    if (empty($s['clip']) || empty($s['data'])) continue;
    $stats[$s['data']] = $stats[$s['data']] ?? cn_stats_load(['data_id' => $s['data']]);
    $clip = null; foreach ($stats[$s['data']]['clips'] as $k) if ($k['id'] === $s['clip']) { $clip = $k; break; }
    $auto = $clip && empty($clip['hidden']) && !empty($clip['auto']);
    $was = [$s['auto'] ?? false, $s['tracked_at'] ?? 0, $s['tracked_error'] ?? '', $s['views']];
    $s['auto'] = $auto;
    if ($clip) { $s['tracked_at'] = (int)$clip['checked']; $s['tracked_error'] = (string)($clip['error'] ?? ''); }
    // Security (2026-11-23): only views ClipNow itself read from the platform ('auto') count as tracked,
    // never a number the clipper typed into My stats.
    $tracked = 0; foreach (array_reverse($clip['history'] ?? []) as $hh) if (($hh['how'] ?? '') === 'auto') { $tracked = (int)$hh['views']; break; }
    if ($auto && $tracked > (int)$s['views'] && $s['status'] !== 'rejected') {
      $s['views'] = $tracked; $s['updated'] = time();
      if ($s['status'] === 'approved' && $s['views'] > (int)$s['approved_views']) { $s['prev_status'] = 'approved'; $s['status'] = 'pending'; }
    }
    if ($was !== [$s['auto'], $s['tracked_at'] ?? 0, $s['tracked_error'] ?? '', $s['views']]) $changed = true;
  }
  unset($s);
  return $changed;
}
/** Run cn_camp_sync on every campaign that has tracked posts (from the views job). Returns how many changed. */
function cn_camp_sync_all(): int {
  $n = 0;
  foreach (cn_camp_all() as $c) {
    $has = false; foreach ($c['submissions'] ?? [] as $s) if (!empty($s['clip'])) { $has = true; break; }
    if (!$has) continue;
    $copy = $c; if (!cn_camp_sync($copy)) continue;
    $tell = false;
    try {
      cn_camp_update($c['id'], function (&$x) use (&$tell) {
        $was = array_column(array_filter($x['submissions'], fn($s) => $s['status'] === 'pending'), 'id');
        cn_camp_sync($x);
        $now = array_column(array_filter($x['submissions'], fn($s) => $s['status'] === 'pending'), 'id');
        if (array_diff($now, $was) && (int)($x['pushed_views_at'] ?? 0) < time() - 6 * 3600) { $tell = true; $x['pushed_views_at'] = time(); }
      });
      $n++;
    } catch (Throwable $e) {}
    if ($tell) cn_push_email($c['owner'], 'campaigns', ['title' => 'New views to review', 'tag' => 'camp-review-' . $c['id'], 'url' => '/campaigns#c=' . $c['id'],
      'body' => 'Posts in “' . mb_substr($c['title'], 0, 60) . '” have new views waiting for your approval.']);
  }
  return $n;
}

/* ---------- Trending paid campaigns (AI, Gold & Platinum) ----------
 * Once a day Claude searches the web for paid clipping campaigns that are running now and
 * returns the Top 10 through a strict "save_campaigns" tool. Saved to trending-campaigns.json.
 * Key: admin portal → Settings → Anthropic API key (config.json 'anthropic_key').
 */
const CN_AI_MODEL = 'claude-opus-5-5';
const CN_AI_MAX_SEARCHES = 8;

function cn_trending(): array { return cn_read('trending-campaigns.json', ['updated' => 0, 'items' => [], 'last_try' => 0, 'error' => '']); }
function cn_can_see_trending(?array $m): bool { return $m !== null && !empty($m['active']) && in_array($m['plan_key'] ?? '', ['pro', 'agency', 'corporate'], true); }

/** One Messages API call. Returns the decoded response or throws with Anthropic's error message. */
function cn_claude(array $body, array $betas = []): array {
  $key = (string)(cn_config()['anthropic_key'] ?? '');
  if ($key === '') throw new RuntimeException('Add your Anthropic API key in Settings first.');
  $h = ['Content-Type: application/json', 'x-api-key: ' . $key, 'anthropic-version: 2026-10-21'];
  if ($betas) $h[] = 'anthropic-beta: ' . implode(',', $betas);
  $ch = curl_init(getenv('CLIPNOW_ANTHROPIC_URL') ?: 'https://api.anthropic.com/v1/messages');   // the override is only for local tests
  curl_setopt_array($ch, [CURLOPT_POST => true, CURLOPT_HTTPHEADER => $h, CURLOPT_POSTFIELDS => json_encode($body, JSON_UNESCAPED_SLASHES),
    CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 280, CURLOPT_CONNECTTIMEOUT => 20]);
  $raw = curl_exec($ch); $code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE); $err = curl_error($ch); curl_close($ch);
  if ($raw === false) throw new RuntimeException('Couldn\'t reach Anthropic: ' . $err);
  $j = json_decode((string)$raw, true);
  if ($code >= 400 || !is_array($j)) {
    $msg = $j['error']['message'] ?? ('HTTP ' . $code);
    if ($code === 401) $msg = 'Anthropic says the API key is wrong. Paste it again in Settings.';
    if ($code === 429) $msg = 'Anthropic is busy or your API limit was reached. Try again later.';
    if ($code === 400 && stripos((string)$msg, 'credit') !== false) $msg = 'Your Anthropic account is out of credits. Add credits in the Anthropic Console → Billing.';
    throw new RuntimeException($msg);
  }
  return $j;
}

/** Ask Claude for today's Top 10 and save it. Returns the saved data (with 'error' set on failure). */
function cn_trending_run(): array {
  @set_time_limit(600);
  $old = cn_trending();
  $old['last_try'] = time();
  $item = ['type' => 'object', 'additionalProperties' => false,
    'required' => ['title', 'creator', 'platforms', 'pay', 'rate_usd_per_1k', 'budget', 'deadline', 'how_to_join', 'url', 'why_trending', 'confidence'],
    'properties' => [
      'title' => ['type' => 'string', 'description' => 'Campaign name as posted'],
      'creator' => ['type' => 'string', 'description' => 'Creator, streamer, brand or agency running it'],
      'platforms' => ['type' => 'array', 'items' => ['type' => 'string'], 'description' => 'Where clips must be posted, e.g. TikTok, YouTube Shorts, Instagram Reels'],
      'pay' => ['type' => 'string', 'description' => 'Pay terms in plain words, e.g. "$1.50 per 1,000 views, $500 cap per clipper"'],
      'rate_usd_per_1k' => ['type' => 'number', 'description' => 'Pay per 1,000 views in US dollars; 0 if not stated'],
      'budget' => ['type' => 'string', 'description' => 'Total or remaining budget if stated, else "Not stated"'],
      'deadline' => ['type' => 'string', 'description' => 'End date if stated, else "Not stated"'],
      'how_to_join' => ['type' => 'string', 'description' => 'One sentence: where and how a clipper joins'],
      'url' => ['type' => 'string', 'description' => 'The page where the campaign is posted (must be a page you found in search)'],
      'why_trending' => ['type' => 'string', 'description' => 'One short sentence on why it ranks here'],
      'confidence' => ['type' => 'string', 'enum' => ['high', 'medium', 'low'], 'description' => 'How sure you are the details are current and correct'],
    ]];
  $tools = [
    ['type' => 'web_search_20260209', 'name' => 'web_search', 'max_uses' => CN_AI_MAX_SEARCHES],
    ['name' => 'save_campaigns', 'strict' => true,
      'description' => 'Save the final ranked list of up to 10 paid clipping campaigns. Call this exactly once, at the end.',
      'input_schema' => ['type' => 'object', 'additionalProperties' => false, 'required' => ['campaigns'],
        'properties' => ['campaigns' => ['type' => 'array', 'items' => $item]]]],
  ];
  $today = gmdate('F j, Y');
  $prompt = "Today is $today. Find the 10 best paid clipping campaigns that are open right now: campaigns where a creator, streamer, podcaster, brand or agency pays clippers for views on short clips (TikTok, YouTube Shorts, Instagram Reels and similar), usually per 1,000 views.\n\n"
    . "Search public sources such as Whop Content Rewards listings, clipping agencies' public pages, and creators' public posts on X or Reddit announcing campaigns. Only include campaigns that appear to be open now and that a new clipper could join from a public page. Skip anything that looks expired, unpaid, a scam (asks clippers to pay, unrealistic rates), or that requires reposting content without the owner's permission.\n\n"
    . "Rank by what matters to a clipper: higher pay per 1,000 views, more budget left, newer, and from creators with real audiences. Use only details you saw on the source page; if something isn't stated, say \"Not stated\" (or 0 for the rate). Every url must be a page you actually found.\n\n"
    . "When you're done searching, call save_campaigns once with the ranked list (best first, at most 10).";
  $messages = [['role' => 'user', 'content' => $prompt]];
  $body = ['model' => CN_AI_MODEL, 'max_tokens' => 16000, 'output_config' => ['effort' => 'medium'],
    'tools' => $tools, 'tool_choice' => ['type' => 'auto'], 'fallbacks' => 'default', 'messages' => $messages];
  $searches = 0; $in = 0; $out = 0;
  try {
    for ($turn = 0; $turn < 5; $turn++) {
      $body['messages'] = $messages;
      $r = cn_claude($body, ['server-side-fallback-2026-07-01']);
      $in += (int)($r['usage']['input_tokens'] ?? 0) + (int)($r['usage']['cache_read_input_tokens'] ?? 0) + (int)($r['usage']['cache_creation_input_tokens'] ?? 0);
      $out += (int)($r['usage']['output_tokens'] ?? 0);
      $searches += (int)($r['usage']['server_tool_use']['web_search_requests'] ?? 0);
      $stop = $r['stop_reason'] ?? '';
      if ($stop === 'refusal') throw new RuntimeException('Claude declined the search this time. It will try again tomorrow.');
      foreach ($r['content'] ?? [] as $blk) {
        if (($blk['type'] ?? '') === 'tool_use' && ($blk['name'] ?? '') === 'save_campaigns') {
          $items = cn_trending_clean((array)($blk['input']['campaigns'] ?? []));
          if (!$items) throw new RuntimeException('The search finished but found no campaigns it could confirm. It will try again tomorrow.');
          $data = ['updated' => time(), 'last_try' => time(), 'items' => $items, 'error' => '', 'model' => $r['model'] ?? CN_AI_MODEL,
            'searches' => $searches, 'input_tokens' => $in, 'output_tokens' => $out,
            'cost_usd' => round($searches * 0.01 + $in * 4 / 1e6 + $out * 20 / 1e6, 2)];
          cn_write('trending-campaigns.json', $data);
          cn_camp_log(['event' => 'trending updated', 'count' => count($items), 'searches' => $searches, 'cost_usd' => $data['cost_usd']]);
          return $data;
        }
      }
      if ($stop === 'pause_turn') { $messages[] = ['role' => 'assistant', 'content' => $r['content']]; continue; }
      // Finished without saving: ask once more, plainly, for the tool call.
      $messages[] = ['role' => 'assistant', 'content' => $r['content']];
      $messages[] = ['role' => 'user', 'content' => 'Please call save_campaigns now with the campaigns you found.'];
    }
    throw new RuntimeException('The search didn\'t finish. It will try again tomorrow.');
  } catch (Throwable $e) {
    $old['error'] = $e->getMessage();
    cn_write('trending-campaigns.json', $old);
    cn_camp_log(['event' => 'trending failed', 'error' => $e->getMessage()]);
    return $old;
  }
}

/** Keep only well-formed items with a real web address; trim long text. */
function cn_trending_clean(array $list): array {
  $out = [];
  foreach ($list as $c) {
    if (!is_array($c)) continue;
    $url = trim((string)($c['url'] ?? ''));
    if (!filter_var($url, FILTER_VALIDATE_URL) || !preg_match('~^https?://~i', $url)) continue;
    $s = fn($k, $n) => mb_substr(trim((string)($c[$k] ?? '')), 0, $n);
    $out[] = ['title' => $s('title', 120), 'creator' => $s('creator', 80),
      'platforms' => array_slice(array_values(array_filter(array_map(fn($p) => mb_substr(trim((string)$p), 0, 40), (array)($c['platforms'] ?? [])))), 0, 6),
      'pay' => $s('pay', 160), 'rate' => max(0, min(1000, (float)($c['rate_usd_per_1k'] ?? 0))), 'budget' => $s('budget', 100), 'deadline' => $s('deadline', 60),
      'how_to_join' => $s('how_to_join', 240), 'url' => mb_substr($url, 0, 500), 'why' => $s('why_trending', 200),
      'confidence' => in_array($c['confidence'] ?? '', ['high', 'medium', 'low'], true) ? $c['confidence'] : 'low'];
    if (count($out) >= 10) break;
  }
  return $out;
}

/* ---------- My stats: views on members' clips ----------
 * ~/clipnow-data/stats/<customer>.json holds every clip a member tracks: clips ClipNow posted
 * (imported from the post log, request_id) and clips they add by link. Views come from
 * Upload-Post's per-post analytics where possible, otherwise the member types them in.
 * All members share one Upload-Post key, limited to 100 live analytics calls per 5 minutes,
 * so ClipNow keeps itself under 80 and refreshes each clip at most every 6 hours.
 */
const CN_STATS_REFRESH = 6 * 3600; // the slowest a clip ClipNow can read is checked (older clips: once a day)
/**
 * How often a clip's views are re-checked: new clips often, old ones rarely, so the shared
 * Upload-Post budget (about 960 live checks an hour) goes where views are still moving.
 * Clips on a member's open Stats page are checked twice as often.
 */
function cn_stats_interval(array $c, bool $watched = false): int {
  $age = time() - (int)($c['posted'] ?? $c['created'] ?? 0);
  $i = $age < 2 * 3600 ? 300 : ($age < 12 * 3600 ? 600 : ($age < 2 * 86400 ? 1800 : ($age < 7 * 86400 ? 7200 : ($age < 30 * 86400 ? 8 * 3600 : 86400))));
  return $watched ? max(300, intdiv($i, 2)) : $i;
}
function cn_stats_is_due(array $c, int $now, bool $watched = false): bool {
  return !empty($c['auto']) && empty($c['hidden']) && ($c['posted'] ?? 0) <= $now - 120 && (int)$c['checked'] < $now - cn_stats_interval($c, $watched);
}
/** Mark that the member has their Stats page open (checked twice as often for 10 minutes). */
function cn_stats_watching(array $m): void { @touch(cn_dir('stats') . '/' . preg_replace('/[^A-Za-z0-9_]/', '', cn_data_id($m)) . '.watch'); }
function cn_stats_is_watched(string $dataId): bool {
  $f = cn_dir('stats') . '/' . preg_replace('/[^A-Za-z0-9_]/', '', $dataId) . '.watch';
  return is_file($f) && filemtime($f) > time() - 600;
}
/** One writer at a time per member's stats file (the Stats page and the background job). */
function cn_stats_lock(array $m) {
  $h = fopen(cn_dir('stats') . '/' . preg_replace('/[^A-Za-z0-9_]/', '', cn_data_id($m)) . '.lock', 'c');
  if ($h) flock($h, LOCK_EX);
  return $h;
}
const CN_UP_ANALYTICS_PER_5MIN = 80;

function cn_stats_file(array $m): string { return cn_dir('stats') . '/' . preg_replace('/[^A-Za-z0-9_]/', '', cn_data_id($m)) . '.json'; }
function cn_stats_load(array $m): array { $s = cn_json_file(cn_stats_file($m), []); $s += ['clips' => [], 'imported' => []]; return $s; }
function cn_stats_save(array $m, array $s): void { file_put_contents(cn_stats_file($m), json_encode($s, JSON_UNESCAPED_SLASHES), LOCK_EX); }

/** Platform name and native post ID from a post link. */
function cn_stats_parse_url(string $url): array {
  $u = strtolower($url); $id = ''; $m = [];
  if (preg_match('~(youtube\.com|youtu\.be)~', $u)) { if (preg_match('~(?:shorts/|watch\?(?:.*&)?v=|youtu\.be/|live/|embed/)([\w-]{11})~i', $url, $m)) $id = $m[1]; return ['youtube', $id]; }
  if (str_contains($u, 'tiktok.com')) { if (preg_match('~/video/(\d+)~', $url, $m)) $id = $m[1]; return ['tiktok', $id]; }
  if (preg_match('~(^|//|\.)(x|twitter)\.com/~', $u)) { if (preg_match('~/status/(\d+)~', $url, $m)) $id = $m[1]; return ['x', $id]; }
  if (str_contains($u, 'instagram.com')) return ['instagram', ''];
  if (str_contains($u, 'facebook.com') || str_contains($u, 'fb.watch')) return ['facebook', ''];
  if (str_contains($u, 'snapchat.com')) return ['snapchat', ''];
  return ['other', ''];
}

/** Shared budget for live Upload-Post analytics calls. Returns true and books a call if one is free. */
function cn_up_analytics_slot(): bool {
  $f = CN_DATA . '/up-analytics-rate.json';
  if (!is_dir(CN_DATA)) mkdir(CN_DATA, 0700, true);
  $h = fopen($f, 'c+'); if (!$h) return false;
  flock($h, LOCK_EX);
  $hits = json_decode((string)stream_get_contents($h), true) ?: [];
  $hits = array_values(array_filter($hits, fn($t) => $t > time() - 300));
  $ok = count($hits) < CN_UP_ANALYTICS_PER_5MIN;
  if ($ok) $hits[] = time();
  ftruncate($h, 0); rewind($h); fwrite($h, json_encode($hits)); fflush($h);
  flock($h, LOCK_UN); fclose($h);
  return $ok;
}

/** Add clips ClipNow posted for this member that aren't tracked yet. */
function cn_stats_import(array $m, array &$s): void {
  $hist = cn_post_history($m, 200);
  // Clips imported before ClipNow kept the account set: fill it in from the post log.
  $setOf = []; foreach ($hist as $p) if (!empty($p['request_id'])) $setOf[(string)$p['request_id']] = max(1, (int)($p['set'] ?? 1));
  foreach ($s['clips'] as &$o) if (($o['source'] ?? '') === 'autopost' && !isset($o['set']) && isset($setOf[$o['request_id'] ?? ''])) $o['set'] = $setOf[$o['request_id']];
  unset($o);
  foreach ($hist as $p) {
    $rid = (string)($p['request_id'] ?? '');
    if ($rid === '' || isset($s['imported'][$rid]) || !empty($p['cancelled'])) continue;
    $s['imported'][$rid] = time();
    // Posted for a campaign: only the platforms that campaign pays for go to it.
    $cp = !empty($p['campaign']) ? (cn_camp_load((string)$p['campaign'])['platforms'] ?? []) : [];
    $ext = is_array($p['ext'] ?? null) ? $p['ext'] : null;   // Whop / outside campaign (api/outside.php)
    foreach ((array)($p['platforms'] ?? []) as $pf) {
      $forCamp = in_array((string)$pf, $cp, true);
      $forExt = $ext && (!$ext['platforms'] || in_array((string)$pf, $ext['platforms'], true));
      $s['clips'][] = ['id' => 'k' . bin2hex(random_bytes(6)), 'source' => 'autopost', 'request_id' => $rid, 'platform' => (string)$pf, 'set' => max(1, (int)($p['set'] ?? 1)),
        'url' => '', 'post_id' => '', 'title' => (string)($p['title'] ?? ''), 'views' => 0, 'likes' => null, 'comments' => null,
        'auto' => true, 'checked' => 0, 'error' => '', 'history' => [], 'campaign' => $forCamp ? ['kind' => 'clipnow', 'id' => (string)$p['campaign']] : ($forExt ? ['kind' => 'other', 'name' => (string)$ext['name'], 'rate_cents' => (int)$ext['rate_cents'], 'link' => (string)($ext['link'] ?? ''), 'source' => (string)($ext['source'] ?? 'other')] : null),
        'camp_submit' => $forCamp ? ['id' => (string)$p['campaign'], 'email' => (string)($p['camp_email'] ?? '')] : null,
        'posted' => (int)(($p['scheduled'] ?? 0) ?: ($p['at'] ?? time())), 'created' => time()];
    }
  }
}

/** Shares, saves and reach when the platform reports them (not every platform does). */
function cn_stats_extra(array &$c, array $pm): void {
  $map = ['shares' => ['shares', 'share_count'], 'saves' => ['saves', 'saved', 'bookmarks', 'favorites'], 'reach' => ['reach', 'impressions', 'accounts_reached']];
  foreach ($map as $k => $keys) {
    $c[$k] = null;
    foreach ($keys as $src) if (isset($pm[$src]) && is_numeric($pm[$src])) { $c[$k] = (int)$pm[$src]; break; }
  }
}
/** Views as the platform's own app shows them (Instagram Reels shared to Facebook count both). */
function cn_stats_views(array $pm): int { return (int)($pm['crossposted_views'] ?? $pm['views'] ?? 0); }

/** Record a new view count (keeps a short history for "gained since"). */
function cn_stats_set_views(array &$c, int $views, string $how): void {
  $c['views'] = max(0, $views);
  $last = end($c['history']) ?: null;
  if (!$last || $last['views'] !== $c['views'] || $last['at'] < time() - 20 * 3600) $c['history'][] = ['at' => time(), 'views' => $c['views'], 'how' => $how];
  if (count($c['history']) > 160) $c['history'] = array_slice($c['history'], -160); // ~13 h at 5-minute checks: enough for 'last hour' / 'last 24 h'
}

/**
 * Refresh up to $max clips from Upload-Post (oldest first). Clips posted through ClipNow are read by
 * request_id (one call covers every platform of that post); other clips on the member's connected
 * accounts by their platform post ID. Returns how many calls were made.
 */
function cn_stats_refresh(array $m, array &$s, int $max = 8, string $onlyId = ''): int {
  if ((string)(cn_config()['uploadpost_key'] ?? '') === '') return 0;
  $now = time(); $calls = 0; $done = [];
  $watched = cn_stats_is_watched(cn_data_id($m));
  $due = array_keys(array_filter($s['clips'], fn($c) => $onlyId === '' ? cn_stats_is_due($c, $now, $watched) : (!empty($c['auto']) && empty($c['hidden']) && $c['id'] === $onlyId && ($c['posted'] ?? 0) <= $now - 120)));
  usort($due, fn($a, $b) => $s['clips'][$a]['checked'] <=> $s['clips'][$b]['checked']);
  foreach ($due as $i) {
    if ($calls >= $max) break;
    $c = $s['clips'][$i];
    if ($c['source'] === 'autopost' && isset($done[$c['request_id']])) continue;
    if (!cn_up_analytics_slot()) break;
    $calls++;
    try {
      if ($c['source'] === 'autopost') {
        $done[$c['request_id']] = true;
        $r = cn_up('GET', '/uploadposts/post-analytics/' . rawurlencode($c['request_id']));
        foreach ($s['clips'] as &$o) {
          if (($o['request_id'] ?? '') !== $c['request_id']) continue;
          $pd = $r['platforms'][$o['platform']] ?? null;
          $o['checked'] = $now;
          if (!is_array($pd)) { $o['error'] = 'No stats from ' . $o['platform'] . ' yet.'; continue; }
          if (!empty($pd['post_url'])) $o['url'] = (string)$pd['post_url'];
          if (!empty($o['camp_submit']) && ($o['url'] ?? '') !== '') cn_camp_autosubmit($m, $o);
          if (!empty($pd['platform_post_id'])) $o['post_id'] = (string)$pd['platform_post_id'];
          if (isset($pd['post_metrics']['views'])) {
            $before = [(int)$o['views'], count($o['history'])];
            cn_stats_set_views($o, cn_stats_views($pd['post_metrics']), 'auto');
            cn_stats_milestone($m, $o, $before);
            $o['likes'] = isset($pd['post_metrics']['likes']) ? (int)$pd['post_metrics']['likes'] : null;
            $o['comments'] = isset($pd['post_metrics']['comments']) ? (int)$pd['post_metrics']['comments'] : null;
            cn_stats_extra($o, $pd['post_metrics']);
            $o['error'] = '';
          } else {
            $o['error'] = (string)($pd['post_metrics_error'] ?? (empty($pd['success']) ? 'This post didn’t publish.' : 'Views aren’t available for this post yet.'));
          }
        }
        unset($o);
      } else {
        $r = cn_up('GET', '/uploadposts/post-analytics', ['platform_post_id' => $c['post_id'], 'platform' => $c['platform'], 'user' => cn_up_username($m, max(1, (int)($c['set'] ?? 1)))]);
        $pd = $r['platforms'][$c['platform']] ?? null;
        $pm = is_array($pd) ? ($pd['post_metrics'] ?? null) : null;
        $s['clips'][$i]['checked'] = $now;
        if (is_array($pm) && isset($pm['views'])) {
          $before = [(int)$s['clips'][$i]['views'], count($s['clips'][$i]['history'])];
          cn_stats_set_views($s['clips'][$i], cn_stats_views($pm), 'auto');
          cn_stats_milestone($m, $s['clips'][$i], $before);
          $s['clips'][$i]['likes'] = isset($pm['likes']) ? (int)$pm['likes'] : null;
          $s['clips'][$i]['comments'] = isset($pm['comments']) ? (int)$pm['comments'] : null;
          cn_stats_extra($s['clips'][$i], $pm);
          $s['clips'][$i]['error'] = '';
        } else {
          $s['clips'][$i]['error'] = (string)($pd['post_metrics_error'] ?? 'Views aren’t available for this post. Type them in instead.');
        }
      }
    } catch (Throwable $e) {
      $code = $e->getCode();
      foreach ($s['clips'] as &$o) {
        if ($o['id'] !== $c['id'] && !($c['source'] === 'autopost' && ($o['request_id'] ?? '') === $c['request_id'])) continue;
        $o['checked'] = $now;
        // Posts on accounts that aren't connected can't be read automatically: switch them to typed-in views.
        if ($c['source'] !== 'autopost' && in_array($code, [400, 403, 404], true)) { $o['auto'] = false; $o['error'] = 'ClipNow can’t read this post automatically (it needs to be on an account you connected in Auto-post). Type its views in instead.'; }
        else $o['error'] = 'Couldn’t update the views right now. ClipNow will try again later.';
      }
      unset($o);
    }
  }
  return $calls;
}

/**
 * A clip posted with ClipNow for a campaign: add it to the campaign's posts (once its link is known),
 * tracked by ClipNow, waiting for the creator's review. Skipped if the campaign isn't open, doesn't pay
 * for that platform, or already has that link. Clears $clip['camp_submit'] when done or not possible.
 */
function cn_camp_autosubmit(array $m, array &$clip): void {
  $cs = $clip['camp_submit']; $email = strtolower((string)($cs['email'] ?? '')); $url = (string)$clip['url'];
  $clip['camp_submit'] = null;
  $c = cn_camp_load((string)($cs['id'] ?? ''));
  if (!$c || $email === '' || !isset($c['clippers'][$email]) || !in_array($clip['platform'], $c['platforms'] ?? [], true)) return;
  if (!empty($c['hidden']) || ($c['status'] ?? '') === 'closed' || (!empty($c['ends']) && $c['ends'] < time())
      || (!empty($c['budget_cents']) && cn_camp_owed($c) >= $c['budget_cents'])) return;
  $added = false;
  try {
    cn_camp_update($c['id'], function (&$c) use ($email, $url, $clip, $m, &$added) {
      $key = cn_url_key($url);
      foreach ($c['submissions'] as $s) if (cn_url_key($s['url']) === $key) return null;   // already there
      if (count(array_filter($c['submissions'], fn($s) => $s['email'] === $email)) >= 200) return null;
      $c['submissions'][] = ['id' => 's' . bin2hex(random_bytes(6)), 'email' => $email, 'platform' => $clip['platform'], 'url' => $url,
        'views' => (int)$clip['views'], 'shot' => '', 'status' => 'pending', 'approved_views' => 0, 'note' => '', 'created' => time(), 'updated' => time(),
        'clip' => $clip['id'], 'data' => cn_data_id($m), 'auto' => true, 'tracked_at' => (int)$clip['checked'], 'tracked_error' => '', 'by' => 'clipnow'];
      $added = true;
      return null;
    });
  } catch (Throwable $e) { return; }
  $clip['camp_submitted'] = time();
  if ($added) {
    $who = $c['clippers'][$email]['name'] ?? 'A clipper';
    try { cn_push_email($c['owner'], 'campaigns', ['title' => 'New post to review', 'tag' => 'camp-review-' . $c['id'], 'url' => '/campaigns#c=' . $c['id'],
      'body' => $who . ' posted to “' . mb_substr($c['title'], 0, 60) . '” on ' . (CN_CAMP_PLATFORMS[$clip['platform']] ?? $clip['platform']) . '.']); } catch (Throwable $e) {}
  }
}

/** A push when a clip passes 1K, 10K, 100K or 1M views (once per milestone; not for old clips seen the first time). */
const CN_VIEW_MILESTONES = [1000, 10000, 100000, 1000000];
function cn_stats_milestone(array $m, array &$c, array $before): void {
  [$old, $hist] = $before; $new = (int)$c['views']; $hit = 0;
  foreach (CN_VIEW_MILESTONES as $t) if ($old < $t && $new >= $t && $t > (int)($c['milestone'] ?? 0)) $hit = $t;
  if (!$hit) return;
  $c['milestone'] = $hit;
  if ($hist === 0 && (int)($c['posted'] ?? 0) < time() - 3 * 86400) return;   // an old clip just added: no news
  $names = ['tiktok' => 'TikTok', 'youtube' => 'YouTube', 'instagram' => 'Instagram', 'facebook' => 'Facebook', 'x' => 'X', 'threads' => 'Threads', 'snapchat' => 'Snapchat'];
  $what = trim((string)($c['title'] ?? '')) !== '' ? '“' . mb_substr(trim($c['title']), 0, 60) . '”' : 'Your clip';
  cn_push(cn_data_id($m), 'views', ['title' => 'Your clip hit ' . cn_short_num($hit) . ' views', 'tag' => 'views-' . $c['id'], 'url' => '/stats',
    'body' => $what . ' on ' . ($names[$c['platform']] ?? ucfirst((string)$c['platform'])) . ' just passed ' . number_format($hit) . ' views.']);
}

/**
 * Background view refresh, run every 5 minutes by admin/views-cron.php. Looks at every member's
 * tracked clips, picks the most overdue (by how far past their check interval they are), and
 * spends up to $budget live checks on them. Stops early if the shared budget runs out.
 * Returns ['members' => n, 'due' => n, 'checked' => n].
 */
function cn_stats_background(int $budget = 70): array {
  $now = time(); $cands = []; $mine = []; $members = 0;
  // Members who have used Stats, plus anyone who auto-posted (their clips are tracked from the start).
  $ids = array_map(fn($f) => basename($f, '.json'), glob(cn_dir('stats') . '/*.json') ?: []);
  foreach (glob(cn_dir('posts') . '/*.jsonl') ?: [] as $f) if (filemtime($f) > $now - 45 * 86400) $ids[] = basename($f, '.jsonl');
  foreach (array_unique($ids) as $id) {
    if ($id === '' || !preg_match('/^[A-Za-z0-9_]+$/', $id)) continue;
    $m = ['data_id' => $id]; $members++;
    $lock = cn_stats_lock($m);
    $s = cn_stats_load($m); $before = count($s['clips']);
    cn_stats_import($m, $s);                           // pick up clips posted since the page was last opened
    if (count($s['clips']) !== $before) cn_stats_save($m, $s);
    if ($lock) { flock($lock, LOCK_UN); fclose($lock); }
    $watched = cn_stats_is_watched($id); $seen = [];
    foreach ($s['clips'] as $c) {
      if (!cn_stats_is_due($c, $now, $watched)) continue;
      $key = $c['source'] === 'autopost' ? 'r:' . $c['request_id'] : 'c:' . $c['id'];
      if (isset($seen[$key])) continue; $seen[$key] = true;      // one check covers every platform of a post
      // Never-checked clips first (newest first), then by how far past their interval they are.
      $age = max(0, $now - (int)($c['posted'] ?? $now));
      $score = $c['checked'] ? ($now - (int)$c['checked']) / cn_stats_interval($c, $watched) : 1e9 - $age / 60;
      $mine[] = ['id' => $id, 'clip' => $c['id'], 'score' => $score];
    }
    // Members take turns: rank each member's clips, so everyone's most urgent clip goes before anyone's second.
    usort($mine, fn($a, $b) => $b['score'] <=> $a['score']);
    foreach ($mine as $rank => $x) $cands[] = $x + ['rank' => $rank];
    $mine = [];
  }
  usort($cands, fn($a, $b) => [$a['rank'], -$a['score']] <=> [$b['rank'], -$b['score']]);
  $checked = 0;
  foreach ($cands as $k) {
    if ($checked >= $budget) break;
    $m = ['data_id' => $k['id']];
    $lock = cn_stats_lock($m);
    $s = cn_stats_load($m);
    $n = cn_stats_refresh($m, $s, 1, $k['clip']);
    if ($n > 0) cn_stats_save($m, $s);
    if ($lock) { flock($lock, LOCK_UN); fclose($lock); }
    if ($n === 0) break;                               // shared budget used up for now
    $checked += $n;
  }
  return ['members' => $members, 'due' => count($cands), 'checked' => $checked];
}

/* ---------- Affiliate program ----------
 * Anyone can sign up (email link sign-in, separate from member accounts) and gets a link
 * clipnow.vip/?ref=CODE. The site remembers the code for 60 days and passes it to Stripe
 * checkout as client_reference_id "aff_CODE". Every 10 minutes (cn_aff_sync_if_stale) cn_aff_sync() matches completed
 * checkouts to affiliates and pays a commission on each new customer's first real payment (after any
 * trial, before tax), one time per sale, payable after a 30-day hold if not refunded (7 days 2026-11-27..29, 14 before).
 * Rate: 50%, or 100% of the first month during the launch bonus (see CN_AFF_BONUS_UNTIL).
 * Affiliates also get their own single-use 50% off the first payment on any plan (cn_aff_own_promo).
 * Payouts are made by the owner by Apple Pay or Zelle only (2026-12-08) and recorded in the admin portal.
 * Data: ~/clipnow-data/affiliates.json and referrals.json.
 */
const CN_AFF_RATE = 0.50;
const CN_AFF_HOLD_DAYS = 30;   // 30 days from 2026-11-29 (was 7); commissions already waiting keep their 7-day date
/* Launch bonus (Joseph, 2026-11-29): customers who sign up through a link before CN_AFF_BONUS_UNTIL earn the affiliate 100% of
 * the customer's first MONTH instead of 50% of the first payment. On a yearly plan, "one month" is the yearly payment / 10 (yearly
 * = 10 months' price), and the affiliate gets whichever is bigger, so nobody earns less than the standard 50%. Influencer partners
 * get the 100% first month always (not only during the bonus), then CN_INF_RATE of each payment in months 2-6. */
const CN_AFF_BONUS_RATE = 1.00;
const CN_AFF_BONUS_UNTIL = 1801458000;   // 2027-02-01 00:00 New York time (the bonus runs through January 31, 2027)
const CN_AFF_CORP_CAP = 15000;   // Corporate plan: first-payment commission capped at $150 (Joseph, 2026-11-29)
function cn_aff_bonus_on(int $t): bool { return $t < CN_AFF_BONUS_UNTIL; }
/** Commission on a referred customer's first payment ($base cents, before tax). */
function cn_aff_first_commission(int $base, bool $yearly, bool $influencer, int $signedUpAt, bool $corporate = false): int {
  $std = (int)round($base * CN_AFF_RATE);
  $c = (!$influencer && !cn_aff_bonus_on($signedUpAt)) ? $std : max($std, (int)round(($yearly ? (int)round($base / 10) : $base) * CN_AFF_BONUS_RATE));
  return $corporate ? min($c, CN_AFF_CORP_CAP) : $c;
}
/* Influencer partners (Joseph, 2026-11-29): affiliates the owner marks as influencers in the admin portal earn CN_INF_RATE of
 * EVERY payment a referred customer makes during the first CN_INF_DAYS after their first payment (about 6 months), not only the
 * first one. Same 7-day hold and refund check per payment. Applies to customers referred while the affiliate is an influencer
 * (and to their customers whose first payment was in the last 6 months when the owner turns it on). Everyone else: first payment only. */
const CN_INF_RATE = 0.50;
const CN_INF_RATE_CORP = 0.25;   // Corporate plan renewals, months 2-6 (Joseph, 2026-11-29)
const CN_INF_DAYS = 183;
function cn_aff_is_influencer(array $a): bool { return !empty($a['influencer']); }
const CN_AFF_COOKIE = 'cn_aff';

/** Read-modify-write a JSON file in ~/clipnow-data under a lock. $fn gets the data by reference. */
function cn_locked(string $file, callable $fn) {
  if (!is_dir(CN_DATA)) mkdir(CN_DATA, 0700, true);
  $h = fopen(CN_DATA . '/' . $file, 'c+');
  if (!$h || !flock($h, LOCK_EX)) throw new RuntimeException('Busy, please try again.');
  try {
    $d = json_decode((string)stream_get_contents($h), true) ?: [];
    $r = $fn($d);
    ftruncate($h, 0); rewind($h); fwrite($h, json_encode($d, JSON_UNESCAPED_SLASHES)); fflush($h);
    @chmod(CN_DATA . '/' . $file, 0600);
    return $r;
  } finally { flock($h, LOCK_UN); fclose($h); }
}
/* ---------- Coming-soon mode ----------
 * The site is live only while the file "site-live.on" sits next to index.html. Without it,
 * .htaccess shows coming-soon.html on the public pages (admin, API and policy pages keep working).
 * The file isn't part of the code, so deploying never switches the site on or off.
 * Browsers with the cn_preview=1 cookie (set from the admin portal) still see the real site. */
function cn_site_flag(): string { return dirname(__DIR__) . '/site-live.on'; }
function cn_site_live(): bool { return is_file(cn_site_flag()); }
/** Delete files that are no longer needed: rate-limit counters older than 2 days, sign-in links and codes
 * older than 2 days, sessions untouched for longer than a session lasts. Runs at most once an hour. */
function cn_cleanup_files(): void {
  $mark = CN_DATA . '/cleanup.last';
  if (is_file($mark) && filemtime($mark) > time() - 3600) return;
  touch($mark);
  $ttl = ['rate' => 2 * 86400, 'logins' => 2 * 86400, 'aff-logins' => 2 * 86400,
          'sessions' => (CN_SESSION_DAYS + 1) * 86400, 'aff-sessions' => (CN_SESSION_DAYS + 1) * 86400];
  foreach ($ttl as $dir => $age) {
    $d = CN_DATA . '/' . $dir;
    if (!is_dir($d)) continue;
    foreach (new DirectoryIterator($d) as $f) {
      if (!$f->isFile() || $f->getMTime() > time() - $age) continue;
      @unlink($f->getPathname());   // the .lock files beside them too
    }
  }
}

/** Add the clicks saved in aff-clicks.jsonl to each affiliate's total, then start a fresh file. */
function cn_aff_fold_clicks(): void {
  $p = CN_DATA . '/aff-clicks.jsonl';
  if (!is_file($p) || filesize($p) === 0) return;
  $w = $p . '.' . bin2hex(random_bytes(4));
  if (!@rename($p, $w)) return;   // another request is folding right now
  usleep(200000);                  // let any append that opened the old file finish
  $n = array_count_values(file($w, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES));
  cn_locked('affiliates.json', function (&$d) use ($n) {
    foreach ($n as $code => $k) { $id = $d['codes'][$code] ?? null; if ($id) $d['by_id'][$id]['clicks'] = (int)($d['by_id'][$id]['clicks'] ?? 0) + $k; }
  });
  @unlink($w);
}

function cn_waitlist(): array {
  $d = cn_read('waitlist.json', []);   // the older list, plus everyone added since (2026-12-01) in waitlist.jsonl
  $p = CN_DATA . '/waitlist.jsonl';
  if (is_file($p)) foreach (file($p, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES) as $l) {
    $j = json_decode($l, true);
    if (is_array($j) && isset($j['e']) && !isset($d[$j['e']])) $d[(string)$j['e']] = (int)($j['t'] ?? 0);
  }
  arsort($d); return $d;
}

/** The affiliate's own single-use "50% off the first payment on any plan" code (Joseph, 2026-11-27).
 *  Made on their first dashboard visit and kept in affiliates.json; ['code' => '', 'used' => false] if Stripe is unreachable. */
function cn_aff_own_promo(array $a): array {
  $p = $a['own_promo'] ?? null;
  if (!$p) {
    $pc = cn_create_promo_code(50, 'Affiliate member discount: ' . $a['email'] . ' (' . $a['code'] . ')', ['restrictions' => ['first_time_transaction' => 'true']]);   // first-time customers only (2026-12-31)
    $p = ['id' => $pc['id'], 'code' => $pc['code'], 'created' => time()];
    cn_locked('affiliates.json', function (&$d) use ($a, $p) { if (isset($d['by_id'][$a['id']])) $d['by_id'][$a['id']]['own_promo'] = $p; });
  }
  $used = false;
  try { $used = (int)(cn_stripe('GET', '/v1/promotion_codes/' . rawurlencode($p['id']))['times_redeemed'] ?? 0) > 0; } catch (Throwable $e) {}
  return ['code' => $p['code'], 'used' => $used];
}
function cn_affs(): array { $d = cn_read('affiliates.json', []); return $d + ['by_id' => [], 'codes' => [], 'emails' => []]; }
function cn_refs(): array { return cn_read('referrals.json', []); }

/** Find or create an affiliate for this email. */
function cn_aff_join(string $email, string $name, string $want = ''): array {
  $email = strtolower(trim($email));
  $S = cn_store_affs();   // one code on every site (2026-12-08): a new code must be free in the store program too
  return cn_locked('affiliates.json', function (&$d) use ($email, $name, $want, $S) {
    $d += ['by_id' => [], 'codes' => [], 'emails' => []];
    if (isset($d['emails'][$email])) return $d['by_id'][$d['emails'][$email]];
    $base = substr(preg_replace('/[^a-z0-9]/', '', strtolower($name !== '' ? $name : explode('@', $email)[0])), 0, 13) ?: 'clip';
    if (preg_match('/^[a-z0-9]{4,16}$/', $want) && !isset($d['codes'][$want])) $code = $want;   // their store code
    else do { $code = $base . random_int(10, 999); } while (isset($d['codes'][$code]) || isset($S[strtoupper($code)]));
    $id = 'a' . bin2hex(random_bytes(6));
    $d['by_id'][$id] = ['id' => $id, 'email' => $email, 'name' => $name, 'code' => $code, 'handle' => '', 'created' => time(), 'status' => 'active', 'clicks' => 0, 'paid_cents' => 0, 'payouts' => []];
    $d['codes'][$code] = $id; $d['emails'][$email] = $id;
    return $d['by_id'][$id];
  });
}
function cn_aff_send_link(array $a): bool {
  $token = cn_token();
  file_put_contents(cn_token_file('aff-logins', $token), json_encode(['id' => $a['id'], 'exp' => time() + CN_LINK_MINUTES * 60]), LOCK_EX);
  $link = CN_SITE . '/api/affiliate.php?t=' . $token;
  $hi = trim(explode(' ', (string)$a['name'])[0] ?? '') ?: 'there';
  return cn_send_mail($a['email'], 'Your ' . CN_BRAND . ' affiliate sign-in link',
    "Hi $hi,\n\nTap the link below to open your " . CN_BRAND . " affiliate dashboard:\n$link\n\nIt works once and expires in " . CN_LINK_MINUTES . " minutes. If you didn't ask for it, you can ignore this email.\n\nThanks,\nThe " . CN_BRAND . " team\n" . CN_SITE . "\n", 'Open my affiliate dashboard');
}
function cn_aff_use_link(string $token): ?string {
  if (!preg_match('/^[A-Za-z0-9_-]{30,}$/', $token)) return null;
  $f = cn_token_file('aff-logins', $token); $j = cn_json_file($f, null);
  if (is_file($f)) unlink($f);
  return ($j && ($j['exp'] ?? 0) >= time()) ? $j['id'] : null;
}
function cn_aff_start_session(string $id): void {
  $token = cn_token(); $exp = time() + CN_SESSION_DAYS * 86400;
  file_put_contents(cn_token_file('aff-sessions', $token), json_encode(['id' => $id, 'exp' => $exp]), LOCK_EX);
  setcookie(CN_AFF_COOKIE, $token, ['expires' => $exp, 'path' => '/', 'secure' => str_starts_with(CN_SITE, 'https://'), 'httponly' => true, 'samesite' => 'Lax']);
}
function cn_aff_current(): ?array {
  $token = (string)($_COOKIE[CN_AFF_COOKIE] ?? '');
  if (!preg_match('/^[A-Za-z0-9_-]{30,}$/', $token)) return null;
  $s = cn_json_file(cn_token_file('aff-sessions', $token), null);
  if (!$s || ($s['exp'] ?? 0) < time()) return null;
  $a = cn_affs()['by_id'][$s['id']] ?? null;
  return ($a && $a['status'] === 'active') ? $a : null;
}
function cn_aff_end_session(): void {
  $token = (string)($_COOKIE[CN_AFF_COOKIE] ?? '');
  if (preg_match('/^[A-Za-z0-9_-]{30,}$/', $token)) { $f = cn_token_file('aff-sessions', $token); if (is_file($f)) unlink($f); }
  setcookie(CN_AFF_COOKIE, '', ['expires' => time() - 3600, 'path' => '/', 'secure' => str_starts_with(CN_SITE, 'https://'), 'httponly' => true, 'samesite' => 'Lax']);
}

/** Money and counts for one affiliate. */
function cn_aff_summary(array $a, ?array $refs = null): array {
  $refs = $refs ?? cn_refs(); $now = time();
  $o = ['signups' => 0, 'sales' => 0, 'earned_cents' => 0, 'pending_cents' => 0, 'payable_cents' => 0, 'list' => []];
  foreach ($refs as $r) {
    if ($r['aff'] !== $a['id']) continue;
    $o['signups']++;
    if ($r['status'] === 'earned') {
      $o['sales']++; $o['earned_cents'] += $r['commission_cents'];
      if ($r['payable_at'] <= $now) $o['payable_cents'] += $r['commission_cents']; else $o['pending_cents'] += $r['commission_cents'];
      foreach ($r['renewals'] ?? [] as $x) {   // influencer partners: later payments in the first 6 months
        if ($x['status'] !== 'earned') continue;
        $o['renewal_payments'] = ($o['renewal_payments'] ?? 0) + 1; $o['earned_cents'] += $x['cents'];
        if ($x['payable_at'] <= $now) $o['payable_cents'] += $x['cents']; else $o['pending_cents'] += $x['cents'];
      }
    }
    $o['list'][] = $r;
  }
  usort($o['list'], fn($x, $y) => $y['created'] <=> $x['created']);
  $o['paid_cents'] = (int)($a['paid_cents'] ?? 0);
  $o['balance_cents'] = max(0, $o['payable_cents'] - $o['paid_cents']);
  return $o;
}

/** Match new Stripe checkouts to affiliates and work out commissions. Returns a short report. */
function cn_aff_sync(): array {
  $rep = ['new' => 0, 'earned' => 0, 'void' => 0];
  $lk = fopen(CN_DATA . '/aff-sync.lock', 'c'); if (!$lk || !flock($lk, LOCK_EX | LOCK_NB)) return $rep + ['busy' => 1];   // one run at a time (2026-12-08)
  $affs = cn_affs(); if (!$affs['by_id']) return $rep;
  $state = cn_read('aff-sync.json', ['last' => 0]);
  $since = max(0, (int)$state['last'] - 3600) ?: time() - 90 * 86400;
  $found = []; $after = null;
  for ($page = 0; $page < 10; $page++) {
    $q = ['limit' => 100, 'status' => 'complete', 'created' => ['gte' => $since]];
    if ($after) $q['starting_after'] = $after;
    $r = cn_stripe('GET', '/v1/checkout/sessions', $q);
    foreach ($r['data'] ?? [] as $cs) {
      $ref = (string)($cs['client_reference_id'] ?? '');
      if (!str_starts_with($ref, 'aff_') || empty($cs['subscription'])) continue;
      $aid = $affs['codes'][substr($ref, 4)] ?? null; if (!$aid) continue;
      $a = $affs['by_id'][$aid];
      $email = strtolower((string)($cs['customer_details']['email'] ?? ''));
      if ($email !== '' && $email === $a['email']) continue;   // no self-referrals
      $found[$cs['id']] = ['aff' => $aid, 'session' => $cs['id'], 'customer' => (string)($cs['customer'] ?? ''), 'subscription' => (string)$cs['subscription'],
        'who' => $email !== '' ? substr($email, 0, 2) . '•••@' . (explode('@', $email)[1] ?? '') : 'customer', 'email' => $email,
        'created' => (int)$cs['created'], 'status' => 'signed_up', 'plan' => '', 'commission_cents' => 0, 'payable_at' => 0, 'charge' => '',
        'inf' => cn_aff_is_influencer($a)];
    }
    if (empty($r['has_more']) || empty($r['data'])) break;
    $after = end($r['data'])['id'];
  }
  $refs = cn_refs();
  // One commission per customer: skip a checkout from a customer who was already referred.
  $seen = []; foreach ($refs as $r) { if ($r['customer'] !== '') $seen['c:' . $r['customer']] = true; if ($r['email'] !== '') $seen['e:' . $r['email']] = true; }
  foreach ($found as $sid => $r) {
    if (isset($refs[$sid]) || ($r['customer'] !== '' && isset($seen['c:' . $r['customer']])) || ($r['email'] !== '' && isset($seen['e:' . $r['email']]))) continue;
    $refs[$sid] = $r; $seen['c:' . $r['customer']] = true; $seen['e:' . $r['email']] = true; $rep['new']++;
  }
  $now = time();
  foreach ($refs as $sid => &$r) {
    try {
      // hold shortened to 7 days (2026-11-27): commissions already waiting move up too
      if ($r['status'] === 'earned' && !empty($r['earned_at'])) $r['payable_at'] = min((int)$r['payable_at'], (int)$r['earned_at'] + CN_AFF_HOLD_DAYS * 86400);
      if ($r['status'] === 'signed_up') {
        $inv = cn_stripe('GET', '/v1/invoices', ['subscription' => $r['subscription'], 'status' => 'paid', 'limit' => 10]);
        $paid = array_values(array_filter($inv['data'] ?? [], fn($i) => (int)($i['amount_paid'] ?? 0) > 0));
        usort($paid, fn($x, $y) => $x['created'] <=> $y['created']);
        if ($paid) {
          $i = $paid[0];
          $base = (int)$i['amount_paid'] - (int)($i['tax'] ?? 0);
          $price = $i['lines']['data'][0]['price'] ?? [];
          $yearly = ($price['recurring']['interval'] ?? '') === 'year' || in_array((int)($price['unit_amount'] ?? 0), [9990, 19990, 39990], true);
          $r['plan'] = cn_plan_name('', (int)($price['unit_amount'] ?? 0), '');
          $corp = stripos($r['plan'], 'corporate') !== false || (int)($price['unit_amount'] ?? 0) === 29999;
          $r['commission_cents'] = cn_aff_first_commission($base, $yearly, !empty($r['inf']), (int)$r['created'], $corp);
          $r['yearly'] = $yearly;
          $r['sale_cents'] = $base;
          $r['charge'] = (string)($i['charge'] ?? '');
          $r['earned_at'] = (int)($i['status_transitions']['paid_at'] ?? $i['created']);
          $r['payable_at'] = $r['earned_at'] + CN_AFF_HOLD_DAYS * 86400;
          $r['status'] = 'earned'; $rep['earned']++;
          // Same card (security review 2026-12-31): no commission when the buyer's card is the affiliate's own card, or a card
          // that already paid for another of this affiliate's referrals (one person signing up again with new emails).
          $r['fp'] = cn_charge_fp($r['charge']);
          if ($r['fp'] !== '') {
            $why = '';
            if (in_array($r['fp'], cn_aff_own_fps($affs['by_id'][$r['aff']] ?? []), true)) $why = 'Bought with the affiliate’s own card';
            else foreach ($refs as $sid2 => $o2) if ($sid2 !== $sid && ($o2['aff'] ?? '') === $r['aff'] && ($o2['fp'] ?? '') === $r['fp'] && ($o2['status'] ?? '') !== 'void') { $why = 'Same card as another of this affiliate’s referrals'; break; }
            if ($why !== '') { $r['status'] = 'void'; $r['why'] = $why; $rep['earned']--; $rep['void']++;
              cn_sec('self_referral', $why . ' (affiliate ' . ($affs['by_id'][$r['aff']]['code'] ?? '?') . ')', 'high'); }
          }
        } elseif ($r['created'] < $now - 45 * 86400) {
          $r['status'] = 'void'; $r['why'] = 'No payment (trial ended or canceled)'; $rep['void']++;
        }
      } elseif ($r['status'] === 'earned' && $r['payable_at'] > $now - 86400 && $r['charge'] !== '') {
        $ch = cn_stripe('GET', '/v1/charges/' . rawurlencode($r['charge']));
        if (!empty($ch['refunded']) || (int)($ch['amount_refunded'] ?? 0) > 0 || !empty($ch['disputed'])) {
          $r['status'] = 'void'; $r['why'] = 'Payment refunded or disputed'; $rep['void']++;
        }
      }
      if ($r['status'] === 'earned' && !empty($r['inf'])) cn_aff_sync_renewals($r, $now, $rep);
    } catch (Throwable $e) { $r['last_error'] = $e->getMessage(); }
  }
  unset($r);
  cn_write('referrals.json', $refs);
  cn_write('aff-sync.json', ['last' => $now, 'report' => $rep]);
  return $rep;
}

/** Card fingerprint of a charge ('' if unknown): the same card gives the same fingerprint whatever email is typed. */
function cn_charge_fp(string $charge): string {
  if ($charge === '') return '';
  try { $c = cn_stripe('GET', '/v1/charges/' . rawurlencode($charge)); return (string)($c['payment_method_details']['card']['fingerprint'] ?? ''); } catch (Throwable $e) { return ''; }
}
/** Fingerprints of cards the affiliate paid with themselves (their own ClipNow or store purchases under their email). */
function cn_aff_own_fps(array $a): array {
  static $memo = []; $em = strtolower((string)($a['email'] ?? '')); if ($em === '') return [];
  if (isset($memo[$em])) return $memo[$em];
  $fps = [];
  try { foreach ((cn_stripe('GET', '/v1/customers', ['email' => $em, 'limit' => 5])['data'] ?? []) as $c)
    foreach ((cn_stripe('GET', '/v1/charges', ['customer' => $c['id'], 'limit' => 20])['data'] ?? []) as $ch)
      if (!empty($ch['payment_method_details']['card']['fingerprint'])) $fps[] = (string)$ch['payment_method_details']['card']['fingerprint'];
  } catch (Throwable $e) {}
  return $memo[$em] = array_values(array_unique($fps));
}

/** One free trial per card (security review 2026-12-31). A new trial on a card that already had a trial under another
 *  customer is ended now, so the plan is charged at once like any paid sign-up, and the owner gets a security alert.
 *  Run by the daily cron; remembers cards in trial-cards.json (fingerprints only, never card numbers). */
function cn_trial_guard(): array {
  $rep = ['checked' => 0, 'ended' => 0];
  $seen = cn_read('trial-cards.json', []);
  $r = cn_stripe('GET', '/v1/subscriptions', ['status' => 'all', 'limit' => 100, 'created' => ['gte' => time() - 10 * 86400], 'expand' => ['data.default_payment_method']]);
  $subs = $r['data'] ?? []; usort($subs, fn($x, $y) => $x['created'] <=> $y['created']);
  foreach ($subs as $s) {
    if (empty($s['trial_end'])) continue;
    $fp = (string)($s['default_payment_method']['card']['fingerprint'] ?? '');
    if ($fp === '' && !empty($s['customer'])) { try { $fp = (string)(cn_stripe('GET', '/v1/payment_methods', ['customer' => $s['customer'], 'type' => 'card', 'limit' => 1])['data'][0]['card']['fingerprint'] ?? ''); } catch (Throwable $e) {} }
    if ($fp === '') continue;
    $rep['checked']++;
    $cus = (string)($s['customer'] ?? '');
    if (!isset($seen[$fp])) { $seen[$fp] = ['cus' => $cus, 'sub' => $s['id'], 't' => (int)$s['created']]; continue; }
    if ($seen[$fp]['cus'] === $cus || $seen[$fp]['sub'] === $s['id']) continue;
    if (($s['status'] ?? '') === 'trialing' && (int)$s['trial_end'] > time()) {
      try { cn_stripe('POST', '/v1/subscriptions/' . rawurlencode($s['id']), ['trial_end' => 'now', 'proration_behavior' => 'none']); $rep['ended']++;
        cn_sec('trial_repeat', 'ClipNow trial ' . substr($s['id'], 0, 12) . '… ended: this card already had a free trial', 'high'); }
      catch (Throwable $e) { cn_sec('trial_repeat', 'repeat trial found but could not be ended: ' . $e->getMessage(), 'high'); }
    }
  }
  cn_write('trial-cards.json', $seen);
  return $rep;
}

/** New sales show up within minutes (Joseph, 2026-12-08: "make sure ... they can track all sales that use their code in their
 *  dashboard"): the 5-minute cron and the affiliate dashboard re-check Stripe when the last check is older than CN_AFF_FRESH. */
const CN_AFF_FRESH = 600;
function cn_aff_sync_if_stale(): void {
  if (cn_config()['stripe_key'] === '' || (int)cn_read('aff-sync.json', ['last' => 0])['last'] > time() - CN_AFF_FRESH) return;
  try { cn_aff_sync(); } catch (Throwable $e) { error_log('aff sync: ' . $e->getMessage()); }
}

/** Influencer referral: credit CN_INF_RATE of each later payment made within CN_INF_DAYS of the first one; void refunded ones. */
function cn_aff_sync_renewals(array &$r, int $now, array &$rep): void {
  $end = (int)($r['earned_at'] ?? 0) + CN_INF_DAYS * 86400;
  $ren = $r['renewals'] ?? [];
  if ($now < $end + 2 * 86400) {   // still inside the 6-month window (plus a day or two for late invoices)
    $inv = cn_stripe('GET', '/v1/invoices', ['subscription' => $r['subscription'], 'status' => 'paid', 'limit' => 20]);
    foreach ($inv['data'] ?? [] as $i) {
      $paidAt = (int)($i['status_transitions']['paid_at'] ?? $i['created']);
      $amt = (int)($i['amount_paid'] ?? 0) - (int)($i['tax'] ?? 0);
      if ($amt <= 0 || (string)($i['charge'] ?? '') === $r['charge'] || $paidAt <= (int)$r['earned_at'] || $paidAt > $end || isset($ren[$i['id']])) continue;
      $corp = ($r['plan'] ?? '') === 'Corporate' || (int)($i['lines']['data'][0]['price']['unit_amount'] ?? 0) === 29999;
      $ren[$i['id']] = ['sale_cents' => $amt, 'cents' => (int)round($amt * ($corp ? CN_INF_RATE_CORP : CN_INF_RATE)), 'paid_at' => $paidAt, 'payable_at' => $paidAt + CN_AFF_HOLD_DAYS * 86400,
        'charge' => (string)($i['charge'] ?? ''), 'status' => 'earned'];
      $rep['renewals'] = ($rep['renewals'] ?? 0) + 1;
    }
  }
  foreach ($ren as $id => &$x) {   // refunds during the hold void that payment's commission
    if ($x['status'] !== 'earned' || $x['payable_at'] < $now - 86400 || $x['charge'] === '') continue;
    $ch = cn_stripe('GET', '/v1/charges/' . rawurlencode($x['charge']));
    if (!empty($ch['refunded']) || (int)($ch['amount_refunded'] ?? 0) > 0 || !empty($ch['disputed'])) { $x['status'] = 'void'; $rep['void']++; }
  }
  unset($x);
  $r['renewals'] = $ren;
}

/** Turn influencer revenue sharing on or off for an affiliate (admin). Turning it on also covers their customers whose first
 *  payment was in the last 6 months, and anyone still in a free trial. */
function cn_aff_set_influencer(string $aid, bool $on): bool {
  $ok = cn_locked('affiliates.json', function (&$d) use ($aid, $on) {
    if (!isset($d['by_id'][$aid])) return false;
    if ($on) $d['by_id'][$aid]['influencer'] = ['since' => time(), 'rate' => CN_INF_RATE, 'days' => CN_INF_DAYS]; else unset($d['by_id'][$aid]['influencer']);
    return true;
  });
  if ($ok && $on) {
    $refs = cn_refs(); $now = time();
    foreach ($refs as &$r) if ($r['aff'] === $aid && ($r['status'] === 'signed_up' || ($r['status'] === 'earned' && (int)($r['earned_at'] ?? 0) > $now - CN_INF_DAYS * 86400))) $r['inf'] = true;
    unset($r); cn_write('referrals.json', $refs);
  }
  return $ok;
}

/* ---------- Clip sync: members' clips in Cloudflare R2 (S3-compatible) ----------
 * Phones and computers upload clips straight to R2 with short-lived signed links, so the web host's
 * upload limits and firewall aren't involved. Each member has a list on our server
 * (~/clipnow-data/clips/<hash>.json); clips expire by plan. Keys: admin portal → Settings → Clip storage.
 */
const CN_CLIP_DAYS = ['starter' => 7, 'pro' => 14, 'agency' => 30, 'corporate' => 30];
const CN_CLIP_GB = ['starter' => 2, 'pro' => 10, 'agency' => 25, 'corporate' => 100];
const CN_CLIP_MAX_BYTES = 60 * 1048576;

/** The R2 settings, or null when clip storage isn't set up. */
function cn_r2(): ?array {
  $c = cn_config();
  foreach (['r2_account', 'r2_key', 'r2_secret', 'r2_bucket'] as $k) if ((string)($c[$k] ?? '') === '') return null;
  return $c;
}
/** [scheme, host] of the R2 endpoint (CLIPNOW_R2_BASE overrides it for local tests). */
function cn_r2_base(array $c): array {
  $b = getenv('CLIPNOW_R2_BASE');
  if ($b) { $u = parse_url($b); return [$u['scheme'], $u['host'] . (isset($u['port']) ? ':' . $u['port'] : '')]; }
  return ['https', $c['r2_account'] . '.r2.cloudflarestorage.com'];
}
function cn_r2_uri(array $c, string $key): string {
  return '/' . rawurlencode($c['r2_bucket']) . ($key === '' ? '' : '/' . implode('/', array_map('rawurlencode', explode('/', $key))));
}
function cn_r2_query(array $q): string {
  ksort($q, SORT_STRING); $o = [];
  foreach ($q as $k => $v) $o[] = rawurlencode((string)$k) . '=' . rawurlencode((string)$v);
  return implode('&', $o);
}
function cn_r2_signing_key(array $c, string $date): string {
  $k = hash_hmac('sha256', $date, 'AWS4' . $c['r2_secret'], true);
  $k = hash_hmac('sha256', 'auto', $k, true);
  $k = hash_hmac('sha256', 's3', $k, true);
  return hash_hmac('sha256', 'aws4_request', $k, true);
}
/** A signed link anyone can use for $expires seconds (GET to download, PUT to upload). AWS Signature V4. */
function cn_r2_presign(array $c, string $method, string $key, int $expires = 3600, ?int $now = null): string {
  [$scheme, $host] = cn_r2_base($c);
  $now = $now ?? time(); $amz = gmdate('Ymd\THis\Z', $now); $date = gmdate('Ymd', $now);
  $scope = "$date/auto/s3/aws4_request";
  $q = ['X-Amz-Algorithm' => 'AWS4-HMAC-SHA256', 'X-Amz-Credential' => $c['r2_key'] . '/' . $scope, 'X-Amz-Date' => $amz, 'X-Amz-Expires' => $expires, 'X-Amz-SignedHeaders' => 'host'];
  $uri = cn_r2_uri($c, $key); $qs = cn_r2_query($q);
  $creq = "$method\n$uri\n$qs\nhost:$host\n\nhost\nUNSIGNED-PAYLOAD";
  $sts = "AWS4-HMAC-SHA256\n$amz\n$scope\n" . hash('sha256', $creq);
  $sig = hash_hmac('sha256', $sts, cn_r2_signing_key($c, $date));
  return "$scheme://$host$uri?$qs&X-Amz-Signature=$sig";
}
/** A request from our server to R2 (signed in the Authorization header). Returns [http code, body, headers]. */
/** Headers for a request signed in the Authorization header (AWS Signature V4). Returns [headers (name => value), uri, query string]. */
function cn_r2_sign(array $c, string $method, string $key, array $query, string $body, array $extra, int $now): array {
  [, $host] = cn_r2_base($c);
  $amz = gmdate('Ymd\THis\Z', $now); $date = gmdate('Ymd', $now); $scope = "$date/auto/s3/aws4_request";
  $hash = hash('sha256', $body);
  $h = ['host' => $host, 'x-amz-content-sha256' => $hash, 'x-amz-date' => $amz];
  foreach ($extra as $k => $v) $h[strtolower($k)] = trim((string)$v);
  ksort($h, SORT_STRING);
  $canon = ''; foreach ($h as $k => $v) $canon .= "$k:$v\n";
  $signed = implode(';', array_keys($h));
  $uri = cn_r2_uri($c, $key); $qs = cn_r2_query($query);
  $creq = "$method\n$uri\n$qs\n$canon\n$signed\n$hash";
  $sts = "AWS4-HMAC-SHA256\n$amz\n$scope\n" . hash('sha256', $creq);
  $sig = hash_hmac('sha256', $sts, cn_r2_signing_key($c, $date));
  $h['authorization'] = 'AWS4-HMAC-SHA256 Credential=' . $c['r2_key'] . "/$scope, SignedHeaders=$signed, Signature=$sig";
  return [$h, $uri, $qs];
}
function cn_r2_request(array $c, string $method, string $key, array $query = [], string $body = '', array $extra = []): array {
  [$scheme, $host] = cn_r2_base($c);
  [$h, $uri, $qs] = cn_r2_sign($c, $method, $key, $query, $body, $extra, time());
  $hdr = []; foreach ($h as $k => $v) if ($k !== 'host') $hdr[] = "$k: $v";
  $ch = curl_init("$scheme://$host$uri" . ($qs !== '' ? "?$qs" : ''));
  $rh = [];
  curl_setopt_array($ch, [CURLOPT_CUSTOMREQUEST => $method, CURLOPT_RETURNTRANSFER => true, CURLOPT_HTTPHEADER => $hdr, CURLOPT_TIMEOUT => 20, CURLOPT_CONNECTTIMEOUT => 6,
    CURLOPT_NOBODY => $method === 'HEAD',
    CURLOPT_HEADERFUNCTION => function ($ch, $line) use (&$rh) { $p = strpos($line, ':'); if ($p) $rh[strtolower(trim(substr($line, 0, $p)))] = trim(substr($line, $p + 1)); return strlen($line); }]);
  if ($body !== '') curl_setopt($ch, CURLOPT_POSTFIELDS, $body);
  $res = curl_exec($ch); $code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE); $err = curl_error($ch); curl_close($ch);
  if ($res === false) return [0, "Couldn't reach Cloudflare R2: $err", []];
  return [$code, (string)$res, $rh];
}
/** Set up the bucket for ClipNow (browser uploads from the site, a 31-day safety expiry) and test it. Returns [ok, report lines]. */
function cn_r2_setup(): array {
  $c = cn_r2(); if (!$c) return [false, ['Fill in all four Clip storage fields first.']];
  $out = []; $ok = true;
  $origins = array_unique([CN_SITE, 'https://clipnow.vip', 'https://www.clipnow.vip']);
  $cors = '<?xml version="1.0" encoding="UTF-8"?><CORSConfiguration><CORSRule>' . implode('', array_map(fn($o) => '<AllowedOrigin>' . htmlspecialchars($o) . '</AllowedOrigin>', $origins))
    . '<AllowedMethod>GET</AllowedMethod><AllowedMethod>PUT</AllowedMethod><AllowedMethod>HEAD</AllowedMethod><AllowedHeader>*</AllowedHeader><ExposeHeader>ETag</ExposeHeader><MaxAgeSeconds>3600</MaxAgeSeconds></CORSRule></CORSConfiguration>';
  [$code, $body] = cn_r2_request($c, 'PUT', '', ['cors' => ''], $cors, ['content-type' => 'application/xml', 'content-md5' => base64_encode(md5($cors, true))]);
  $out[] = ($code === 200 ? '✓' : '✗') . ' Allow uploads from clipnow.vip' . ($code === 200 ? '' : ': ' . cn_r2_error($code, $body)); $ok = $ok && $code === 200;
  $life = '<?xml version="1.0" encoding="UTF-8"?><LifecycleConfiguration><Rule><ID>clipnow-31-days</ID><Filter><Prefix>c/</Prefix></Filter><Status>Enabled</Status><Expiration><Days>31</Days></Expiration></Rule></LifecycleConfiguration>';
  [$code, $body] = cn_r2_request($c, 'PUT', '', ['lifecycle' => ''], $life, ['content-type' => 'application/xml', 'content-md5' => base64_encode(md5($life, true))]);
  $out[] = ($code === 200 ? '✓' : '•') . ' Safety rule: delete any clip after 31 days' . ($code === 200 ? '' : ' (not set: ' . cn_r2_error($code, $body) . '. ClipNow still deletes expired clips itself.)');
  $k = 'test/clipnow-check-' . bin2hex(random_bytes(4)) . '.txt';
  [$code, $body] = cn_r2_request($c, 'PUT', $k, [], 'ClipNow storage check', ['content-type' => 'text/plain']);
  $put = $code === 200; $out[] = ($put ? '✓' : '✗') . ' Save a test file' . ($put ? '' : ': ' . cn_r2_error($code, $body)); $ok = $ok && $put;
  if ($put) {
    $g = @file_get_contents(cn_r2_presign($c, 'GET', $k, 120), false, stream_context_create(['http' => ['timeout' => 15, 'ignore_errors' => true]]));
    $out[] = ($g === 'ClipNow storage check' ? '✓' : '✗') . ' Download it with a signed link'; $ok = $ok && $g === 'ClipNow storage check';
    [$code] = cn_r2_request($c, 'DELETE', $k);
    $out[] = ($code === 204 || $code === 200 ? '✓' : '✗') . ' Delete it'; $ok = $ok && ($code === 204 || $code === 200);
  }
  return [$ok, $out];
}
function cn_r2_error(int $code, string $body): string {
  if ($code === 0) return $body;
  if (preg_match('#<Code>([^<]+)</Code>#', $body, $m)) {
    $map = ['SignatureDoesNotMatch' => 'the Secret Access Key is wrong', 'InvalidAccessKeyId' => 'the Access Key ID is wrong', 'NoSuchBucket' => 'there is no bucket with that name', 'AccessDenied' => 'the API token isn\'t allowed to do this (give it Object Read & Write and, for the setup, Admin Read & Write)'];
    return $map[$m[1]] ?? $m[1];
  }
  return "HTTP $code";
}

/** A member's synced clip list (file on our server). */
function cn_clip_file(array $m): string { return cn_dir('clips') . '/' . hash('sha256', 'clips|' . (cn_data_id($m) ?: strtolower($m['email']))) . '.json'; }
function cn_clip_prefix(array $m): string { return 'c/' . substr(hash('sha256', 'r2|' . (cn_data_id($m) ?: strtolower($m['email'])) . '|' . cn_config()['secret']), 0, 24) . '/'; }
function cn_clip_days(array $m): int { return CN_CLIP_DAYS[$m['plan_key'] ?? ''] ?? 7; }
function cn_clip_cap(array $m): int { return (CN_CLIP_GB[$m['plan_key'] ?? ''] ?? 2) * 1073741824; }
/** Load the list, deleting clips past the plan's limit and uploads that never finished. */
function cn_clip_list(array $m, ?array $c = null): array {
  $f = cn_clip_file($m);
  $list = cn_json_file($f, ['items' => []]);
  $items = is_array($list['items'] ?? null) ? $list['items'] : [];
  $old = time() - cn_clip_days($m) * 86400; $gone = false;
  foreach ($items as $id => $it) {
    if ((int)$it['at'] < $old || (empty($it['ready']) && (int)($it['started'] ?? 0) < time() - 7200)) {
      if ($c) cn_r2_request($c, 'DELETE', $it['key']);
      unset($items[$id]); $gone = true;
    }
  }
  if ($gone) cn_clip_save($m, $items);
  return $items;
}
function cn_clip_save(array $m, array $items): void { file_put_contents(cn_clip_file($m), json_encode(['items' => $items], JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE), LOCK_EX); }

/** Admin Settings: read the Clip storage fields into $cfg. Returns an error message, or '' if fine. */
function cn_admin_r2_fields(array &$cfg): string {
  if (!empty($_POST['r2_remove'])) { foreach (['r2_account', 'r2_key', 'r2_secret', 'r2_bucket'] as $k) $cfg[$k] = ''; $cfg['r2_ok'] = false; return ''; }
  $acct = strtolower(trim((string)($_POST['r2_account'] ?? '')));
  $acct = preg_replace('#^https?://([a-f0-9]{32})\.r2\.cloudflarestorage\.com.*$#', '$1', $acct);   // the S3 endpoint pasted instead of the ID
  $bucket = strtolower(trim((string)($_POST['r2_bucket'] ?? '')));
  $key = trim((string)($_POST['r2_key'] ?? '')); $secret = trim((string)($_POST['r2_secret'] ?? ''));
  if ($acct === '' && $bucket === '' && $key === '' && $secret === '' && (string)($cfg['r2_account'] ?? '') === '') return '';   // not using it
  if ($acct !== '' && !preg_match('/^[a-f0-9]{32}$/', $acct)) return 'The R2 Account ID is 32 letters and numbers. Copy it from the right side of Cloudflare\'s R2 page.';
  if ($bucket !== '' && !preg_match('/^[a-z0-9][a-z0-9-]{1,61}[a-z0-9]$/', $bucket)) return 'Bucket names use lowercase letters, numbers and dashes, like clipnow-clips.';
  if ($key !== '' && !preg_match('/^[A-Za-z0-9]{16,128}$/', $key)) return 'That doesn\'t look like an R2 Access Key ID. Copy it again from the API token page.';
  if ($secret !== '' && !preg_match('/^[A-Za-z0-9\/+=]{20,128}$/', $secret)) return 'That doesn\'t look like an R2 Secret Access Key. Copy it again from the API token page.';
  if ($acct !== '') $cfg['r2_account'] = $acct;
  if ($bucket !== '') $cfg['r2_bucket'] = $bucket;
  if ($key !== '') $cfg['r2_key'] = $key;
  if ($secret !== '') $cfg['r2_secret'] = $secret;
  return '';
}

/* ---------- A member's data stays theirs when their Stripe customer changes ----------
 * Post history, connected accounts (Upload-Post profile), stats and synced clips are filed under the
 * Stripe customer id the member first had. If they later get a new customer id (for example after
 * moving to another Stripe account, or buying again), we keep using the first one, matched by email.
 * The map is ~/clipnow-data/member-ids.json (email → id).
 */
function cn_data_id(array $m): string { return (string)(($m['data_id'] ?? '') ?: ($m['customer_id'] ?? '')); }
function cn_member_data_id(string $email, string $cid): string {
  $email = strtolower(trim($email));
  if ($email === '') return $cid;
  $map = cn_read('member-ids.json', []);
  if (!empty($map[$email])) return (string)$map[$email];
  $id = cn_find_old_customer($email) ?: $cid;
  if ($id === '') return $id;
  // Load (2026-12-01): saved under a lock so parallel first logins don't drop each other's entries.
  return (string)cn_locked('member-ids.json', function (&$d) use ($email, $id) { if (empty($d[$email])) $d[$email] = $id; return $d[$email]; });
}
/** The first customer id this email used, from the posting logs (which record both, oldest first). */
function cn_find_old_customer(string $email): string {
  $found = '';
  foreach (['attempts.jsonl', 'refused.jsonl'] as $f) {
    $p = cn_dir('posts') . '/' . $f;
    if (!is_file($p)) continue;
    $h = fopen($p, 'r');
    while (($line = fgets($h)) !== false) {
      if (stripos($line, $email) === false) continue;
      $j = json_decode($line, true);
      if (is_array($j) && strtolower((string)($j['email'] ?? '')) === $email && preg_match('/^cus_[A-Za-z0-9]+$/', (string)($j['customer'] ?? ''))) { $found = $j['customer']; break; }   // the oldest one
    }
    fclose($h);
    if ($found !== '') break;
  }
  return $found;
}

/* ---------- Push notifications (Web Push: RFC 8030, 8291, 8292) ----------
 * Members turn notifications on per device (Account → Notifications). The browser gives a
 * subscription (an endpoint at Apple, Google or Mozilla plus two keys); ClipNow saves it in
 * ~/clipnow-data/push/<data id>.json and sends each message encrypted (aes128gcm) and signed
 * with ClipNow's own VAPID key (made on first use, ~/clipnow-data/push-keys.json).
 * Kinds a member can switch off: campaigns (posts, approvals, payments) and views (milestones).
 */
const CN_PUSH_KINDS = ['campaigns' => true, 'views' => true];
const CN_PUSH_HOSTS = ['push.apple.com', 'fcm.googleapis.com', 'android.googleapis.com', 'push.services.mozilla.com', 'notify.windows.com', 'push.api.chrome.google.com'];

function cn_b64u(string $s): string { return rtrim(strtr(base64_encode($s), '+/', '-_'), '='); }
function cn_b64u_dec(string $s): string { return (string)base64_decode(strtr($s, '-_', '+/') . str_repeat('=', (4 - strlen($s) % 4) % 4), true); }

/** P-256 public key (65 bytes, uncompressed) as an OpenSSL key. */
function cn_ec_pub(string $raw) {
  $der = hex2bin('3059301306072a8648ce3d020106082a8648ce3d030107034200') . $raw;
  return openssl_pkey_get_public("-----BEGIN PUBLIC KEY-----\n" . chunk_split(base64_encode($der), 64, "\n") . "-----END PUBLIC KEY-----\n");
}
/** A new P-256 key pair: [OpenSSL private key, 65-byte public key]. */
function cn_ec_new(): array {
  $k = openssl_pkey_new(['curve_name' => 'prime256v1', 'private_key_type' => OPENSSL_KEYTYPE_EC]);
  if (!$k) throw new RuntimeException('Couldn’t make a key.');
  $d = openssl_pkey_get_details($k)['ec'];
  return [$k, "\x04" . str_pad($d['x'], 32, "\0", STR_PAD_LEFT) . str_pad($d['y'], 32, "\0", STR_PAD_LEFT)];
}
/** ClipNow's VAPID key, made once. ['public' => base64url, 'pem' => private key]. */
function cn_push_keys(): array {
  $k = cn_read('push-keys.json', []);
  if (!empty($k['public']) && !empty($k['pem'])) return $k;
  $h = fopen(CN_DATA . '/push-keys.lock', 'c'); if ($h) flock($h, LOCK_EX);
  try {
    $k = cn_read('push-keys.json', []);
    if (empty($k['public'])) {
      [$priv, $pub] = cn_ec_new();
      openssl_pkey_export($priv, $pem);
      $k = ['public' => cn_b64u($pub), 'pem' => $pem, 'created' => time()];
      cn_write('push-keys.json', $k);
    }
    return $k;
  } finally { if ($h) { flock($h, LOCK_UN); fclose($h); } }
}
/** Is this a real push service address (https, a known push host)? */
function cn_push_endpoint_ok(string $url): bool {
  $test = getenv('CLIPNOW_PUSH_TEST_BASE');   // local tests only
  if ($test && str_starts_with($url, $test)) return true;
  $p = parse_url($url);
  if (!$p || ($p['scheme'] ?? '') !== 'https' || empty($p['host']) || strlen($url) > 1000) return false;
  $host = strtolower($p['host']);
  foreach (CN_PUSH_HOSTS as $h) if ($host === $h || str_ends_with($host, '.' . $h)) return true;
  return false;
}
/** VAPID Authorization header for a push service (a JWT signed ES256, valid 12 hours). */
function cn_push_vapid(string $endpoint): string {
  $k = cn_push_keys(); $p = parse_url($endpoint);
  $aud = $p['scheme'] . '://' . $p['host'] . (isset($p['port']) ? ':' . $p['port'] : '');
  $data = cn_b64u(json_encode(['typ' => 'JWT', 'alg' => 'ES256'])) . '.' . cn_b64u(json_encode(['aud' => $aud, 'exp' => time() + 12 * 3600, 'sub' => 'mailto:helpdesk@clipnow.vip']));
  openssl_sign($data, $der, openssl_pkey_get_private($k['pem']), OPENSSL_ALGO_SHA256);
  // DER (SEQUENCE of two INTEGERs) → raw r||s, 32 bytes each
  $o = 3; $o += ord($der[1]) > 0x80 ? ord($der[1]) - 0x80 : 0;
  $rl = ord($der[$o]); $r = substr($der, $o + 1, $rl); $o += 1 + $rl + 1;
  $sl = ord($der[$o]); $s = substr($der, $o + 1, $sl);
  $fix = fn($x) => str_pad(ltrim($x, "\0"), 32, "\0", STR_PAD_LEFT);
  return 'vapid t=' . $data . '.' . cn_b64u($fix($r) . $fix($s)) . ', k=' . $k['public'];
}
/** Encrypt a message for one subscription (RFC 8291, aes128gcm, one record). */
function cn_push_encrypt(string $payload, string $p256dh, string $auth): string {
  $ua = cn_b64u_dec($p256dh); $secret = cn_b64u_dec($auth);
  if (strlen($ua) !== 65 || strlen($secret) < 16) throw new InvalidArgumentException('Bad subscription keys.');
  [$asPriv, $asPub] = cn_ec_new();
  $ecdh = openssl_pkey_derive(cn_ec_pub($ua), $asPriv, 32);
  if ($ecdh === false) throw new RuntimeException('Key exchange failed.');
  $prkKey = hash_hmac('sha256', $ecdh, $secret, true);
  $ikm = hash_hmac('sha256', "WebPush: info\0" . $ua . $asPub . "\x01", $prkKey, true);
  $salt = random_bytes(16);
  $prk = hash_hmac('sha256', $ikm, $salt, true);
  $cek = substr(hash_hmac('sha256', "Content-Encoding: aes128gcm\0\x01", $prk, true), 0, 16);
  $nonce = substr(hash_hmac('sha256', "Content-Encoding: nonce\0\x01", $prk, true), 0, 12);
  $ct = openssl_encrypt($payload . "\x02", 'aes-128-gcm', $cek, OPENSSL_RAW_DATA, $nonce, $tag);
  return $salt . pack('N', 4096) . chr(65) . $asPub . $ct . $tag;
}

function cn_push_file(string $dataId): string { return cn_dir('push') . '/' . preg_replace('/[^A-Za-z0-9_]/', '', $dataId) . '.json'; }
function cn_push_load(string $dataId): array {
  $p = cn_json_file(cn_push_file($dataId), []);
  $p += ['subs' => [], 'prefs' => CN_PUSH_KINDS];
  $p['prefs'] += CN_PUSH_KINDS;
  return $p;
}
function cn_push_save(string $dataId, array $p): void {
  $f = cn_push_file($dataId);
  file_put_contents($f, json_encode($p, JSON_UNESCAPED_SLASHES), LOCK_EX); @chmod($f, 0600);
}
/** The data id for a member's email (campaign owners and clippers are stored by email). */
function cn_push_id_for(string $email): string {
  $email = strtolower(trim($email));
  $map = cn_read('push-emails.json', []);
  return (string)($map[$email] ?? (cn_read('member-ids.json', [])[$email] ?? ''));
}
function cn_push_remember_email(string $email, string $dataId): void {
  $email = strtolower(trim($email)); if ($email === '' || $dataId === '') return;
  $map = cn_read('push-emails.json', []);
  if (($map[$email] ?? '') !== $dataId) { $map[$email] = $dataId; cn_write('push-emails.json', $map); }
}

/**
 * Send a notification to every device a member turned notifications on for.
 * $msg = ['title', 'body', 'url' (path on ClipNow), 'tag' (replaces an older one with the same tag)].
 * Returns how many devices accepted it. Never throws: notifications must not break the action.
 */
function cn_push(string $dataId, string $kind, array $msg): int {
  if ($dataId === '' || !function_exists('openssl_pkey_derive')) return 0;
  try {
    $p = cn_push_load($dataId);
    if (!$p['subs'] || (isset(CN_PUSH_KINDS[$kind]) && empty($p['prefs'][$kind]))) return 0;
    $payload = json_encode(['title' => mb_substr((string)($msg['title'] ?? 'ClipNow'), 0, 80), 'body' => mb_substr((string)($msg['body'] ?? ''), 0, 240),
      'url' => (string)($msg['url'] ?? '/'), 'tag' => (string)($msg['tag'] ?? '')], JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE);
    $ok = 0; $gone = [];
    foreach ($p['subs'] as $i => $s) {
      try {
        $body = cn_push_encrypt($payload, $s['p256dh'], $s['auth']);
        $ch = curl_init($s['endpoint']);
        curl_setopt_array($ch, [CURLOPT_POST => true, CURLOPT_POSTFIELDS => $body, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 8, CURLOPT_CONNECTTIMEOUT => 5,
          CURLOPT_HTTPHEADER => ['Content-Type: application/octet-stream', 'Content-Encoding: aes128gcm', 'TTL: 86400', 'Urgency: normal',
            'Authorization: ' . cn_push_vapid($s['endpoint'])]]);
        curl_exec($ch); $code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
        if ($code >= 200 && $code < 300) $ok++;
        elseif (in_array($code, [404, 410], true)) $gone[] = $i;         // the device turned it off or the subscription expired
        else cn_push_log(['to' => $dataId, 'code' => $code, 'host' => parse_url($s['endpoint'], PHP_URL_HOST)]);
      } catch (Throwable $e) { cn_push_log(['to' => $dataId, 'error' => $e->getMessage()]); }
    }
    if ($gone) {
      $h = fopen(cn_push_file($dataId) . '.lock', 'c'); if ($h) flock($h, LOCK_EX);
      $p = cn_push_load($dataId);
      $ends = []; foreach ($gone as $i) $ends[] = $p['subs'][$i]['endpoint'] ?? '';
      $p['subs'] = array_values(array_filter($p['subs'], fn($s) => !in_array($s['endpoint'], $ends, true)));
      cn_push_save($dataId, $p);
      if ($h) { flock($h, LOCK_UN); fclose($h); }
    }
    return $ok;
  } catch (Throwable $e) { cn_push_log(['to' => $dataId, 'error' => $e->getMessage()]); return 0; }
}
function cn_push_email(string $email, string $kind, array $msg): int { return cn_push(cn_push_id_for($email), $kind, $msg); }
function cn_push_log(array $entry): void {
  if (!is_dir(CN_DATA)) return;
  @file_put_contents(CN_DATA . '/push-log.jsonl', json_encode(['at' => time()] + $entry, JSON_UNESCAPED_SLASHES) . "\n", FILE_APPEND | LOCK_EX);
}
/** "1.2K" style counts for notifications. */
function cn_short_num(int $n): string {
  if ($n >= 1000000) return rtrim(rtrim(number_format($n / 1000000, 1), '0'), '.') . 'M';
  if ($n >= 1000) return rtrim(rtrim(number_format($n / 1000, 1), '0'), '.') . 'K';
  return (string)$n;
}

/* ---------- Results wall (2026-11-29) ----------
   Real results from members, shown on the home page only after the admin approves them, and only once at least
   CN_WALL_MIN are approved (a wall with one or two cards looks empty). Members send theirs from My stats with a
   permission tick; results the admin collects elsewhere (DMs, emails) are added in Admin → Results wall, also with
   the person's permission. Never invent results. Emails stay private: the public list has display fields only. */
const CN_WALL_MIN = 3;
const CN_WALL_PLATFORMS = ['tiktok' => 'TikTok', 'youtube' => 'YouTube Shorts', 'instagram' => 'Instagram Reels', 'facebook' => 'Facebook Reels', 'x' => 'X', 'whop' => 'Whop', 'other' => 'Other'];
function cn_wall_file(): string { return cn_dir('results-wall') . '/wall.json'; }
function cn_wall_all(): array { return cn_json_file(cn_wall_file(), []); }
/** Runs $fn on the list under a lock and saves what it returns. */
function cn_wall_update(callable $fn) {
  $f = cn_wall_file(); $h = cn_lock_open($f);
  try { $l = cn_json_file($f, []); $out = $fn($l); file_put_contents($f, json_encode(array_values($l), JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE), LOCK_EX); @chmod($f, 0600); return $out; }
  finally { cn_lock_close($h); }
}
function cn_wall_clean(string $s, int $max): string { return mb_substr(trim(preg_replace('/\s+/u', ' ', strip_tags($s))), 0, $max); }
/** Checks and tidies a submitted result. Returns [row, error]. */
function cn_wall_row(array $in): array {
  $name = cn_wall_clean((string)($in['name'] ?? ''), 40);
  $handle = cn_wall_clean((string)($in['handle'] ?? ''), 40);
  if ($handle !== '' && $handle[0] !== '@') $handle = '@' . $handle;
  $plat = (string)($in['platform'] ?? 'other'); if (!isset(CN_WALL_PLATFORMS[$plat])) $plat = 'other';
  $quote = cn_wall_clean((string)($in['quote'] ?? ''), 400);
  $views = (int)preg_replace('/\D/', '', (string)($in['views'] ?? ''));
  $earned = trim(str_replace([',', '$'], '', (string)($in['earned'] ?? '')));
  $earned = $earned === '' ? null : (int)round((float)$earned * 100);
  $link = trim((string)($in['link'] ?? ''));
  if ($name === '') return [null, 'Add the name to show (a first name is fine).'];
  if (mb_strlen($quote) < 20) return [null, 'Tell us a little more: at least a sentence about what happened.'];
  if ($link !== '' && (!preg_match('~^https://[^\s<>"]+$~i', $link) || !filter_var($link, FILTER_VALIDATE_URL))) return [null, 'The link should start with https://'];
  if ($views > 2000000000 || ($earned !== null && ($earned < 0 || $earned > 100000000))) return [null, 'Check the numbers.'];
  if (empty($in['consent'])) return [null, 'Tick the box to say ClipNow may show this on its website.'];
  return [['name' => $name, 'handle' => $handle, 'platform' => $plat, 'quote' => $quote, 'views' => $views, 'earned_cents' => $earned, 'link' => $link, 'consent' => true], ''];
}
/** What the website shows: approved results, newest first, without private fields. Empty until CN_WALL_MIN are approved. */
function cn_wall_public(): array {
  $l = array_values(array_filter(cn_wall_all(), fn($r) => ($r['status'] ?? '') === 'approved'));
  if (count($l) < CN_WALL_MIN) return [];
  usort($l, fn($a, $b) => ($b['approved_at'] ?? 0) <=> ($a['approved_at'] ?? 0));
  return array_map(fn($r) => ['name' => $r['name'], 'handle' => $r['handle'], 'platform' => CN_WALL_PLATFORMS[$r['platform']] ?? 'Other', 'quote' => $r['quote'],
    'views' => (int)$r['views'], 'earned_cents' => $r['earned_cents'], 'link' => $r['link'], 'when' => date('M Y', (int)($r['created'] ?? time()))], array_slice($l, 0, 24));
}

/** Admin "See sales" list for one ClipNow affiliate (Joseph, 2026-12-08: "Add the see sales list for ClipNow affiliates too").
 *  Every sign-up from their link or code, newest first. Payouts are matched to the oldest payable commissions first, so each row
 *  reads Paid, Ready to pay, In the hold (with the date), Trial (no payment yet) or Void. */
function cn_aff_admin_sales(array $s): string {
  $now = time(); $left = (int)$s['paid_cents']; $items = [];
  foreach ($s['list'] as $r) {
    if ($r['status'] !== 'earned') continue;
    $items[] = [(int)$r['payable_at'], (int)$r['commission_cents'], $r];
    foreach ($r['renewals'] ?? [] as $x) if ($x['status'] === 'earned') $items[] = [(int)$x['payable_at'], (int)$x['cents'], $r];
  }
  usort($items, fn($x, $y) => $x[0] <=> $y[0]);
  $st = [];   // per referral: worst state of its commissions
  $rank = ['paid' => 0, 'ready' => 1, 'hold' => 2];
  foreach ($items as [$at, $c, $r]) {
    $k = ($r['created'] ?? 0) . '|' . ($r['email'] ?? '') . '|' . ($r['subscription'] ?? '');
    if ($at > $now) $v = ['hold', $at];
    elseif ($left + 1 >= $c) { $left -= $c; $v = ['paid', 0]; }
    else { $left = 0; $v = ['ready', 0]; }
    if (!isset($st[$k]) || $rank[$v[0]] > $rank[$st[$k][0]] || ($v[0] === 'hold' && $st[$k][0] === 'hold' && $v[1] < $st[$k][1])) $st[$k] = $v;
  }
  $m = fn($c) => '$' . number_format($c / 100, 2);
  $n = $s['sales']; $t = $s['signups'] - $s['sales'];
  $lbl = 'See ' . ($n === 1 ? '1 sale' : $n . ' sales') . ($t > 0 ? ' and ' . ($t === 1 ? '1 other sign-up' : $t . ' other sign-ups') : '');
  $o = '<details class="sc-table"><summary>' . e($lbl) . '</summary><table class="members"><thead><tr><th>Date</th><th>Customer</th><th>Plan</th><th>Sale</th><th>Their commission</th><th>Status</th></tr></thead><tbody>';
  foreach ($s['list'] as $r) {
    $k = ($r['created'] ?? 0) . '|' . ($r['email'] ?? '') . '|' . ($r['subscription'] ?? '');
    $rn = array_filter($r['renewals'] ?? [], fn($x) => $x['status'] === 'earned');
    if ($r['status'] === 'earned') {
      [$w, $at] = $st[$k] ?? ['ready', 0];
      $status = ['paid' => '<b style="color:var(--green)">Paid</b>', 'ready' => '<b>Ready to pay</b>', 'hold' => 'In the ' . CN_AFF_HOLD_DAYS . '-day hold until ' . e(date('M j', $at))][$w];
      $com = $m((int)$r['commission_cents'] + array_sum(array_column($rn, 'cents')))
        . ($rn ? '<div class="sub">first payment ' . $m((int)$r['commission_cents']) . ' + ' . count($rn) . ' monthly payment' . (count($rn) > 1 ? 's' : '') . '</div>' : (!empty($r['inf']) ? '<div class="sub">influencer · 6 months</div>' : ''));
      $sale = isset($r['sale_cents']) ? $m((int)$r['sale_cents']) : '—';
    } else {
      $status = $r['status'] === 'signed_up' ? 'Trial, no payment yet' : ($r['status'] === 'void' ? '<span style="color:var(--warn)">Void: ' . e($r['why'] ?? '') . '</span>' : e($r['status']));
      $com = '—'; $sale = '—';
    }
    $o .= '<tr><td class="num">' . e(date('M j, Y', (int)$r['created'])) . '</td><td>' . e(($r['email'] ?? '') ?: ($r['who'] ?? '')) . '</td><td>' . e($r['plan'] ?? '') . '</td><td class="num">' . $sale . '</td><td class="num">' . $com . '</td><td>' . $status . '</td></tr>';
  }
  return $o . '</tbody></table></details>';
}


/* ---------- One affiliate account across all sites (Joseph, 2026-12-08) ----------
 * "when affiliate signup it enrolls them in all programs across all sites so they don't have to register for each separately";
 * "If they try the system tells them that their already registered and it's the same link across all sites".
 * ClipNow affiliates and the App Planet USA Dog Lovers / Cat Lovers store affiliates share one account per email and ONE code
 * (maya42 here, MAYA42 there). Joining here also creates the store account (waiting for the owner's approval, like every store
 * sign-up); the store's sign-up page does the same for ClipNow (portal/affiliate-lib.php af_cn_join). The store data is
 * portal-data/affiliates.json, written with the store's own lock (<file>.lock) and a temp file + rename, exactly like its store_update(). */
const CN_STORE_SITE = 'https://appplanetusa.com';
function cn_store_file(): string { return (getenv('CLIPNOW_PORTAL_DATA') ?: CN_HOME . '/portal-data') . '/affiliates.json'; }
function cn_store_affs(): array { $f = cn_store_file(); $d = is_file($f) ? json_decode((string)@file_get_contents($f), true) : null; return (array)(is_array($d) ? ($d['list'] ?? []) : []); }
/** The store affiliate account for this email (not rejected ones), or null. */
function cn_store_aff(string $email): ?array {
  $email = strtolower($email);
  foreach (cn_store_affs() as $x) if (($x['email'] ?? '') === $email && ($x['status'] ?? '') !== 'rejected') return $x;
  return null;
}
function cn_store_update(callable $fn) {
  $f = cn_store_file(); if (!is_dir(dirname($f))) return null;
  $lk = fopen("$f.lock", 'c'); if (!$lk) return null;
  flock($lk, LOCK_EX);
  try {
    $raw = is_file($f) ? (string)file_get_contents($f) : '';
    $d = trim($raw) === '' ? [] : json_decode($raw, true);
    if (!is_array($d)) return null;   // can't read it: change nothing
    $ret = $fn($d);
    $json = json_encode($d, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE);
    $tmp = "$f.tmp-" . getmypid();
    if ($json === false || @file_put_contents($tmp, $json) !== strlen($json)) { @unlink($tmp); return null; }
    @chmod($tmp, 0640);
    if (!@rename($tmp, $f)) { @unlink($tmp); return null; }
    return $ret;
  } finally { flock($lk, LOCK_UN); fclose($lk); }
}
/** Store payout fields from a ClipNow handle ("Apple Pay: …" / "Zelle: …"). */
function cn_store_pay(string $handle): array {
  return preg_match('/^(Apple Pay|Zelle): (.+)$/', $handle, $m) ? [$m[1] === 'Apple Pay' ? 'applepay' : 'zelle', $m[2]] : ['', ''];
}
/** Enroll a ClipNow affiliate in the store program with the same code (waiting for approval). Returns the store code or ''. */
function cn_store_join(array $a): string {
  [$pay, $to] = cn_store_pay((string)($a['handle'] ?? ''));
  return (string)cn_store_update(function (&$d) use ($a, $pay, $to) {
    $d['list'] = $d['list'] ?? [];
    foreach ($d['list'] as $c => $x) if (($x['email'] ?? '') === $a['email'] && ($x['status'] ?? '') !== 'rejected') return $c;
    $c = strtoupper((string)$a['code']);
    if (!preg_match('/^[A-Z0-9]{4,16}$/', $c) || isset($d['list'][$c])) { $b = substr(preg_replace('/[^A-Z0-9]/', '', $c), 0, 10) ?: 'PAL'; do { $c = $b . random_int(10, 999); } while (isset($d['list'][$c])); }
    $d['list'][$c] = ['code' => $c, 'name' => (string)$a['name'], 'email' => (string)$a['email'], 'phone' => '', 'pay' => $pay, 'pay_to' => $to, 'where' => '',
      'status' => 'pending', 'token' => bin2hex(random_bytes(16)), 'created' => date('c'), 'approved' => '', 'payouts' => [], 'from' => 'clipnow',
      'log' => [['at' => date('c'), 'what' => 'signed up on ClipNow (one account on every site)']]];
    return $c;
  });
}
/** Keep the store payout in step when the affiliate saves it on their ClipNow dashboard. */
function cn_store_set_pay(string $email, string $handle): void {
  [$pay, $to] = cn_store_pay($handle); if ($pay === '') return;
  cn_store_update(function (&$d) use ($email, $pay, $to) {
    foreach (($d['list'] ?? []) as $c => $x) if (($x['email'] ?? '') === $email && ($x['status'] ?? '') !== 'rejected') { $d['list'][$c]['pay'] = $pay; $d['list'][$c]['pay_to'] = $to; }
  });
}
/** What the ClipNow dashboard shows about the store side of the same account. */
function cn_store_view(string $email): ?array {
  $x = cn_store_aff($email); if (!$x) return null;
  return ['status' => $x['status'], 'code' => $x['code'], 'page' => CN_STORE_SITE . '/portal/affiliate.php?t=' . $x['token'],
    'links' => $x['status'] === 'live' ? [['Dog Lovers', CN_STORE_SITE . '/doglovers/store/?a=' . $x['code']], ['Cat Lovers', CN_STORE_SITE . '/catlovers/store/?a=' . $x['code']]] : []];
}
