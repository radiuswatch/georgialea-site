<?php
/* Buttons on the private movie preview review page (Joseph, 2026-12-31: "There isn't any buttons to approve or decline or redo").
 * The page (concepts/movie-review-XXXX/, made by movie-preview.php) posts here with the order key and the page's own token.
 *   approve: the Real preview goes on the customer's page, then the Cartoon one, which emails the customer (same as auto.sh post)
 *   redo:    both pictures and clips are created again within a minute (about 124 credits, at most 2 redos per order)
 *   decline: nothing is sent; the review page is removed and the hourly run leaves the order alone */
declare(strict_types=1);
require_once __DIR__ . '/lib.php';
header('Content-Type: text/html; charset=utf-8'); header('Cache-Control: no-store'); header('X-Robots-Tag: noindex, nofollow');
$TMP = ST_DATA . '/tmp'; $CON = '/home1/thrypjmy/public_html/appplanetusa/concepts';
function page(string $title, string $body): never {
  echo '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">'
    . '<title>' . htmlspecialchars($title) . '</title><style>body{font-family:-apple-system,system-ui,sans-serif;background:#111;color:#fff;margin:0;padding:28px 18px;text-align:center}'
    . 'h1{font-size:24px}p{font-size:18px;line-height:1.5;color:#ddd}.b{display:inline-block;margin:8px;padding:14px 26px;border-radius:999px;border:0;font-size:18px;font-weight:700;cursor:pointer}'
    . '.ok{background:#2f9e5b;color:#fff}.re{background:#f7c948;color:#1b1f3a}.no{background:#c0392b;color:#fff}.gr{background:#444;color:#fff}</style></head><body>'
    . "<h1>" . htmlspecialchars($title) . "</h1>$body</body></html>";
  exit;
}
$k = (string)($_POST['k'] ?? $_GET['k'] ?? ''); $t = (string)($_POST['t'] ?? $_GET['t'] ?? ''); $a = (string)($_POST['a'] ?? $_GET['a'] ?? '');
if (!preg_match('/^[A-Za-z0-9]{10,40}$/', $k) || !preg_match('/^[0-9a-f]{32}$/', $t)) page('Not found', '<p>This link is not valid.</p>');
$sf = "$TMP/mvauto_$k.json"; $s = st_read($sf, []);
if (!$s || !hash_equals((string)($s['token'] ?? ''), $t)) page('Not found', '<p>This link is not valid any more.</p>');
$name = 'this preview';
$o = json_decode((string)@file_get_contents("/home1/thrypjmy/movie-orders/orders/$k/order.json"), true) ?: [];
if (!empty($o['child']['name'])) $name = htmlspecialchars((string)$o['child']['name']) . "'s preview";
$hid = '<input type="hidden" name="k" value="' . $k . '"><input type="hidden" name="t" value="' . $t . '">';
$back = '<p><a class="b gr" href="' . htmlspecialchars((string)($s['page'] ?? '/')) . '">Back to the preview</a></p>';
$removePage = function () use ($s, $CON, $TMP, $k) {
  $p = trim((string)@file_get_contents("$TMP/mv_{$k}_page.txt"));
  if (preg_match('/^movie-review-[0-9a-f]{12}$/', $p)) { $d = "$CON/$p"; foreach (glob("$d/{,.}[!.]*", GLOB_BRACE) ?: [] as $x) @unlink($x); @rmdir($d); }
  @unlink("$TMP/mv_{$k}_page.txt");
};
$history = function (string $note) use ($k) {
  $f = "/home1/thrypjmy/movie-orders/orders/$k/order.json"; $o = json_decode((string)@file_get_contents($f), true) ?: [];
  if (!$o) return; $o['history'][] = ['at' => gmdate('c'), 'status' => $o['status'] ?? '', 'note' => $note];
  @file_put_contents($f, json_encode($o, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE));
};
if (in_array($s['stage'] ?? '', ['approved', 'declined'], true)) page('Already done', '<p>' . $name . ' was already ' . $s['stage'] . '.</p>');
if ($_SERVER['REQUEST_METHOD'] !== 'POST' || empty($_POST['sure'])) {   // first tap: ask once, so a stray tap does nothing
  $q = ['approve' => ['Send ' . $name . ' to the customer?', 'Both clips go on their preview page and they get the "your preview is ready" email.', 'ok', 'Yes, send it'],
        'redo' => ['Create ' . $name . ' again?', 'Both pictures and clips are created again from the start (about 124 credits, $1.24). The new review link comes by email in about 7 minutes.', 're', 'Yes, create it again'],
        'decline' => ['Decline ' . $name . '?', 'Nothing is sent to the customer and this review page is removed.', 'no', 'Yes, decline']][$a] ?? null;
  if (!$q) page('Not found', '<p>Unknown button.</p>');
  page($q[0], "<p>{$q[1]}</p><form method=\"post\">$hid<input type=\"hidden\" name=\"a\" value=\"$a\"><input type=\"hidden\" name=\"sure\" value=\"1\"><button class=\"b {$q[2]}\">{$q[3]}</button></form>$back");
}
if (($s['stage'] ?? '') !== 'done') page('Please wait', '<p>The new preview is still being created. You will get an email with the link when it is ready.</p>');
if ($a === 'approve') {
  $admin = trim((string)@file_get_contents('/home1/thrypjmy/movie-orders/admin.key'));
  if ($admin === '') page('Something went wrong', '<p>The movie site key is missing on the server. Nothing was sent.</p>');
  $out = [];
  foreach ([['real', 'preview_real', '0'], ['cartoon', 'preview', '1']] as [$st, $kind, $notify]) {
    $f = "$TMP/mv_{$k}_$st.mp4"; if (!is_file($f)) page('Something went wrong', "<p>The $st clip is missing. Nothing more was sent.</p>");
    $ch = curl_init('https://doglovers.space/movie/admin/api.php');
    curl_setopt_array($ch, [CURLOPT_POST => true, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 120, CURLOPT_HTTPHEADER => ['X-Admin-Key: ' . $admin], CURLOPT_COOKIE => 'humans_21909=1',
      CURLOPT_POSTFIELDS => ['a' => 'upload', 'k' => $k, 'kind' => $kind, 'notify' => $notify, 'file' => new CURLFile($f, 'video/mp4')]]);
    $r = json_decode((string)curl_exec($ch), true) ?: []; $code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
    if ($code !== 200) page('Something went wrong', "<p>The $st clip did not go up (error $code). Try again in a minute.</p>$back");
    $out[] = $st; @unlink($f);
  }
  $removePage(); $s['stage'] = 'approved'; $s['t_approved'] = date('c'); st_write($sf, $s);
  $history('owner approved the preview from the review page');
  page('Sent ✓', '<p>' . $name . ' is now on the customer\'s page and they got the email. Both styles are there for them to pick.</p>');
}
if ($a === 'redo') {
  if ((int)($s['redos'] ?? 0) >= 2) page('Redo limit', '<p>This order was already created again twice. Tell me in the session what to change.</p>' . $back);
  $removePage(); foreach (['real', 'cartoon'] as $st) @unlink("$TMP/mv_{$k}_$st.mp4");
  $n = ['key' => $k, 'adventure' => $s['adventure'], 'stage' => 'start', 'spent' => 0, 'jobs' => [], 't_order' => date('c'), 't_start' => date('c'),
    'redos' => (int)($s['redos'] ?? 0) + 1, 'spent_before' => (int)($s['spent_before'] ?? 0) + (int)$s['spent']];
  st_write($sf, $n); $history('owner asked for the preview to be created again');
  page('Creating it again', '<p>Both clips are being created again now. The new review link comes by email in about 7 minutes.</p>');
}
if ($a === 'decline') {
  $removePage(); foreach (['real', 'cartoon'] as $st) @unlink("$TMP/mv_{$k}_$st.mp4");
  $s['stage'] = 'declined'; $s['t_declined'] = date('c'); st_write($sf, $s); $history('owner declined the preview; nothing sent');
  page('Declined', '<p>Nothing was sent to the customer. Tell me in the session if you want something different for this order.</p>');
}
page('Not found', '<p>Unknown button.</p>');
