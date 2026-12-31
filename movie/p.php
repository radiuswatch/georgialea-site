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
$name = names_of($o); $adv = ADVENTURES[$o['adventure']]['title'] ?? 'Your adventure';
$prev = media_file($key, 'preview'); $movie = $o['status'] === 'delivered' ? media_file($key, 'movie') : null;
// Both styles are previewed (preview = Cartoon, preview_real = Real movie). The parent picks one with the buy button:
// a POST that saves order.style and goes on to the Stripe checkout (Shopify only as a fallback).
$prevReal = media_file($key, 'preview_real');
$open = in_array($o['status'], ['new', 'preview_ready'], true);
$kinds = array_filter(['cartoon' => $prev ? 'preview' : null, 'real' => $prevReal ? 'preview_real' : null]);
if ($_SERVER['REQUEST_METHOD'] === 'POST' && $open && isset($kinds[$_POST['style'] ?? '']) && SELLING) {
  $o['style'] = $_POST['style']; $o['history'][] = ['at' => gmdate('c'), 'status' => $o['status'], 'note' => 'picked style ' . $o['style']];
  save_order($o);
  $to = stripe_key() !== '' ? stripe_checkout($o) : '';   // Stripe since 2026-12-29; Shopify only if Stripe is not available
  header('Location: ' . ($to !== '' ? $to : checkout_url($o)), true, 303); exit;
}
// Back from Stripe (or the page opened again later): turn the order paid once Stripe says it is paid.
if ($open && (isset($_GET['paid']) || !empty($o['stripe_session'])) && stripe_settle($o, (string)($_GET['paid'] ?? ''))) {
  header('Location: ' . preview_url($key), true, 303); exit;
}
$buy = checkout_url($o) ?: (SELLING && stripe_key() !== '' ? 'stripe' : '');   // 2-3 children: Stripe only (the Shopify product is the one-child price)
$media = fn($f, $kind) => str_ends_with($f, '.mp4')
  ? '<video controls playsinline preload="metadata" src="media.php?k=' . $key . '&amp;f=' . $kind . '#t=0.5"></video>'
  : '<img class="still" src="media.php?k=' . $key . '&amp;f=' . $kind . '" alt="' . h($name) . ' in ' . h($adv) . '">';
?><!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#0d0b10">
<meta name="robots" content="noindex,nofollow,noarchive"><title><?= h($name) ?>'s movie · Emma and Bailey</title>
<link rel="icon" href="img/icon-512.png">
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@400;500;600;700&family=Outfit:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="movie.css?v=<?= filemtime(__DIR__ . '/movie.css') ?>">
<link rel="stylesheet" href="premiere.css?v=<?= filemtime(__DIR__ . '/premiere.css') ?>"></head><body>
<header class="top"><a class="logo" href="./"><img src="img/icon-512.png" alt="">Emma <span>and</span> Bailey</a></header>
<main class="page">
<p class="pill">✦ <?= h($adv) ?><?= $open && count($kinds) !== 1 ? '' : ' · ' . h(STYLES[style_of($o)]['label']) ?></p>
<?php if ($movie): ?>
  <h1 style="color:var(--navy)"><?= h($name) ?>'s movie is here! 🎬</h1>
  <?= $media($movie, 'movie') ?>
  <p><a class="btn" href="media.php?k=<?= $key ?>&amp;f=movie&amp;dl=1">Download the movie</a></p>
  <?php if ($gifts = gifts_of($key)): ?><section class="gifts"><h2>🎁 Your free gifts</h2>
    <?php foreach ($gifts as $g): ?><div class="gift"><span class="gi"><?= GIFTS[$g]['icon'] ?></span><span><b><?= h($g === 'coloring' ? "$name's coloring book" : "Emma and Bailey posters with $name (Cartoon and Real)") ?></b><small><?= h(GIFTS[$g]['value']) ?> value · free with your movie · PDF download, print at home</small></span>
      <a class="btn small" href="media.php?k=<?= $key ?>&amp;f=<?= $g ?>&amp;dl=1">Download</a></div><?php endforeach; ?>
  </section><?php endif; ?>
<?php elseif ($kinds): ?>
  <h1 style="color:var(--navy)">Here's <?= h($name) ?> as the hero!</h1>
  <?php if ($open && $buy): ?><p class="giftline">🎁 <?= h(GIFTS_LINE) ?></p><?php endif; ?>
  <?php if (!$open): $k = $kinds[style_of($o)] ?? reset($kinds); ?>
    <?= $media(media_file($key, $k), $k) ?>
    <?php if ($o['status'] !== 'cancelled'): ?><p class="status">Thank you for your order! We're making the full <?= h(STYLES[style_of($o)]['movie']) ?> now.</p><?php endif; ?>
  <?php elseif (count($kinds) === 2): ?>
    <p>Here's the same moment in both styles. Which one do you love?</p>
    <?php foreach ($kinds as $st => $k): ?><div class="stylepick">
      <h2><?= h(STYLES[$st]['label']) ?> <small><?= h(STYLES[$st]['long']) ?></small></h2>
      <?= $media(media_file($key, $k), $k) ?>
      <?php if ($buy): ?><form method="post"><input type="hidden" name="style" value="<?= h($st) ?>"><button class="btn">Get the <?= h(STYLES[$st]['movie']) ?> · <?= price_text($o) ?> →</button></form><?php endif; ?>
    </div><?php endforeach; ?>
    <?php if (!$buy): ?><p>Love it? Reply to our email and we'll send your payment link for the full movie.</p><?php endif; ?>
  <?php else: $st = array_key_first($kinds); ?>
    <?= $media(media_file($key, $kinds[$st]), $kinds[$st]) ?>
  <?php endif; ?>
  <?php if (!$open || count($kinds) === 2): ?>
  <?php elseif ($buy): ?>
    <form method="post"><input type="hidden" name="style" value="<?= h(array_key_first($kinds)) ?>"><button class="btn">Get <?= h($name) ?>'s full movie · <?= price_text($o) ?> →</button></form>
  <?php else: ?>
    <p>Love it? Reply to our email and we'll send your payment link for the full movie.</p>
  <?php endif; ?>
<?php else: ?>
  <h1 style="color:var(--navy)">We're making <?= h($name) ?>'s preview…</h1>
  <p class="status">Usually ready within 24 hours</p>
  <p>We'll email you at <b><?= h(preg_replace('/(?<=.).(?=[^@]*@)/', '•', $o['email'])) ?></b> as soon as it's ready. You can keep this page: it will show the preview too.</p>
<?php endif; ?>
<p class="tip">We use <?= h($name) ?>'s photo only to make this movie and delete it <?= PHOTO_DAYS_AFTER_DELIVERY ?> days after delivery.</p>
</main><?php if (($o['status'] ?? '') !== 'delivered') echo track_js('preview'); ?></body></html>
