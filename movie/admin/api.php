<?php
// Producer API. Every call needs the header  X-Admin-Key: <contents of MOVIE_DATA/admin.key>.
//   GET  api.php?a=list[&status=new]          orders (newest first); also deletes photos that are due
//   GET  api.php?a=order&k=KEY                one order
//   GET  api.php?a=photo&k=KEY                the child's photo (JPEG)
//   POST api.php  a=upload k=KEY kind=preview|preview_real|movie|coloring|poster file=@…   preview = Cartoon, preview_real = Real movie;
//                                                              either preview -> status preview_ready + email (notify=0: no email),
//                                                              movie -> status awaiting_approval + alert to the owner
//   POST api.php  a=approve k=KEY                              owner approved: status delivered + email to the customer
//   (the owner's Redo button sets status redo_requested with his notes in order.redo; list?status=redo_requested finds them)
//   POST api.php  a=status k=KEY status=paid|in_production|cancelled|… note=…
//   POST api.php  a=ad_new angle=ID hook=JSON hook2=JSON caption=… video=@reel.mp4 poster=@poster.jpg   daily ad agent: store + email the owner
//   GET  api.php?a=ads[&status=review|approved|redo|skipped]   the agent's reels, newest first (redo ones carry the owner's note)
//   POST api.php  a=ad_status id=ID status=replaced|posted note=…   the agent marks a reel it remade (redo) or posted (step 2)
// Client: tools/movie/producer.sh
declare(strict_types=1);
require dirname(__DIR__) . '/lib.php';
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex');
function out(int $c, $a): never { http_response_code($c); header('Content-Type: application/json'); echo json_encode($a, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE); exit; }

$want = trim((string)@file_get_contents(data_dir() . '/admin.key'));
$got = (string)($_SERVER['HTTP_X_ADMIN_KEY'] ?? '');
if (strlen($want) < 24 || !hash_equals($want, $got)) { mv_sec('admin_key_bad', 'movie producer key'); usleep(400000); out(403, ['ok' => false, 'error' => 'forbidden']); }

$a = $_REQUEST['a'] ?? '';
$key = clean_key($_REQUEST['k'] ?? '');
$o = $key !== '' ? load_order($key) : null;
if ($key !== '' && !$o) out(404, ['ok' => false, 'error' => 'no such order']);
$log = function (array &$o, string $status, string $note = '') { $o['status'] = $status; $o['history'][] = ['at' => gmdate('c'), 'status' => $status] + ($note !== '' ? ['note' => $note] : []); };

