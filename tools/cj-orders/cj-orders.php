<?php
// CJ Dropshipping auto-orders for physical store products (Emma & Bailey pencils / crayons). Joseph, 2026-12-04:
// "Can we have this all one process without me doing it manually". TEST-MODE DRAFT: not deployed.
//
// Flow: Stripe checkout paid -> cs_deliver() calls cj_queue() -> cron `php cj-orders.php run` sends the order to CJ
// (createOrderV2, payType=3) and pays it from the CJ wallet (payBalanceV2) -> `track` emails the buyer the tracking number
// -> `report` emails Joseph once a day when an order is stuck.
//
// Files in portal-data (outside the website):
//   cj-key.txt      the CJ API key. Joseph pastes it himself. This code only sends it to CJ; it never logs or prints it.
//   cj-token.json   CJ access token cache (180 days), written by this file.
//   cj.json         settings, no secrets: {"mode":"off|dryrun|sandbox|live","per_order_cap":25,"daily_cap":150,
//                   "logistic":"CJPacket Ordinary","from":"CN","products":{"<store item id>":{"vid":"<CJ variant id>"}}}
//   cj-orders.json  one record per order (status: queued, dryrun, sent, paid, shipped, needs_ok, failed).
//   cj.log          one line per step, never contains the key, token or full address.
// Modes: off = do nothing; dryrun = write the exact order to cj.log, call nothing; sandbox = real CJ API with isSandbox=1
// (CJ's fake payment, no balance used, nothing ships); live = real orders paid from the CJ wallet, within the caps.
require_once __DIR__ . '/lib.php';

const CJ_STUCK_HOURS = 6;          // queued or unpaid this long -> report
const CJ_NO_TRACK_DAYS = 7;        // paid but no tracking number this long -> report

function cj_base(): string { return getenv('CJ_BASE') ?: 'https://developers.cjdropshipping.com/api2.0/v1'; }
function cj_cfg(): array {
  $c = store_read('cj');
  return $c + ['mode' => 'off', 'per_order_cap' => 0, 'daily_cap' => 0, 'logistic' => 'CJPacket Ordinary', 'from' => 'CN', 'products' => []];
}
function cj_log(string $msg): void { @file_put_contents(pd_dir() . '/cj.log', date('c') . "\t" . str_replace(["\n", "\r"], ' ', $msg) . "\n", FILE_APPEND | LOCK_EX); }
function cj_orders(): array { return (store_read('cj-orders') + ['orders' => []])['orders']; }
function cj_set(string $id, array $set): array {
  return store_update('cj-orders', function (&$d) use ($id, $set) { $d['orders'][$id] = array_merge($d['orders'][$id] ?? [], $set, ['updated' => date('c')]); return $d['orders'][$id]; });
}

