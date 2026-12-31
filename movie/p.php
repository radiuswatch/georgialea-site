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
<link rel="manifest" href="manifest.php?k=<?= $key ?>"><link rel="apple-touch-icon" href="img/icon-home-180.png">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="<?= h(mb_substr((string)($o['child']['name'] ?? 'Emma and Bailey'), 0, 14)) ?>'s movie">
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@400;500;600;700&family=Outfit:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="movie.css?v=<?= filemtime(__DIR__ . '/movie.css') ?>">
<link rel="stylesheet" href="premiere.css?v=<?= filemtime(__DIR__ . '/premiere.css') ?>"></head><body>
<header class="top"><a class="logo" href="./"><img src="img/icon-512.png" alt="">Emma <span>and</span> Bailey</a></header>
<main class="page">
<?php $bellOn = !in_array($o['status'] ?? '', ['delivered', 'cancelled'], true); if ($bellOn): ?>
<div id="bell" class="bell" hidden>
  <button type="button" id="bellBtn">🔔 Notify me on this phone when it's ready</button>
  <p id="bellTip" hidden>📲 Want a notification on this iPhone or iPad? Tap <b>Share</b>, then <b>Add to Home Screen</b>. Open <?= h($name) ?>'s movie from your Home Screen and tap the bell.</p>
  <p id="bellOk" hidden>✓ Notifications are on for this phone.</p>
  <p id="bellErr" hidden></p>
</div>
<style>.bell{margin:14px auto;max-width:520px;text-align:center}.bell button{font:inherit;font-weight:700;border:0;border-radius:999px;padding:12px 18px;background:#ffd54a;color:#1d2a5c;cursor:pointer}.bell p{margin:8px 0;line-height:1.45;font-size:15px}#bellOk{color:#2f6b45;font-weight:700}#bellErr{color:#b3263a}</style>
<script>
(function(){var box=document.getElementById('bell');if(!box||!('serviceWorker' in navigator))return;
var $=function(i){return document.getElementById(i)};var ios=/iPad|iPhone|iPod/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
var standalone=navigator.standalone===true||matchMedia('(display-mode: standalone)').matches;
function show(id){['bellBtn','bellTip','bellOk','bellErr'].forEach(function(x){$(x).hidden=x!==id&&!(id==='bellErr'&&x==='bellBtn')});box.hidden=false}
if(!('PushManager' in window)||!('Notification' in window)){if(ios&&!standalone)show('bellTip');return}
if(Notification.permission==='denied')return;
var key=<?= json_encode($key) ?>;
navigator.serviceWorker.register('sw.js').then(function(reg){return reg.pushManager.getSubscription()}).then(function(s){
  if(s&&Notification.permission==='granted'){show('bellOk');send(s,true)}else show('bellBtn')}).catch(function(){show('bellBtn')});
function dev(){try{var d=localStorage.getItem('eb_dev');if(!d){d=Math.random().toString(36).slice(2)+Date.now().toString(36);localStorage.setItem('eb_dev',d)}return d}catch(_){return ''}}
function b64(s){s=s.replace(/-/g,'+').replace(/_/g,'/');while(s.length%4)s+='=';var r=atob(s),a=new Uint8Array(r.length);for(var i=0;i<r.length;i++)a[i]=r.charCodeAt(i);return a}
function send(s,quiet){return fetch('push.php',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({k:key,sub:s.toJSON(),quiet:!!quiet,dev:dev()})}).then(function(r){return r.json()})}
$('bellBtn').addEventListener('click',function(){$('bellBtn').disabled=true;
  Notification.requestPermission().then(function(p){if(p!=='granted')throw new Error('Notifications were not allowed. You can still count on our email.');
    return Promise.all([navigator.serviceWorker.ready,fetch('push.php?vapid=1').then(function(r){return r.json()})])})
  .then(function(a){return a[0].pushManager.subscribe({userVisibleOnly:true,applicationServerKey:b64(a[1].key)})})
  .then(function(s){return send(s)}).then(function(j){if(!j.ok)throw new Error(j.error||'Something went wrong.');show('bellOk')})
  .catch(function(e){$('bellErr').textContent=e.message;show('bellErr');$('bellBtn').disabled=false})});
})();
</script>
<?php endif; ?>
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
    <?php if ($o['status'] !== 'cancelled'): ?><p class="status">Thank you for your order! We're creating the full <?= h(STYLES[style_of($o)]['movie']) ?> now.</p><?php endif; ?>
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
  <h1 style="color:var(--navy)">We're creating <?= h($name) ?>'s preview…</h1>
  <p class="status">Usually ready within 24 hours</p>
  <p>We'll email you at <b><?= h(preg_replace('/(?<=.).(?=[^@]*@)/', '•', $o['email'])) ?></b> as soon as it's ready. You can keep this page: it will show the preview too.</p>
<?php endif; ?>
<p class="tip">We use <?= h($name) ?>'s photo only to create this movie and delete it <?= PHOTO_DAYS_AFTER_DELIVERY ?> days after delivery.</p>
<section class="homesave" id="homesave">
  <h2>📲 Save <?= h($name) ?>'s movie to your Home Screen</h2>
  <p>One tap brings you back to this page anytime.<?= !empty($bellOn) ? " Then tap the bell above to get a notification when it's ready." : '' ?></p>
  <div class="hs-cols">
    <div class="hs-col"><h3>iPhone or iPad (Safari)</h3><ol>
      <li>Tap the <b>Share</b> button (the square with an arrow pointing up) at the bottom or top of the screen.</li>
      <li>Scroll down and tap <b>Add to Home Screen</b>.</li>
      <li>Tap <b>Add</b>. Open <?= h($name) ?>'s movie from your Home Screen.</li></ol></div>
    <div class="hs-col"><h3>Android (Chrome)</h3><ol>
      <li>Tap the <b>⋮</b> menu (three dots) at the top right.</li>
      <li>Tap <b>Add to Home screen</b> (or <b>Install app</b>).</li>
      <li>Tap <b>Add</b>. Open <?= h($name) ?>'s movie from your Home Screen.</li></ol></div>
  </div>
</section>
<style>.homesave{margin:34px auto 10px;max-width:760px;padding:20px 18px;border-radius:18px;background:rgba(255,255,255,.06);border:1px solid rgba(255,213,74,.35);text-align:left}
.homesave h2{margin:0 0 6px;font-size:21px;text-align:center}.homesave>p{margin:0 0 14px;text-align:center;opacity:.85;line-height:1.45}
.hs-cols{display:grid;grid-template-columns:1fr 1fr;gap:14px}.hs-col h3{margin:0 0 6px;font-size:16px;color:#ffd54a}
.hs-col ol{margin:0;padding-left:20px;line-height:1.5;font-size:15px}.hs-col li{margin:4px 0}
@media (max-width:620px){.hs-cols{grid-template-columns:1fr}}</style>
</main><?php if (($o['status'] ?? '') !== 'delivered') echo track_js('preview'); ?></body></html>
