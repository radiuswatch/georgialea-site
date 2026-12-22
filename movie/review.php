<?php
// Owner's review page for a finished movie: review.php?k=KEY&t=TOKEN[&go=approve|redo]
// (links in the "Approve movie" email to OWNER_EMAIL: Review, Approve, Redo).
// Opening it changes nothing; only the buttons on this page (POST) approve the movie or ask for a redo.
//   Approve -> status delivered + email to the customer.
//   Redo    -> status redo_requested + the owner's notes in order.redo[]; the producer makes a new version, and
//              `producer.sh deliver` sends it back here for review (new link).
declare(strict_types=1);
require __DIR__ . '/lib.php';
header('X-Robots-Tag: noindex, nofollow, noarchive');
header('Cache-Control: no-store');
header('Referrer-Policy: no-referrer');
$key = clean_key($_REQUEST['k'] ?? '');
$t = preg_replace('/[^A-Za-z0-9]/', '', (string)($_REQUEST['t'] ?? '')) ?? '';
$o = load_order($key);
if (!$o || !review_ok($o, $t)) { usleep(400000); http_response_code(404); echo 'Not found (this review link may have been replaced by a newer version).'; exit; }
$msg = ''; $go = $_GET['go'] ?? '';
$waiting = fn(array $o) => $o['status'] === 'awaiting_approval' && media_file($key, 'movie');
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
  $do = $_POST['do'] ?? '';
  if (!$waiting($o)) $msg = 'Nothing to do: this movie is ' . str_replace('_', ' ', $o['status']) . '.';
  elseif ($do === 'approve') {
    $mailed = deliver_to_customer($o, 'approved by owner (review page)');
    save_order($o);
    $msg = $mailed ? 'Approved. The movie was emailed to the customer.' : 'Approved and live on the customer page, but the email could not be sent.';
  } elseif ($do === 'redo') {
    $notes = trim(mb_substr((string)($_POST['notes'] ?? ''), 0, 2000));
    if ($notes === '') { $msg = 'Please say what to change.'; $go = 'redo'; }
    else {
      $o['redo'][] = ['at' => gmdate('c'), 'notes' => $notes];
      $o['status'] = 'redo_requested';
      $o['history'][] = ['at' => gmdate('c'), 'status' => 'redo_requested', 'note' => mb_substr($notes, 0, 200)];
      save_order($o);
      $msg = 'Redo requested. The customer has not received anything. A new version will come back to you for review.';
    }
  }
}
$name = $o['child']['name']; $adv = ADVENTURES[$o['adventure']]['title'] ?? 'Adventure';
$src = 'media.php?k=' . $key . '&amp;f=movie&amp;t=' . $t;
$src .= "#t=1"; // show a frame instead of a black box before play
?><!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#0d0b10">
<meta name="robots" content="noindex,nofollow,noarchive"><title>Review: <?= h($name) ?>'s movie</title>
<link rel="icon" href="img/icon-512.png">
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@400;500;600;700&family=Outfit:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="movie.css?v=<?= filemtime(__DIR__ . '/movie.css') ?>">
<link rel="stylesheet" href="premiere.css?v=<?= filemtime(__DIR__ . '/premiere.css') ?>">
<style>.row{display:flex;gap:10px;flex-wrap:wrap;margin:16px 0;align-items:center;justify-content:center}.row form{margin:0}.btn.redo{background:#ffd0d0;box-shadow:0 5px 0 #e3a3a3}
textarea{width:100%;min-height:110px;font:16px Fredoka,sans-serif;padding:10px;border-radius:12px;border:2px solid #d6dbe8;box-sizing:border-box}
#redo{display:none}#redo:target,#redo.open{display:block}</style></head><body>
<header class="top"><a class="logo" href="./"><img src="img/icon-512.png" alt="">Emma <span>and</span> Bailey</a></header>
<main class="page">
<p class="pill">✦ Owner review</p>
<h1 style="color:var(--navy)"><?= h($name) ?> · <?= h($adv) ?></h1>
<p class="pill">Style: <?= h(style_long($o)) ?></p>
<?php if ($msg): ?><p class="status"><?= h($msg) ?></p><?php endif; ?>
<p>Message: <b><?= h($o['message'] ?? '') ?></b><br>Status: <b><?= h(str_replace('_', ' ', $o['status'])) ?></b></p>
<p>Free gifts: <?php $gs = gifts_of($key); if (!$gs): ?><b>none attached yet</b><?php endif; foreach ($gs as $i => $g): ?><?= $i ? ' · ' : '' ?><a href="media.php?k=<?= $key ?>&amp;f=<?= $g ?>&amp;t=<?= h($t) ?>" target="_blank"><?= h(GIFTS[$g]['label']) ?></a><?php endforeach; ?></p>
<?php if (media_file($key, 'movie')): ?><video controls playsinline preload="metadata" src="<?= $src ?>"></video><?php endif; ?>
<?php if ($waiting($o)): ?>
  <?php if ($go === 'approve'): ?><p class="status">Watch it first if you like, then tap Approve to send it to the customer.</p><?php endif; ?>
  <div class="row">
    <form method="post" onsubmit="return confirm('Send this movie to the customer now?')">
      <input type="hidden" name="k" value="<?= h($key) ?>"><input type="hidden" name="t" value="<?= h($t) ?>">
      <input type="hidden" name="do" value="approve"><button class="btn" type="submit">✓ Approve and send</button>
    </form>
    <a class="btn redo" href="#redo" onclick="document.getElementById('redo').classList.add('open')">↻ Redo</a>
  </div>
  <form id="redo" method="post" class="<?= $go === 'redo' ? 'open' : '' ?>">
    <input type="hidden" name="k" value="<?= h($key) ?>"><input type="hidden" name="t" value="<?= h($t) ?>">
    <input type="hidden" name="do" value="redo">
    <p><b>What should change?</b> (for example: "scene with the balloon looks odd", "say the name slower")</p>
    <textarea name="notes" required></textarea>
    <p><button class="btn redo" type="submit">Send back for a redo</button></p>
  </form>
<?php elseif ($o['status'] === 'redo_requested'): ?>
  <p>Your notes: <b><?= h(end($o['redo'])['notes'] ?? '') ?></b></p>
<?php elseif ($o['status'] === 'delivered'): ?>
  <p><a href="<?= h(preview_url($key)) ?>">Customer's page</a></p>
<?php endif; ?>
</main></body></html>
