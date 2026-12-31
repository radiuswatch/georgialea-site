<?php
declare(strict_types=1);
require __DIR__ . '/lib.php';
header('Cache-Control: no-cache');
$advs = ADVENTURES;
?><!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#fbf6ec">
<title>Star in an Emma and Bailey Movie | Personalized animated adventure</title>
<meta name="description" content="Turn your child into the hero of their own animated Emma and Bailey adventure. One photo, a free preview, and you only pay if you love it.">
<meta property="og:title" content="Your child, starring in an Emma and Bailey movie">
<meta property="og:description" content="One photo. A free preview. A movie they'll watch again and again.">
<meta property="og:image" content="<?= SITE_URL ?>/img/og.jpg">
<link rel="icon" type="image/png" sizes="192x192" href="<?= SITE_URL ?>/img/icon-home-192.png">
<link rel="apple-touch-icon" sizes="180x180" href="<?= SITE_URL ?>/img/icon-home-180.png?v=3">
<link rel="apple-touch-icon-precomposed" sizes="180x180" href="<?= SITE_URL ?>/img/icon-home-180.png?v=3">
<link rel="manifest" href="manifest.webmanifest">
<meta name="apple-mobile-web-app-title" content="Emma and Bailey">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@400;500;600;700&family=Outfit:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="movie.css?v=<?= filemtime(__DIR__ . '/movie.css') ?>">
<link rel="stylesheet" href="premiere.css?v=<?= filemtime(__DIR__ . '/premiere.css') ?>">
<link rel="stylesheet" href="font.css?v=<?= filemtime(__DIR__ . '/font.css') ?>">
<link rel="stylesheet" href="home.css?v=<?= filemtime(__DIR__ . '/home.css') ?>">
</head>
<body class="home2">
<div class="wrap">
<nav class="menu"><a class="home" rel="home" href="./"><img src="img/icon-512.png" alt="">Emma and Bailey</a><span class="mr"><button type="button" class="share" data-share aria-label="Share this page"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M12 3v12M7 8l5-5 5 5M5 13v6a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>Share</button><a class="go" href="#adventures">Pick an adventure</a></span></nav>
</div>
<main>
<div class="wrap">
<div class="film"><video src="img/adv-superhero-cartoon.mp4" poster="img/hero-superhero.jpg" autoplay muted loop playsinline preload="auto" aria-label="A scene from The Super Hero Adventure"></video></div>
<div class="open">
  <h1 class="title"><span class="w">Your child stars</span> <span class="w">in their own movie.</span></h1>
  <div><p>One photo is all it takes. They go on an adventure with Emma and her puppy Bailey, and hear their own name on screen.</p>
  <button type="button" class="hb" id="heroGo" data-adv="superhero">Create my free preview</button>
  <a class="pbadge" href="#prices">1 child <?= '$' . number_format(KID_PRICES[1] / 100, 2) ?> · 2 children <?= '$' . number_format(KID_PRICES[2] / 100, 2) ?><?= MAX_KIDS > 2 ? ' · 3 children $' . number_format(KID_PRICES[3] / 100, 2) : '' ?></a>
  <small>Free preview first. <?= '$' . number_format(KID_PRICES[1] / 100, 2) ?> only when you order (<?= '$' . number_format(KID_PRICES[2] / 100, 2) ?> for two children<?= MAX_KIDS > 2 ? ', $' . number_format(KID_PRICES[3] / 100, 2) . ' for three' : '' ?>). No card needed.</small>
  <p class="gl">🎁 <?= h(GIFTS_LINE) ?></p></div>
</div>
</div>

<?php $pp = fn($n) => '$' . number_format(KID_PRICES[$n] / 100, 2); $save = fn($n) => '$' . number_format(($n * KID_PRICES[1] - KID_PRICES[$n]) / 100, 0); ?>
<section id="prices" class="prices"><div class="wrap">
  <p class="pk">New: brothers and sisters together</p>
  <h2 class="title">One movie. Up to <?= MAX_KIDS ?> stars.</h2>
  <p class="lede">Every child in the family can be in the same movie, each with their own photo.</p>
  <div class="pcards">
    <div class="pc"><p class="pn">1 child</p><p class="pval"><?= $pp(1) ?></p><p class="ps">Their own movie</p></div>
    <div class="pc"><p class="pn">2 children</p><p class="pval"><?= $pp(2) ?></p><p class="ps save">Save <?= $save(2) ?></p></div>
    <?php if (MAX_KIDS > 2): ?><div class="pc best"><span class="tag">Best value</span><p class="pn">3 children</p><p class="pval"><?= $pp(3) ?></p><p class="ps save">Save <?= $save(3) ?></p></div><?php endif; ?>
  </div>
  <p class="pfree">✓ The preview is free &nbsp; ✓ No card needed &nbsp; ✓ Pay only if you love it</p>
  <button type="button" class="hb" data-go="superhero">Create my free preview</button>