// ---------------------------------------------------------------- CJ API
/** One CJ call. Returns data on success, throws with CJ's message otherwise. CJ allows 1 call per second. */
function cj_call(string $method, string $path, array $body = [], bool $auth = true) {
  static $last = 0.0; $wait = 1.05 - (microtime(true) - $last); if ($wait > 0) usleep((int)($wait * 1e6)); $last = microtime(true);
  $h = ['Content-Type: application/json'];
  if ($auth) $h[] = 'CJ-Access-Token: ' . cj_token();
  $ch = curl_init();
  curl_setopt_array($ch, [CURLOPT_URL => cj_base() . $path . ($method === 'GET' && $body ? '?' . http_build_query($body) : ''), CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT => 40, CURLOPT_HTTPHEADER => $h, CURLOPT_CUSTOMREQUEST => $method] + ($method === 'GET' ? [] : [CURLOPT_POSTFIELDS => json_encode($body)]));
  $raw = curl_exec($ch); $code = curl_getinfo($ch, CURLINFO_HTTP_CODE); $err = curl_error($ch); curl_close($ch);
  if ($raw === false) throw new RuntimeException("couldn't reach CJ: $err");
  $j = json_decode((string)$raw, true);
  if (!is_array($j) || empty($j['result'])) throw new RuntimeException('CJ ' . $path . ': ' . (is_array($j) ? ($j['code'] ?? '') . ' ' . ($j['message'] ?? '') : "HTTP $code"));
  return $j['data'] ?? null;
}
/** Access token from the cache, or a new one from the key file. The key is read here and only sent to CJ. */
function cj_token(): string {
  $f = pd_dir() . '/cj-token.json'; $t = json_decode((string)@file_get_contents($f), true);
  if (is_array($t) && ($t['token'] ?? '') !== '' && ($t['expires'] ?? 0) > time() + 86400) return $t['token'];
  $key = trim((string)@file_get_contents(pd_dir() . '/cj-key.txt'));
  if ($key === '') throw new RuntimeException('no CJ API key saved yet (portal-data/cj-key.txt)');
  $d = cj_call('POST', '/authentication/getAccessToken', ['apiKey' => $key], false);
  $tok = (string)($d['accessToken'] ?? ''); if ($tok === '') throw new RuntimeException('CJ gave no access token');
  $exp = strtotime((string)($d['accessTokenExpiryDate'] ?? '')) ?: time() + 30 * 86400;
  @file_put_contents($f, json_encode(['token' => $tok, 'expires' => $exp]), LOCK_EX); @chmod($f, 0600);
  cj_log('new CJ access token, valid until ' . date('Y-m-d', $exp));
  return $tok;
}

// ---------------------------------------------------------------- queue (called by cs_deliver for a paid store order)
/** Shipping address from a paid Checkout Session (API 2025-03-31.basil puts it in collected_information). */
function cj_address(array $s): ?array {
  $sd = $s['collected_information']['shipping_details'] ?? $s['shipping_details'] ?? null; $a = $sd['address'] ?? null;
  if (!is_array($a) || ($a['line1'] ?? '') === '' || ($a['country'] ?? '') === '') return null;
  return ['name' => (string)($sd['name'] ?? $s['customer_details']['name'] ?? ''), 'line1' => (string)$a['line1'], 'line2' => (string)($a['line2'] ?? ''),
    'city' => (string)($a['city'] ?? ''), 'state' => (string)($a['state'] ?? ''), 'zip' => (string)($a['postal_code'] ?? ''), 'country' => strtoupper((string)$a['country']),
    'phone' => (string)($s['customer_details']['phone'] ?? '')];
}
/** Queue one paid order. Idempotent: the Stripe reference is the order id here and the orderNumber at CJ. Returns the record or null. */
function cj_queue(array $s, string $item, int $qty = 1): ?array {
  $ref = (string)($s['client_reference_id'] ?? ''); $p = cj_cfg()['products'][$item] ?? null;
  if ($ref === '' || !$p) return null;
  if (isset(cj_orders()[$ref])) return cj_orders()[$ref];
  $addr = cj_address($s);
  $rec = cj_set($ref, ['id' => $ref, 'session' => (string)($s['id'] ?? ''), 'item' => $item, 'vid' => (string)$p['vid'], 'qty' => max(1, $qty),
    'email' => norm_email((string)($s['customer_details']['email'] ?? '')), 'paid_usd' => round(((int)($s['amount_total'] ?? 0)) / 100, 2), 'addr' => $addr,
    'status' => $addr ? 'queued' : 'failed', 'error' => $addr ? '' : 'no shipping address on the Stripe payment', 'created' => date('c'), 'tries' => 0]);
  cj_log("$ref queued ($item x{$rec['qty']})" . ($addr ? '' : ' FAILED: no address'));
  return $rec;
}

