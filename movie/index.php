<?php
declare(strict_types=1);
require __DIR__ . '/lib.php';
header('Cache-Control: no-cache');
$advs = ADVENTURES;
?><!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#0d0b10">
<title>Star in an Emma and Bailey Movie | Personalized animated adventure</title>
<meta name="description" content="Turn your child into the hero of their own animated Emma and Bailey adventure. One photo, a free preview, and you only pay if you love it.">
<meta property="og:title" content="Your child, starring in an Emma and Bailey movie">
<meta property="og:description" content="One photo. A free preview. A movie they'll watch again and again.">
<meta property="og:image" content="<?= SITE_URL ?>/img/og.jpg">
<link rel="icon" href="img/icon-512.png">
<link rel="apple-touch-icon" href="img/apple-touch-icon.png">
<meta name="apple-mobile-web-app-title" content="Emma and Bailey">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@400;500;600;700&family=Outfit:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="movie.css?v=<?= filemtime(__DIR__ . '/movie.css') ?>">
<link rel="stylesheet" href="premiere.css?v=<?= filemtime(__DIR__ . '/premiere.css') ?>">
</head>
<body>
<header class="top"><a class="logo" href="./"><img src="img/icon-512.png" alt="">Emma <span>and</span> Bailey</a>
<a class="btn small" href="#adventures">Start</a></header>

<section class="hero" id="home">
  <h1>Your child + a lost<br><em>baby dinosaur.</em></h1>
  <p class="lead short">Your child stars in their own Emma and Bailey movie, made from one photo, and hears their name on screen.</p>
  <button type="button" class="btn big" id="heroGo" data-adv="dinosaur">Make my free preview →</button>
  <p class="heroprice">Free preview first · $39.99 only when you order · No card needed</p>
  <div class="hero-clip"><video src="img/adv-dinosaur-cartoon.mp4" poster="img/adv-dinosaur.jpg" autoplay muted loop playsinline preload="auto" aria-label="The Lost Baby Dinosaur, a scene from the movie"></video></div>
  <a class="other" href="#adventures">Or pick another adventure ↓</a>
  <p class="giftline">🎁 <?= h(GIFTS_LINE) ?></p>
</section>

<section id="adventures" class="adventures">
  <span class="kicker">Now showing</span>
  <h2>Which adventure will they star in?</h2>
  <p class="sub">Tap one, then see your child in the movie before you pay.</p>
  <div class="grid">
  <?php foreach ($advs as $id => $a): ?>
    <div class="card" role="button" tabindex="0" data-adv="<?= h($id) ?>" data-title="<?= h($a['title']) ?>">
      <span class="advmedia"><img src="img/<?= h($a['img']) ?>" alt="" loading="lazy"><?php if (!empty($a['clips'])): ?><span class="pvrow"><?php foreach ($a['clips'] as $st => $clip): ?><button type="button" class="pv" data-clip="img/<?= h($clip) ?>">▶︎ <?= h(STYLES[$st]['label']) ?></button><?php endforeach; ?></span><?php endif; ?></span>
      <?php if ($a['badge']): ?><span class="badge"><?= h($a['badge']) ?></span><?php endif; ?>
      <strong><?= h($a['title']) ?></strong><span class="blurb"><?= h($a['blurb']) ?></span>
      <span class="btn small">Create their adventure →</span>
    </div>
  <?php endforeach; ?>
  </div>
</section>

<section class="how styles-show">
  <span class="kicker">Two styles</span>
  <h2>One free preview, both looks</h2>
  <p class="sub">We make your child's preview in both styles. Pick the one you love when you order.</p>
  <div class="choices two styles"><?php foreach (STYLES as $s): ?><span><span class="media"><img src="img/<?= h($s['img']) ?>" alt="<?= h($s['long']) ?> example: Emma and Bailey" loading="lazy"><button type="button" class="play" data-clip="img/<?= h($s['clip']) ?>" aria-label="Play the <?= h($s['label']) ?> preview">▶︎ Preview</button></span><b><?= h($s['label']) ?></b><small><?= h($s['long']) ?></small></span><?php endforeach; ?></div>