</div></section>

<section id="adventures"><div class="wrap">
  <h2 class="title">Pick their adventure</h2>
  <p class="lede">Tap a story to watch a scene. Your free preview shows your child in it before you pay anything.</p>
  <div class="stage" id="stage" aria-hidden="true"><canvas id="c3d"></canvas>
    <div class="cap"><div class="crow"><button type="button" class="nav rprev" id="rprev" tabindex="-1" aria-label="Previous">‹</button><b id="capt"></b><button type="button" class="nav rnext" id="rnext" tabindex="-1" aria-label="Next">›</button></div><a class="hb go" id="capgo" href="#list">See this adventure</a></div></div>
  <p class="hint">Swipe or use the arrows to turn the posters.</p>
  <div class="list" id="list">
  <?php foreach ($advs as $id => $a): ?>
    <div class="adv" data-title="<?= h($a['title']) ?>" data-img="<?= h($a['img']) ?>"><div class="pic"><img src="img/<?= h($a['img']) ?>" alt="<?= h($a['title']) ?>" loading="lazy"></div>
    <div><h3 class="title"><?= h($a['title']) ?></h3><p><?= h($a['blurb']) ?></p>
    <div class="row"><button type="button" class="hb" data-open="<?= h($id) ?>">Create their adventure</button><?php if (!empty($a['clips']['cartoon']) && $id !== 'dinosaur'): ?><button type="button" class="watch pv" data-v="img/<?= h($a['clips']['cartoon']) ?>">Watch a scene</button><?php endif; ?></div></div></div>
  <?php endforeach; ?>
  </div>
  <div class="cards-hidden"><?php foreach ($advs as $id => $a): ?><div class="card" data-adv="<?= h($id) ?>" data-title="<?= h($a['title']) ?>"></div><?php endforeach; ?></div>
</div></section>

<section><div class="wrap">
  <h2 class="title">Cartoon or real. You see both.</h2>
  <p class="lede">Every free preview comes in both looks, so you can pick the one you love when you order.</p>
  <div class="pair"><?php foreach (STYLES as $s): ?>
    <figure><video src="img/<?= h($s['clip']) ?>" poster="img/<?= h($s['img']) ?>" muted loop playsinline controls preload="metadata"></video><figcaption><?= h($s['label']) ?><span><?= h($s['long']) ?></span></figcaption></figure>
  <?php endforeach; ?></div>
</div></section>

<section><div class="wrap">
  <h2 class="title">How it works</h2>
  <ol class="steps">
    <li><b>Pick an adventure</b><span>Choose the story they will love most.</span></li>
    <li><b>Add one clear photo</b><span>A photo of their face is all it takes.</span></li>
    <li><b>Watch the free preview</b><span>We email you your child as the hero, as a cartoon and as a real-looking movie.</span></li>
    <li><b>Order the full movie</b><span>Love it? Order the full movie, delivered by email.</span></li>
  </ol>
</div></section>

<section><div class="wrap">
  <h2 class="title">Two gifts come with every movie</h2>
  <p class="lede">Both are PDF downloads that come with the movie. Print them as many times as you like.</p>
  <div class="gft">
    <div><h3>Their own coloring book</h3><p>20 pages where your child colors themselves into the adventure with Emma and Bailey. A <?= h(GIFTS['coloring']['value']) ?> value.</p></div>
    <div><h3>Posters with your child</h3><p>Emma and Bailey posters with your child in them, in both Cartoon and Real. A <?= h(GIFTS['poster']['value']) ?> value.</p></div>
  </div>
</div></section>

<section><div class="wrap">
  <div class="safe"><h2 class="title">Your child's photo stays private</h2>
  <p>We use it only to create your child's movie. It is never made public, never sold and never used to train AI. We delete it <?= PHOTO_DAYS_AFTER_DELIVERY ?> days after the movie is delivered, or 30 days after the preview if you don't order.</p></div>
</div></section>

<section><div class="wrap">
  <h2 class="title">Questions</h2>
  <details><summary>Can brothers and sisters be in the same movie?</summary><p>Yes. Add up to <?= MAX_KIDS ?> children to one movie, each with their own photo. They go on the adventure together with Emma and Bailey. Two children: <?= '$' . number_format(KID_PRICES[2] / 100, 2) ?><?= MAX_KIDS > 2 ? '. Three children: $' . number_format(KID_PRICES[3] / 100, 2) : '' ?>.</p></details>
  <details><summary>How long does it take?</summary><p>Your free preview is usually ready within 24 hours. The full movie follows after you order.</p></details>
  <details><summary>What if we don't love it?</summary><p>You only pay after seeing the free preview, so you know what you're getting. If something in the movie isn't right, write to us and we'll fix it.</p></details>
  <details><summary>What's the difference between Cartoon and Real movie?</summary><p>Cartoon turns your child into a 3D animated character, like the Emma and Bailey shows. Real movie has a live-action look: your child, Emma and Bailey look like real people in a family film. Same story, same price, and your free preview shows both.</p></details>
  <details><summary>Who are Emma and Bailey?</summary><p>Emma and her Cavapoo puppy Bailey are the stars of our animated series and The Magic Book coloring book.</p></details>
