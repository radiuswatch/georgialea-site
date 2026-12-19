<?php
// Customer's private preview page: p.php?k=KEY (the link is in their email). Shows status, preview, and the movie once delivered.
declare(strict_types=1);
require __DIR__ . '/lib.php';
header('X-Robots-Tag: noindex, nofollow, noarchive');
header('Cache-Control: no-store');
header('Referrer-Policy: no-referrer');
$key = clean_key($_GET['k'] ?? '');
$o = load_order($key);
if (!$o) { http_response_code(404); echo 'Not found'; exit; }
$name = $o['child']['name']; $adv = ADVENTURES[$o['adventure']]['title'] ?? 'Your adventure';
$prev = media_file($key, 'preview'); $movie = $o['status'] === 'delivered' ? media_file($key, 'movie') : null;
$buy = checkout_url($o);
$media = fn($f, $kind) => str_ends_with($f, '.mp4')
  ? '<video controls playsinline preload="metadata" src="media.php?k=' . $key . '&amp;f=' . $kind . '"></video>'
  : '<img class="still" src="media.php?k=' . $key . '&amp;f=' . $kind . '" alt="' . h($name) . ' in ' . h($adv) . '">';
?><!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow,noarchive"><title><?= h($name) ?>'s movie · Emma and Bailey</title>
<link rel="icon" href="img/icon-512.png">
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="movie.css"></head><body>
<header class="top"><a class="logo" href="./"><img src="img/icon-512.png" alt="">Emma <span>and</span> Bailey</a></header>
<main class="page">
<p class="pill">✦ <?= h($adv) ?> · <?= h(STYLES[style_of($o)]['label']) ?></p>
<?php if ($movie): ?>
  <h1 style="color:var(--navy)"><?= h($name) ?>'s movie is here! 🎬</h1>
  <?= $media($movie, 'movie') ?>
  <p><a class="btn" href="media.php?k=<?= $key ?>&amp;f=movie&amp;dl=1">Download the movie</a></p>
<?php elseif ($prev): ?>
  <h1 style="color:var(--navy)">Here's <?= h($name) ?> as the hero!</h1>
  <?= $media($prev, 'preview') ?>
  <?php if (in_array($o['status'], ['paid', 'in_production', 'awaiting_approval', 'redo_requested'], true)): ?>
    <p class="status">Thank you for your order! We're making the full movie now.</p>
  <?php elseif ($buy): ?>
    <p><a class="btn" href="<?= h($buy) ?>">Get <?= h($name) ?>'s full movie · <?= PRICE ?> →</a></p>
  <?php else: ?>
    <p>Love it? Reply to our email and we'll send your payment link for the full movie.</p>
  <?php endif; ?>
<?php else: ?>
  <h1 style="color:var(--navy)">We're making <?= h($name) ?>'s preview…</h1>
  <p class="status">Usually ready within 24 hours</p>
  <p>We'll email you at <b><?= h(preg_replace('/(?<=.).(?=[^@]*@)/', '•', $o['email'])) ?></b> as soon as it's ready. You can keep this page: it will show the preview too.</p>
<?php endif; ?>
<p class="tip">We use <?= h($name) ?>'s photo only to make this movie and delete it <?= PHOTO_DAYS_AFTER_DELIVERY ?> days after delivery.</p>
</main></body></html>