</section>

<section class="how">
  <span class="kicker">How it works</span>
  <h2>From one photo to their own movie</h2>
  <ol><li><b>Pick an adventure</b>Choose the story they'll love most.</li>
  <li><b>Add one photo</b>A clear photo of their face is all it takes.</li>
  <li><b>See the free preview</b>We email you a preview of your child as the hero, as a cartoon and as a real-looking movie.</li>
  <li><b>Get the full movie</b>Love it? Order the full movie, delivered by email.</li></ol>
</section>

<section class="faq">
  <h2>Questions</h2>
  <details><summary>Is my child's photo safe?</summary><p>Yes. We use it only to make your child's movie. It is never made public, never sold and never used to train AI. We delete it <?= PHOTO_DAYS_AFTER_DELIVERY ?> days after the movie is delivered, or 30 days after the preview if you don't order.</p></details>
  <details><summary>How long does it take?</summary><p>Your free preview is usually ready within 24 hours. The full movie follows after you order.</p></details>
  <details><summary>What if we don't love it?</summary><p>You only pay after seeing the free preview, so you know what you're getting. If something in the movie isn't right, write to us and we'll fix it.</p></details>
  <details><summary>What's the difference between Cartoon and Real movie?</summary><p><b>Cartoon</b> turns your child into a 3D animated character, like the Emma and Bailey shows. <b>Real movie</b> has a live-action look: your child, Emma and Bailey look like real people in a family film. Same story, same price, and your free preview shows both.</p></details>
  <details><summary>What are the free gifts?</summary><p>Every movie comes with two free gifts: a 20-page <b>personalized coloring book</b> where your child colors themselves into the adventure with Emma and Bailey ($9.99 value), and an <b>Emma and Bailey poster with your child's name</b> on it ($3.69 value). Both are printable files you download with the movie, so you can print them again and again.</p></details>
  <details><summary>Who are Emma and Bailey?</summary><p>Emma and her Cavapoo puppy Bailey are the stars of our animated series and The Magic Book coloring book.</p></details>
</section>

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
    <ul class="tips"><li>✓ Bright and natural</li><li>✓ Face clear, no sunglasses</li><li>✓ Just one child</li><li>✓ Show their hairstyle</li></ul>
    <label class="check"><input type="checkbox" name="consent" value="yes"> I confirm I have permission to use this child's photo to create their adventure.</label>
    <label class="check"><input type="checkbox" name="yt_optout" value="yes"> Don't share my child's movie on YouTube.</label>
    <p class="tip">We use the photo only for this movie and delete it after delivery. <a href="#" id="privacy">How we protect photos</a></p>
  </fieldset>

  <fieldset class="step" data-step="4" hidden><p class="stepn">Step 4 of 4</p><h3>Where should we send the preview?</h3>
    <label>Your email *<input type="email" name="email" maxlength="120" placeholder="you@example.com" autocomplete="email"></label>
    <p class="tip">We'll email your free preview here. No card needed.</p>
  </fieldset>

  <fieldset class="step" data-step="5" hidden><h3>🎬 We're making the preview!</h3>
    <p id="donetext"></p><a class="btn" id="donelink" href="#">See the preview page</a></fieldset>

  <p class="err" id="err" role="alert"></p>
  <div class="actions" id="actions"><button type="button" class="btn" id="next">Next →</button></div>
  <p class="fine" id="fine">Free preview · See it before you pay · One-time payment</p>
</form>
</dialog>

<footer><p>Emma and Bailey · <a href="https://doglovers.space/">The Magic Book coloring book</a></p></footer>
<script src="movie.js?v=<?= filemtime(__DIR__ . '/movie.js') ?>"></script>
<?= track_js('home') ?>
</body></html>
