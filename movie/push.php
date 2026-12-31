<?php
// Phone notifications for one order (Joseph, 2026-12-31: "Yes build the free notifications").
// GET  push.php?vapid=1                     -> the site's public notification key
// POST push.php  {"k": KEY, "sub": {...}}  -> keeps this phone's subscription with the order and sends a "notifications are on" test
declare(strict_types=1);
require __DIR__ . '/lib.php';
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex, nofollow');
function out(int $c, array $a): never { http_response_code($c); echo json_encode($a); exit; }
if (isset($_GET['vapid'])) out(200, ['key' => push_keys()['public']]);
if ($_SERVER['REQUEST_METHOD'] !== 'POST') out(405, ['ok' => false]);
$in = json_decode((string)file_get_contents('php://input', false, null, 0, 8000), true) ?: [];
$key = clean_key((string)($in['k'] ?? '')); $o = $key !== '' ? load_order($key) : null;
if (!$o) out(404, ['ok' => false, 'error' => 'Order not found.']);
$sub = $in['sub'] ?? null; $ep = (string)($sub['endpoint'] ?? '');
if (!is_array($sub) || strlen($ep) > 1000 || !push_host_ok($ep) || strlen(b64u_dec((string)($sub['keys']['p256dh'] ?? ''))) !== 65
    || strlen(b64u_dec((string)($sub['keys']['auth'] ?? ''))) !== 16) out(422, ['ok' => false, 'error' => 'This phone did not give a usable subscription.']);
$dev = substr(preg_replace('/[^a-z0-9]/', '', (string)($in['dev'] ?? '')), 0, 40);   // one sign-up per device: a new one replaces that device's old one (2026-12-31)
$clean = ['endpoint' => $ep, 'keys' => ['p256dh' => (string)$sub['keys']['p256dh'], 'auth' => (string)$sub['keys']['auth']], 'at' => gmdate('c'), 'dev' => $dev];
$subs = array_values(array_filter(push_subs($key), fn($s) => ($s['endpoint'] ?? '') !== $ep && ($dev === '' || ($s['dev'] ?? '') !== $dev)));
$subs[] = $clean; $subs = array_slice($subs, -5);   // at most 5 phones per order
file_put_contents(order_dir($key) . '/push.json', json_encode($subs), LOCK_EX);
$name = names_of($o);
$c = !empty($in['quiet']) ? 0 : push_send($clean, ['title' => 'Notifications are on 🔔', 'body' => $o['status'] === 'delivered' ? "$name's movie is ready to watch." : "We'll let you know the moment $name's " . (in_array($o['status'], ['new'], true) ? 'free preview' : 'movie') . ' is ready.', 'url' => preview_url($key)]);
out(200, ['ok' => true, 'test' => $c]);