// ---------------------------------------------------------------- run: send queued orders to CJ and pay them
function cj_payload(array $o, array $cfg, bool $sandbox): array {
  $a = $o['addr'];
  return ['orderNumber' => $o['id'], 'shippingCountryCode' => $a['country'], 'shippingCountry' => $a['country'], 'shippingProvince' => $a['state'],
    'shippingCity' => $a['city'], 'shippingZip' => $a['zip'], 'shippingCustomerName' => $a['name'], 'shippingAddress' => $a['line1'], 'shippingAddress2' => $a['line2'],
    'shippingPhone' => $a['phone'], 'email' => '', 'remark' => 'Emma & Bailey store order', 'logisticName' => (string)$cfg['logistic'], 'fromCountryCode' => (string)$cfg['from'],
    'payType' => 3, 'isSandbox' => $sandbox ? 1 : 0, 'platform' => 'Api', 'storeOrderTime' => strtotime((string)$o['created']) ?: time(),
    'products' => [['vid' => $o['vid'], 'quantity' => (int)$o['qty'], 'storeLineItemId' => $o['id'] . '-1']]];
}
/** What the CJ wallet has paid today in live mode (for the daily cap). */
function cj_spent_today(): float {
  $t = 0.0; foreach (cj_orders() as $o) if (empty($o['sandbox']) && substr((string)($o['paid_at'] ?? ''), 0, 10) === date('Y-m-d')) $t += (float)($o['cj_cost'] ?? 0);
  return $t;
}
function cj_run(): string {
  $cfg = cj_cfg(); $mode = (string)$cfg['mode']; $n = 0;
  if (!in_array($mode, ['dryrun', 'sandbox', 'live'], true)) return 'mode is off: nothing sent';
  foreach (cj_orders() as $id => $o) {
    if (!in_array($o['status'], ['queued', 'sent'], true)) continue;
    try {
      if ($mode === 'dryrun') {
        cj_log("$id DRY RUN, would send: " . json_encode(cj_payload($o, $cfg, false), JSON_UNESCAPED_SLASHES));
        cj_set($id, ['status' => 'dryrun']); $n++; continue;
      }
      $sandbox = $mode === 'sandbox';
      if ($o['status'] === 'queued') {   // 1) create the CJ order without paying (CJ dedups on orderNumber)
        $d = cj_call('POST', '/shopping/order/createOrderV2', cj_payload($o, $cfg, $sandbox));
        $o = cj_set($id, ['status' => 'sent', 'cj_order' => (string)($d['orderId'] ?? ''), 'shipment' => (string)($d['shipmentOrderId'] ?? ''),
          'cj_cost' => (float)($d['orderAmount'] ?? $d['actualPayment'] ?? 0), 'sandbox' => $sandbox, 'tries' => ($o['tries'] ?? 0) + 1]);
        cj_log("$id created at CJ: order {$o['cj_order']}, cost \${$o['cj_cost']}" . ($sandbox ? ' (sandbox)' : ''));
      }
      // 2) money guard before paying: per-order cap, daily cap, and never more than the customer paid us
      if (!$sandbox) {
        $why = '';
        if ($o['cj_cost'] <= 0) $why = 'CJ returned no price';
        elseif ($o['cj_cost'] > (float)$cfg['per_order_cap']) $why = "CJ cost \${$o['cj_cost']} is over the per-order limit \${$cfg['per_order_cap']}";
        elseif (cj_spent_today() + $o['cj_cost'] > (float)$cfg['daily_cap']) $why = "today's CJ spending would pass the daily limit \${$cfg['daily_cap']}";
        elseif ($o['cj_cost'] > $o['paid_usd']) $why = "CJ cost \${$o['cj_cost']} is more than the customer paid (\${$o['paid_usd']})";
        if ($why !== '') { cj_set($id, ['status' => 'needs_ok', 'error' => $why]); cj_log("$id NOT PAID: $why"); continue; }
      }
      if (($o['shipment'] ?? '') === '') throw new RuntimeException('CJ gave no shipment order id to pay');
      cj_call('POST', '/shopping/pay/payBalanceV2', ['shipmentOrderId' => $o['shipment']]);   // sandbox orders: CJ's fake payment
      cj_set($id, ['status' => 'paid', 'paid_at' => date('c'), 'error' => '']); cj_log("$id paid from CJ wallet" . ($sandbox ? ' (sandbox, no money)' : ''));
      $n++;
    } catch (Throwable $e) {
      $tries = (int)(cj_orders()[$id]['tries'] ?? 0) + 1;
      cj_set($id, ['error' => $e->getMessage(), 'tries' => $tries] + ($tries >= 5 ? ['status' => 'failed'] : []));
      cj_log("$id error (try $tries): " . $e->getMessage());
    }
  }
  return "$mode: $n order(s) handled";
}