</div></section>

<section><div class="wrap next">
  <img src="img/adv-berry-woods.jpg" alt="The Berry Woods Adventure" loading="lazy">
  <div><h2 class="title">Ready to see them on screen?</h2><p>Pick an adventure and add one photo. Your free preview comes by email.</p>
  <a class="hb" href="#adventures">Create my free preview</a> <button type="button" class="share big" data-share>Share with a friend</button></div>
</div></section>
</main>

<div class="wrap"><div class="foot"><span>Emma and Bailey</span><a href="https://doglovers.space/">The Magic Book coloring book</a></div></div>

<div class="toast" id="toast" role="status" aria-live="polite"></div>
<div class="player" id="player" role="dialog" aria-label="Scene"><button type="button" id="pclose" aria-label="Close">×</button><video id="pv" controls playsinline></video></div>

<!-- the 4-step form -->
<dialog id="wiz">
<form id="f" novalidate>
  <div class="wtop"><button type="button" class="back" id="back" aria-label="Back">←</button><span id="advname" class="pill"></span>
  <button type="button" class="x" id="close" aria-label="Close">×</button></div>
  <div class="bar"><i id="barfill"></i></div>
  <input type="hidden" name="adventure" id="adventure">
  <input type="text" name="website" class="hp" tabindex="-1" autocomplete="off">

  <fieldset class="step" data-step="1"><p class="stepn">Step 1 of 4</p><h3>Tell us about your child</h3>
    <label>Child's first name *<input name="name" maxlength="40" placeholder="e.g. Ava" autocomplete="off"></label>
    <label>Pronunciation <em>(optional)</em><input name="pronunciation" maxlength="60" placeholder="e.g. AY-vuh"></label>
    <p class="tip">Tip: write how the name sounds, so Emma says it right.</p>
    <p class="lab">The hero is a… *</p>
    <div class="choices two"><label><input type="radio" name="hero" value="boy"><span>👦 Boy</span></label>
    <label><input type="radio" name="hero" value="girl"><span>👧 Girl</span></label></div>
    <div class="suits" id="suits" hidden><p class="lab"><span class="suitname">Super suit</span> color *</p><div class="choices three"><?php foreach (SUIT_DOTS as $c => $hex): ?><label data-kid="<?= isset(SUITS['boy'][$c]) ? 'boy ' : '' ?><?= isset(SUITS['girl'][$c]) ? 'girl' : '' ?>"><input type="radio" name="suit" value="<?= h($c) ?>" disabled><span><i class="dot" style="background:<?= $hex ?>"></i><?= h(ucfirst($c)) ?></span></label><?php endforeach; ?></div><p class="tip suittip">⭐ Their first letter goes on the gold star on their chest.</p></div>
    <?php for ($i = 2; $i <= MAX_KIDS; $i++): ?>
    <div class="kidx" id="kid<?= $i ?>" hidden><p class="lab kidh">Child <?= $i ?> <button type="button" class="kidrm" data-rm="<?= $i ?>" aria-label="Remove child <?= $i ?>">Remove</button></p>
      <label>First name *<input name="name<?= $i ?>" maxlength="40" autocomplete="off" disabled></label>
      <label>Pronunciation <em>(optional)</em><input name="pronunciation<?= $i ?>" maxlength="60" disabled></label>
      <div class="choices two"><label><input type="radio" name="hero<?= $i ?>" value="boy" disabled><span>👦 Boy</span></label>
      <label><input type="radio" name="hero<?= $i ?>" value="girl" disabled><span>👧 Girl</span></label></div>
      <div class="suits" id="suits<?= $i ?>" hidden><p class="lab"><span class="suitname">Super suit</span> color *</p><div class="choices three"><?php foreach (SUIT_DOTS as $c => $hex): ?><label data-kid="<?= isset(SUITS['boy'][$c]) ? 'boy ' : '' ?><?= isset(SUITS['girl'][$c]) ? 'girl' : '' ?>"><input type="radio" name="suit<?= $i ?>" value="<?= h($c) ?>" disabled><span><i class="dot" style="background:<?= $hex ?>"></i><?= h(ucfirst($c)) ?></span></label><?php endforeach; ?></div><p class="tip suittip">⭐ Their first letter goes on the gold star on their chest.</p></div></div>
    <?php endfor; ?>
    <button type="button" class="kidadd" id="kidadd">＋ Add another child</button>
    <p class="tip" id="kidprice">One child <?= '$' . number_format(KID_PRICES[1] / 100, 2) ?> · two <?= '$' . number_format(KID_PRICES[2] / 100, 2) ?><?= MAX_KIDS > 2 ? ' · three $' . number_format(KID_PRICES[3] / 100, 2) : '' ?>. You only pay after the free preview.</p>
    <p class="lab">Your relationship *</p>
    <div class="choices"><?php foreach (RELATIONSHIPS as $r): ?><label><input type="radio" name="relationship" value="<?= h($r) ?>"><span><?= h($r) ?></span></label><?php endforeach; ?></div>
  </fieldset>

  <fieldset class="step" data-step="2" hidden><p class="stepn">Step 2 of 4</p><h3>What's the occasion? ✨</h3>
    <div class="choices"><?php foreach (OCCASIONS as $r): ?><label><input type="radio" name="occasion" value="<?= h($r) ?>"><span><?= h($r) ?></span></label><?php endforeach; ?></div>
    <label>A message at the end of the movie <em>(optional)</em><textarea name="message" maxlength="150" rows="3" placeholder="e.g. Happy birthday, Ava! We love you so much."></textarea></label>
    <p class="tip aiwrow"><button type="button" class="aiw" id="aiw">✨ Let AI help me write it</button><span><span id="mcount">0</span> / 150</span></p>
  </fieldset>

  <fieldset class="step" data-step="3" hidden><p class="stepn">Step 3 of 4</p><h3>Upload their photo</h3>
    <label class="drop" id="drop"><input type="file" id="photo" accept="image/*"><img id="thumb" alt="" hidden>
      <span id="droptext">📷<br><b>Add a photo</b><br><span class="btn small">Choose a photo</span></span></label>
    <?php for ($i = 2; $i <= MAX_KIDS; $i++): ?>
    <div class="kidphoto" id="kp<?= $i ?>" hidden><p class="lab">Photo of <span class="kpn">child <?= $i ?></span> *</p>
    <label class="drop"><input type="file" class="xphoto" data-i="<?= $i ?>" accept="image/*"><img alt="" hidden>
      <span>📷<br><b>Add a photo</b><br><span class="btn small">Choose a photo</span></span></label></div>
    <?php endfor; ?>
    <ul class="tips"><li>✓ Bright and natural</li><li>✓ Face clear, no sunglasses</li><li>✓ One child per photo</li><li>✓ Show their hairstyle</li></ul>
    <label class="check"><input type="checkbox" name="consent" value="yes"> I confirm I have permission to use <span id="consentwho">this child's photo</span> to create their adventure.</label>
    <label class="check"><input type="checkbox" name="yt_optout" value="yes"> Don't share my child's movie on YouTube.</label>
    <p class="tip">We use the photo only for this movie and delete it after delivery. <a href="#" id="privacy">How we protect photos</a></p>
  </fieldset>

  <fieldset class="step" data-step="4" hidden><p class="stepn">Step 4 of 4</p><h3>Where should we send the preview?</h3>
    <label>Your email *<input type="email" name="email" maxlength="120" placeholder="you@example.com" autocomplete="email"></label>
