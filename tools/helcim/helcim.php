<?php
/**
 * Helcim card checkout (HelcimPay.js), shared by our sites.
 *
 * SWITCHED OFF until Joseph turns a site on: helcim_on() is false unless the config file
 * (outside public_html, never in this repo) has an api_token AND "enabled": {"<site>": true}.
 *
 * Config file: HELCIM_FILE or /home1/thrypjmy/portal-data/helcim.json
 *   {"api_token": "...", "webhook_verifier_token": "...", "enabled": {"movie": false, "studio": false}}
 * Working data (open checkouts, used transactions): HELCIM_DATA or /home1/thrypjmy/portal-data/helcim/
 *
 * Card numbers never touch our servers: the card box is Helcim's own iframe. We only ever see a
 * transaction id, and every payment is confirmed by asking Helcim directly (never trusting the browser).
 * Docs: https://devdocs.helcim.com/docs/overview-of-helcimpayjs
 */

function helcim_config(): array {
  static $c = null;
  if ($c === null) {
    $j = json_decode((string)@file_get_contents(getenv('HELCIM_FILE') ?: '/home1/thrypjmy/portal-data/helcim.json'), true);
    $c = is_array($j) ? $j : [];
  }
  return $c;
}

/** True only when Helcim is set up AND switched on for this site. */
function helcim_on(string $site): bool {
  $c = helcim_config();
  return ($c['api_token'] ?? '') !== '' && (($c['enabled'][$site] ?? false) === true);
}

function helcim_data_dir(): string {
  $d = rtrim(getenv('HELCIM_DATA') ?: '/home1/thrypjmy/portal-data/helcim', '/');
  foreach (['', '/open', '/used'] as $s) if (!is_dir($d . $s)) @mkdir($d . $s, 0700, true);
  return $d;
}

/** Calls the Helcim API. Returns the decoded answer, or ['errors' => [...]] . */
function helcim_api(string $method, string $path, ?array $body = null, string $idem = ''): array {
  $token = (string)(helcim_config()['api_token'] ?? '');
  if ($token === '') return ['errors' => ['Helcim is not set up']];
  $h = ['api-token: ' . $token, 'accept: application/json', 'content-type: application/json'];
  if ($idem !== '') $h[] = 'idempotency-key: ' . $idem;
  $ch = curl_init((getenv('HELCIM_BASE') ?: 'https://api.helcim.com') . $path);
  curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 30, CURLOPT_HTTPHEADER => $h, CURLOPT_CUSTOMREQUEST => $method]
    + ($body === null ? [] : [CURLOPT_POSTFIELDS => json_encode($body)]));
  $r = curl_exec($ch); $code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
  $j = json_decode((string)$r, true);
  if (!is_array($j)) return ['errors' => ['Helcim did not answer (HTTP ' . $code . ')']];
  if ($code >= 400 && empty($j['errors'])) $j['errors'] = ['HTTP ' . $code];
  return $j;
}

function helcim_safe_token(string $t): bool { return (bool)preg_match('/^[A-Za-z0-9_\-]{8,200}$/', $t); }

/**
 * Opens a Helcim checkout for one order. $ref is our own order reference (e.g. "movie:KEY").
 * Returns ['checkoutToken' => ...] for the page (the secret token stays on the server), or ['error' => ...].
 */
function helcim_start(string $site, string $ref, int $cents, string $label = ''): array {
  if (!helcim_on($site)) return ['error' => 'Helcim is switched off'];
  if ($cents < 50) return ['error' => 'amount too small'];
  $r = helcim_api('POST', '/v2/helcim-pay/initialize', ['paymentType' => 'purchase', 'amount' => round($cents / 100, 2), 'currency' => 'USD', 'language' => 'en']);
  $ct = (string)($r['checkoutToken'] ?? ''); $st = (string)($r['secretToken'] ?? '');
  if (!helcim_safe_token($ct) || $st === '') { error_log("helcim start $site $ref: " . json_encode($r['errors'] ?? $r)); return ['error' => 'could not open the card form']; }
  file_put_contents(helcim_data_dir() . "/open/$ct.json", json_encode(['site' => $site, 'ref' => $ref, 'cents' => $cents, 'label' => $label,
    'secret' => $st, 'created' => time()]), LOCK_EX);
  @chmod(helcim_data_dir() . "/open/$ct.json", 0600);
  return ['checkoutToken' => $ct];
}

/** The transaction data and hash from HelcimPay.js's SUCCESS message (both documented layouts). */
function helcim_parse_event($msg): array {
  if (is_string($msg)) $msg = json_decode($msg, true);
  if (!is_array($msg)) return [null, ''];
  $d = $msg['data'] ?? null;
  if (is_array($d) && isset($d['data']) && is_array($d['data'])) return [$d['data'], (string)($d['hash'] ?? $msg['hash'] ?? '')];
  return [is_array($d) ? $d : null, (string)($msg['hash'] ?? '')];
}