// ---------------------------------------------------------------- track: tracking number -> email the buyer once
function cj_track(): string {
  $n = 0;
  foreach (cj_orders() as $id => $o) {
    if ($o['status'] !== 'paid' || ($o['cj_order'] ?? '') === '') continue;
    try {
      $d = cj_call('GET', '/shopping/order/getOrderDetail', ['orderId' => $o['cj_order']]);
      $tn = (string)($d['trackNumber'] ?? ''); if ($tn === '') continue;
      $o = cj_set($id, ['status' => 'shipped', 'track' => $tn, 'carrier' => (string)($d['logisticName'] ?? ''), 'shipped_at' => date('c')]);
      if ($o['email'] !== '' && empty($o['sandbox'])) cj_set($id, ['track_emailed' => cj_track_mail($o)]);
      cj_log("$id shipped, tracking $tn"); $n++;
    } catch (Throwable $e) { cj_log("$id tracking check failed: " . $e->getMessage()); }
  }
  return "$n new tracking number(s)";
}
function cj_track_mail(array $o): bool {
  return send_mail_text($o['email'], 'Your Emma & Bailey order has shipped',
    "Hi,\n\nGood news: your order is on its way.\n\nTracking number: {$o['track']}\nTrack it here: https://www.17track.net/en/track?nums=" . rawurlencode($o['track']) . "\n\n"
    . "Tracking can take a day or two to show the first update.\n\nQuestions? Just reply to this email.\n\nEmma & Bailey\n", 'info@georgialea.com', 'Emma and Bailey');
}

// ---------------------------------------------------------------- report: daily email to Joseph when something is stuck
function cj_stuck(): array {
  $out = []; $now = time();
  foreach (cj_orders() as $id => $o) {
    $age = ($now - (strtotime((string)$o['created']) ?: $now)) / 3600;
    $why = match (true) {
      $o['status'] === 'failed' => 'FAILED: ' . $o['error'],
      $o['status'] === 'needs_ok' => 'Waiting for your OK: ' . $o['error'],
      in_array($o['status'], ['queued', 'sent'], true) && $age > CJ_STUCK_HOURS => 'Not sent/paid at CJ after ' . (int)$age . ' hours' . ($o['error'] ? ' (' . $o['error'] . ')' : ''),
      $o['status'] === 'paid' && $age > CJ_NO_TRACK_DAYS * 24 => 'Paid at CJ but no tracking number after ' . (int)($age / 24) . ' days',
      default => '',
    };
    if ($why !== '') $out[$id] = $why;
  }
  return $out;
}
function cj_report(): string {
  $s = cj_stuck(); if (!$s) return 'nothing stuck';
  $body = "These store orders need a look (CJ Dropshipping):\n\n";
  foreach ($s as $id => $why) { $o = cj_orders()[$id]; $body .= "- $id ({$o['item']} x{$o['qty']}, {$o['email']}): $why\n"; }
  $body .= "\nMode: " . cj_cfg()['mode'] . ". Log: portal-data/cj.log\n";
  send_mail_text(PORTAL_NOTIFY, 'Store orders stuck at CJ: ' . count($s), $body);
  return count($s) . ' stuck order(s) emailed';
}

// ---------------------------------------------------------------- command line only (cron), never from the web
if (PHP_SAPI !== 'cli' || realpath($_SERVER['SCRIPT_FILENAME'] ?? '') !== __FILE__) return;
$cmd = $argv[1] ?? '';
$fn = ['run' => 'cj_run', 'track' => 'cj_track', 'report' => 'cj_report'][$cmd] ?? null;
if (!$fn) { fwrite(STDERR, "usage: php cj-orders.php run|track|report\n"); exit(2); }
echo $fn(), "\n";