<?php if (SMS_ON): ?>
    <label>Mobile number (optional)<input type="tel" name="phone" maxlength="20" placeholder="(555) 555-1234" autocomplete="tel"></label>
    <label class="chk"><input type="checkbox" name="sms_ok" value="yes"> Text me when my preview and movie are ready (up to 3 texts per order; message and data rates may apply; reply STOP to opt out)</label>
<?php endif; ?>
    <p class="tip">We'll email your free preview here. No card needed.</p>
  </fieldset>

  <fieldset class="step" data-step="5" hidden><h3>🎬 We're creating the preview!</h3>
    <p id="donetext"></p><a class="btn" id="donelink" href="#">See the preview page</a></fieldset>

  <p class="err" id="err" role="alert"></p>
  <div class="actions" id="actions"><button type="button" class="btn" id="next">Next →</button></div>
  <p class="fine" id="fine">Free preview · See it before you pay · One-time payment</p>
</form>
</dialog>

<script src="movie.js?v=<?= filemtime(__DIR__ . '/movie.js') ?>"></script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.13.0/dist/gsap.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.13.0/dist/ScrollTrigger.min.js"></script>
<script src="home.js?v=<?= filemtime(__DIR__ . '/home.js') ?>"></script>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js"}}</script>
<script type="module" src="home-3d.js?v=<?= filemtime(__DIR__ . '/home-3d.js') ?>"></script>
<?= track_js('home') ?>
</body></html>