switch ($a) {
  case 'ad_new':
    if ($_SERVER['REQUEST_METHOD'] !== 'POST') out(405, ['ok' => false]);
    $v = $_FILES['video'] ?? null; $p = $_FILES['poster'] ?? null;
    if (!$v || $v['error'] !== UPLOAD_ERR_OK || !$p || $p['error'] !== UPLOAD_ERR_OK) out(400, ['ok' => false, 'error' => 'video and poster required']);
    $fi = new finfo(FILEINFO_MIME_TYPE);
    if ($fi->file($v['tmp_name']) !== 'video/mp4' || $fi->file($p['tmp_name']) !== 'image/jpeg') out(400, ['ok' => false, 'error' => 'mp4 + jpg only']);
    $id = gmdate('Ymd') . '-' . bin2hex(random_bytes(3)); $pub = dirname(__DIR__) . '/adq'; if (!is_dir($pub)) @mkdir($pub, 0755);
    $name = $id . '-' . bin2hex(random_bytes(10));
    move_uploaded_file($v['tmp_name'], "$pub/$name.mp4"); move_uploaded_file($p['tmp_name'], "$pub/$name.jpg");
    @chmod("$pub/$name.mp4", 0644); @chmod("$pub/$name.jpg", 0644);
    $ad = ['id' => $id, 'token' => bin2hex(random_bytes(16)), 'created' => gmdate('c'), 'status' => 'review', 'angle' => preg_replace('/[^a-z0-9-]/', '', (string)($_POST['angle'] ?? '')),
      'hook' => array_slice(json_decode((string)($_POST['hook'] ?? '[]'), true) ?: [], 0, 3), 'hook2' => array_slice(json_decode((string)($_POST['hook2'] ?? '[]'), true) ?: [], 0, 3),
      'caption' => mb_substr((string)($_POST['caption'] ?? ''), 0, 600), 'video' => "$name.mp4", 'poster' => "$name.jpg",
      'redo_of' => preg_replace('/[^a-z0-9-]/', '', (string)($_POST['redo_of'] ?? '')), 'history' => [['at' => gmdate('c'), 'status' => 'review']]];
    ad_save($ad);
    $mailed = alert_owner_ad($ad);
    out(200, ['ok' => true, 'id' => $id, 'mailed' => $mailed, 'review' => ad_url($ad)]);
  case 'ads':
    $rows = [];
    foreach (glob(ads_dir() . '/*.json') ?: [] as $f) {
      $x = json_decode((string)file_get_contents($f), true); if (!$x) continue;
      if (!empty($_GET['status']) && $x['status'] !== $_GET['status']) continue;
      unset($x['token']); $x['video_url'] = SITE_URL . '/adq/' . $x['video']; $rows[] = $x;
    }
    usort($rows, fn($p, $q) => strcmp($q['created'], $p['created']));
    out(200, ['ok' => true, 'ads' => $rows]);
  case 'ad_status':
    $ad = ad_load((string)($_POST['id'] ?? '')); $st = (string)($_POST['status'] ?? '');
    if (!$ad || !in_array($st, ['replaced', 'posted'], true)) out(400, ['ok' => false, 'error' => 'id and status replaced|posted required']);
    $ad['status'] = $st; $ad['history'][] = ['at' => gmdate('c'), 'status' => $st, 'note' => mb_substr((string)($_POST['note'] ?? ''), 0, 300)];
    ad_save($ad); out(200, ['ok' => true]);
  case 'list':
    $purged = purge_old_photos();
    $settled = stripe_key() !== '' ? stripe_sweep() : 0;   // paid on Stripe but never came back to the page
    $rows = [];
    foreach (glob(data_dir() . '/orders/*/order.json') ?: [] as $f) {
      $x = json_decode((string)file_get_contents($f), true); if (!$x) continue;
      if (!empty($_GET['status']) && $x['status'] !== $_GET['status']) continue;
      $rows[] = ['key' => $x['key'], 'status' => $x['status'], 'created' => $x['created'], 'adventure' => $x['adventure'],
        'child' => names_of($x), 'hero' => implode(', ', array_column(kids($x), 'hero')), 'price' => price_text($x), 'email' => $x['email'],
        'photo' => is_file(dirname($f) . '/photo.jpg'), 'preview' => (bool)media_file($x['key'], 'preview'),
        'preview_real' => (bool)media_file($x['key'], 'preview_real'), 'style' => style_of($x)];
    }
    usort($rows, fn($p, $q) => strcmp($q['created'], $p['created']));
    out(200, ['ok' => true, 'purged_photos' => $purged, 'stripe_settled' => $settled, 'orders' => $rows]);
  case 'order':
    if (!$o) out(400, ['ok' => false, 'error' => 'k required']);
    out(200, ['ok' => true, 'order' => $o, 'preview_url' => preview_url($key)]);
  case 'photo':
    $f = $o ? kid_photo($key, max(0, min(2, (int)($_GET['i'] ?? 0)))) : '';   // ?i=1 / ?i=2: the 2nd and 3rd child
    if (!$f || !is_file($f)) out(404, ['ok' => false, 'error' => 'no photo (deleted or missing)']);
    header('Content-Type: image/jpeg'); header('Content-Length: ' . filesize($f)); readfile($f); exit;
  case 'upload':
    if ($_SERVER['REQUEST_METHOD'] !== 'POST' || !$o) out(400, ['ok' => false, 'error' => 'POST with k required']);
    $kind = $_POST['kind'] ?? ''; $up = $_FILES['file'] ?? null;
    if (!in_array($kind, ['preview', 'preview_real', 'movie', 'coloring', 'poster'], true) || !$up || $up['error'] !== UPLOAD_ERR_OK) out(400, ['ok' => false, 'error' => 'kind and file required']);
    $mime = (new finfo(FILEINFO_MIME_TYPE))->file($up['tmp_name']);
    $ext = ['image/jpeg' => 'jpg', 'image/png' => 'png', 'video/mp4' => 'mp4', 'application/pdf' => 'pdf'][$mime] ?? null;
    if (!$ext) out(400, ['ok' => false, 'error' => "unsupported type $mime"]);
    foreach (['jpg', 'png', 'mp4', 'pdf'] as $e) @unlink(order_dir($key) . "/$kind.$e");
    move_uploaded_file($up['tmp_name'], order_dir($key) . "/$kind.$ext");
    $name = names_of($o); $adv = ADVENTURES[$o['adventure']]['title'] ?? 'your adventure';
    if (isset(GIFTS[$kind])) { // free gift: just stored; it goes out with the movie when Joseph approves
      $o['history'][] = ['at' => gmdate('c'), 'status' => $o['status'], 'note' => "gift $kind attached"]; $mailed = false;
    } elseif ($kind !== 'movie') {
      if (in_array($o['status'], ['new', 'preview_ready'], true)) $log($o, 'preview_ready');
      if (($_POST['notify'] ?? '1') === '1') @send_sms($o, "$name's free Emma and Bailey preview is ready! See it here: " . preview_url($key));
      if (($_POST['notify'] ?? '1') === '1') @push_notify($o, "$name's free preview is ready! 🎬", "See $name in both styles and pick your favorite.", preview_url($key));
      $mailed = ($_POST['notify'] ?? '1') === '1' && send_mail($o['email'], "$name's free preview is ready! 🎬",
        "Hi!\n\n$name's free preview for $adv is ready:\n" . preview_url($key) . (media_file($key, 'preview') && media_file($key, 'preview_real') ? "\n\nSee $name in both styles, a 3D cartoon and a real-looking movie, then pick your favorite." : '') .
        "\n\nIf you love it, you can order the full movie from that page." .
        "\n\nEmma and Bailey\n");
    } else {
      $o['review_token'] = new_key() . new_key();
      $log($o, 'awaiting_approval');
      $mailed = alert_owner_review($o);
    }
    save_order($o);
    out(200, ['ok' => true, 'status' => $o['status'], 'emailed' => $mailed, 'preview_url' => preview_url($key)]);
  case 'approve':
    if ($_SERVER['REQUEST_METHOD'] !== 'POST' || !$o) out(400, ['ok' => false, 'error' => 'POST with k required']);
    if ($o['status'] !== 'awaiting_approval' || !media_file($key, 'movie')) out(409, ['ok' => false, 'error' => 'no movie awaiting approval', 'status' => $o['status']]);
    $mailed = deliver_to_customer($o, 'approved by owner (API)');
    save_order($o);
    out(200, ['ok' => true, 'status' => $o['status'], 'emailed' => $mailed, 'preview_url' => preview_url($key)]);
  case 'status':
    $s = $_POST['status'] ?? '';
    if ($_SERVER['REQUEST_METHOD'] !== 'POST' || !$o || !in_array($s, STATUSES, true)) out(400, ['ok' => false, 'error' => 'POST k and a valid status']);
    $log($o, $s, clean_line((string)($_POST['note'] ?? ''), 200));
    if ($s === 'delivered') $o['delivered_at'] = gmdate('c');
    save_order($o);
    out(200, ['ok' => true, 'status' => $s]);
}
out(400, ['ok' => false, 'error' => 'unknown action']);