/** Helcim's hash check: sha256 of the JSON-encoded transaction data followed by the secret token. */
function helcim_hash_ok(array $data, string $hash, string $secret): bool {
  if ($hash === '' || $secret === '') return false;
  foreach ([json_encode($data), json_encode($data, JSON_UNESCAPED_SLASHES)] as $enc)
    if (hash_equals(hash('sha256', $enc . $secret), strtolower($hash))) return true;
  return false;
}

/**
 * Confirms a payment after the card form says SUCCESS. Never trusts the browser: the transaction is
 * signed with this checkout's secret (Helcim's hash), then fetched from Helcim and must be APPROVED, a purchase, in USD,
 * for at least the order amount, and unused.
 * Returns ['ok' => true, 'site', 'ref', 'transactionId', 'cents', 'hash_ok'] or ['error' => ...].
 */
function helcim_confirm(string $checkoutToken, $eventMessage): array {
  if (!helcim_safe_token($checkoutToken)) return ['error' => 'bad checkout'];
  $f = helcim_data_dir() . "/open/$checkoutToken.json";
  $open = json_decode((string)@file_get_contents($f), true);
  if (!is_array($open)) return ['error' => 'checkout not found'];
  if (!helcim_on($open['site'])) return ['error' => 'Helcim is switched off'];
  [$data, $hash] = helcim_parse_event($eventMessage);
  $tx = (int)($data['transactionId'] ?? 0);
  if ($tx <= 0) return ['error' => 'no transaction'];
  // The result must be signed with THIS checkout's secret, so another customer's payment id can't be passed off as this order's.
  if (!is_array($data) || !helcim_hash_ok($data, $hash, (string)$open['secret'])) { error_log("helcim confirm {$open['ref']}: hash did not match"); return ['error' => 'payment could not be verified'];}
  $used = helcim_data_dir() . "/used/$tx.json";
  if (is_file($used)) return ['error' => 'transaction already used'];
  $t = helcim_api('GET', '/v2/card-transactions/' . $tx);
  $cents = (int)round(((float)($t['amount'] ?? 0)) * 100);
  if (strtoupper((string)($t['status'] ?? '')) !== 'APPROVED' || strtolower((string)($t['type'] ?? '')) !== 'purchase'
      || strtoupper((string)($t['currency'] ?? 'USD')) !== 'USD' || $cents < (int)$open['cents']) {
    error_log("helcim confirm {$open['ref']} tx $tx not accepted: " . json_encode(['status' => $t['status'] ?? null, 'type' => $t['type'] ?? null, 'amount' => $t['amount'] ?? null, 'errors' => $t['errors'] ?? null]));
    return ['error' => 'payment not approved'];
  }
  $rec = ['site' => $open['site'], 'ref' => $open['ref'], 'transactionId' => $tx, 'cents' => $cents, 'hash_ok' => true, 'at' => gmdate('c')];
  if (!@file_put_contents($used, json_encode($rec), LOCK_EX)) return ['error' => 'could not record payment'];
  @unlink($f);
  return ['ok' => true] + $rec;
}

/** Checks a Helcim webhook's signature (HMAC-SHA256 of "id.timestamp.body", key = base64-decoded verifier token). */
function helcim_webhook_ok(string $id, string $timestamp, string $body, string $sigHeader): bool {
  $vt = (string)(helcim_config()['webhook_verifier_token'] ?? '');
  if ($vt === '' || $id === '' || !ctype_digit($timestamp) || abs(time() - (int)$timestamp) > 600) return false;
  $want = base64_encode(hash_hmac('sha256', "$id.$timestamp.$body", (string)base64_decode($vt), true));
  foreach (preg_split('/\s+/', trim($sigHeader)) as $s)
    if (str_starts_with($s, 'v1,') && hash_equals($want, substr($s, 3))) return true;
  return false;
}

/** Refunds all or part of a Helcim payment. Returns the Helcim answer (status APPROVED on success). */
function helcim_refund(int $transactionId, int $cents, string $ip = '127.0.0.1'): array {
  return helcim_api('POST', '/v2/payment/refund', ['originalTransactionId' => $transactionId, 'amount' => round($cents / 100, 2), 'ipAddress' => $ip, 'ecommerce' => true],
    bin2hex(random_bytes(16)));
}

/** Removes open checkouts older than 2 hours (Helcim's tokens expire after 60 minutes). */
function helcim_cleanup(): int {
  $n = 0;
  foreach (glob(helcim_data_dir() . '/open/*.json') ?: [] as $f) if (filemtime($f) < time() - 7200 && @unlink($f)) $n++;
  return $n;
}
