<?php
/**
 * Example endpoint a site copies as its own pay.php (switched off until helcim_on('<site>') is true).
 * The site fills in the two functions: the price comes from the site's own order record, never the browser.
 */
require_once __DIR__ . '/helcim.php';
const HELCIM_SITE = 'example';

/** Returns ['cents' => int, 'label' => string] for an unpaid order, or null. */
function site_order(string $ref): ?array { return null; }
/** Marks the order paid (and sends the usual thank-you emails). */
function site_paid(string $ref, int $transactionId, int $cents): void {}

header('Content-Type: application/json'); header('Cache-Control: no-store');

// Helcim webhook (set its URL in Helcim: All Tools > Integrations > Webhooks, event "cardTransaction").
if (isset($_SERVER['HTTP_WEBHOOK_SIGNATURE'])) {
  $body = (string)file_get_contents('php://input');
  if (!helcim_webhook_ok((string)($_SERVER['HTTP_WEBHOOK_ID'] ?? ''), (string)($_SERVER['HTTP_WEBHOOK_TIMESTAMP'] ?? ''), $body, (string)$_SERVER['HTTP_WEBHOOK_SIGNATURE'])) {
    http_response_code(401); exit('{}');
  }
  $ev = json_decode($body, true);
  $tx = (int)($ev['id'] ?? 0);
  if (($ev['type'] ?? '') === 'cardTransaction' && $tx > 0 && !is_file(helcim_data_dir() . "/used/$tx.json")) {
    // A payment the page never confirmed (customer closed the tab): flag it so no paid order is missed.
    file_put_contents(helcim_data_dir() . '/unmatched.log', gmdate('c') . " tx $tx\n", FILE_APPEND | LOCK_EX);
  }
  exit('{}');
}

$in = json_decode((string)file_get_contents('php://input'), true) ?: [];
$ref = (string)($in['ref'] ?? '');
if (!helcim_on(HELCIM_SITE)) exit(json_encode(['error' => 'Card payments by this method are not open yet.']));
if (!preg_match('/^[A-Za-z0-9_\-]{3,64}$/', $ref) || !($o = site_order($ref))) exit(json_encode(['error' => 'Order not found.']));

if (($in['action'] ?? '') === 'start') exit(json_encode(helcim_start(HELCIM_SITE, $ref, (int)$o['cents'], (string)$o['label'])));
if (($in['action'] ?? '') === 'confirm') {
  $r = helcim_confirm((string)($in['checkoutToken'] ?? ''), $in['eventMessage'] ?? null);
  if (!empty($r['ok']) && $r['ref'] === $ref) { site_paid($ref, (int)$r['transactionId'], (int)$r['cents']); exit(json_encode(['ok' => true])); }
  exit(json_encode(['error' => $r['error'] ?? 'Payment not confirmed.']));
}
exit(json_encode(['error' => 'Unknown request.']));
