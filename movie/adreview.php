<?php
// Owner's review page for one daily ad reel: adreview.php?id=ID&t=TOKEN[&go=approve|redo|skip]
// (links in the "New ad to approve" email). Opening it changes nothing; only the buttons on this page (POST) do.
//   Approve -> status approved (step 2 of the ad agent will post it and add it as a Shop Now ad; nothing is posted yet).
//   Redo    -> status redo + the owner's note; the next daily run makes a new version and emails it.
//   Skip    -> status skipped; the agent moves on to other angles.
declare(strict_types=1);
require __DIR__ . '/lib.php';
header('X-Robots-Tag: noindex, nofollow, noarchive');
header('Cache-Control: no-store');
header('Referrer-Policy: no-referrer');
$ad = ad_load((string)($_REQUEST['id'] ?? ''));
$t = preg_replace('/[^a-f0-9]/', '', (string)($_REQUEST['t'] ?? '')) ?? '';
if (!$ad || !hash_equals($ad['token'], $t)) { usleep(400000); http_response_code(404); echo 'Not found.'; exit; }
$msg = ''; $go = (string)($_GET['go'] ?? '');
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
  $do = (string)($_POST['do'] ?? '');
  if ($ad['status'] !== 'review') $msg = 'Already done: this ad is ' . $ad['status'] . '.';
  elseif ($do === 'approve') { $ad['status'] = 'approved'; $msg = 'Approved. It will be posted and added as a Shop Now ad once step 2 is switched on.'; }
  elseif ($do === 'skip') { $ad['status'] = 'skipped'; $msg = 'Skipped. Tomorrow brings new ones.'; }
  elseif ($do === 'redo') {
    $note = trim(mb_substr((string)($_POST['note'] ?? ''), 0, 1000));
    $ad['status'] = 'redo'; $ad['redo_note'] = $note;
    $msg = 'Sent back. A new version comes in tomorrow\'s email.';
  }
  if ($ad['status'] !== 'review') { $ad['history'][] = ['at' => gmdate('c'), 'status' => $ad['status']] + (!empty($ad['redo_note']) && $ad['status'] === 'redo' ? ['note' => mb_substr($ad['redo_note'], 0, 200)] : []); ad_save($ad); }
}
$hook = implode(' ', $ad['hook']) . ' ' . implode(' ', $ad['hook2']);
$self = 'adreview.php?id=' . h($ad['id']) . '&amp;t=' . h($t);
?><!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#0d0b10">
<meta name="robots" content="noindex,nofollow,noarchive"><title>Ad review</title>
<link rel="icon" href="img/icon-512.png">
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@400;500;600;700&family=Outfit:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="movie.css?v=<?= filemtime(__DIR__ . '/movie.css') ?>">
<link rel="stylesheet" href="premiere.css?v=<?= filemtime(__DIR__ . '/premiere.css') ?>">
<style>.row{display:flex;gap:10px;flex-wrap:wrap;margin:16px 0;align-items:center;justify-content:center}.row form{margin:0}
.btn.redo{background:#ffd0d0;box-shadow:0 5px 0 #e3a3a3}.btn.skip{background:#e6e6ee;box-shadow:0 5px 0 #b9b9c8}
textarea{width:100%;min-height:100px;font:16px Fredoka,sans-serif;padding:10px;border-radius:12px;border:2px solid #d6dbe8;box-sizing:border-box}
#redo{display:none}#redo.open{display:block}video{display:block;width:100%;max-width:360px;margin:12px auto;border-radius:16px;background:#000}
.cap{white-space:pre-wrap;max-width:520px;margin:0 auto}</style></head><body>
<header class="top"><a class="logo" href="./"><img src="img/icon-512.png" alt="">Emma <span>and</span> Bailey</a></header>
<main class="page" style="text-align:center">
<p class="pill">✦ Daily ad · 15 seconds</p>
<h1 style="color:var(--navy)"><?= h($hook) ?></h1>
<?php if ($msg): ?><p class="status"><?= h($msg) ?></p><?php endif; ?>
<video controls playsinline preload="metadata" poster="adq/<?= h($ad['poster']) ?>" src="adq/<?= h($ad['video']) ?>#t=0.5"></video>
<p class="cap"><b>Post text:</b> <?= h($ad['caption']) ?></p>
<p>Status: <b><?= h($ad['status']) ?></b><?php if (!empty($ad['redo_note'])): ?> · Your note: <b><?= h($ad['redo_note']) ?></b><?php endif; ?></p>
<?php if ($ad['status'] === 'review'): ?>
  <?php if ($go === 'approve' || $go === 'skip'): ?><p class="status">Watch it if you like, then tap <?= $go === 'approve' ? 'Approve' : 'Skip' ?> below.</p><?php endif; ?>
  <div class="row">
    <form method="post" action="<?= $self ?>"><input type="hidden" name="do" value="approve"><button class="btn" type="submit">✓ Approve</button></form>
    <button class="btn redo" type="button" onclick="document.getElementById('redo').classList.add('open')">↻ Redo</button>
    <form method="post" action="<?= $self ?>"><input type="hidden" name="do" value="skip"><button class="btn skip" type="submit">✕ Skip</button></form>
  </div>
  <form id="redo" method="post" action="<?= $self ?>" class="<?= $go === 'redo' ? 'open' : '' ?>">
    <input type="hidden" name="do" value="redo">
    <p><b>What should change?</b> (optional, for example: "use the Christmas clips", "shorter words at the start")</p>
    <textarea name="note"></textarea>
    <p><button class="btn redo" type="submit">Send back for a new version</button></p>
  </form>
<?php endif; ?>
</main></body></html>
