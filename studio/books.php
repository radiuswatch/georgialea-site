<?php
/* AI Books by Joseph Townsel (Joseph, 2026-12-27: "only on spark studios make it the last tab on the list with its own page that
 * displays the 3 books at the top with a video under them with maya explaining what the books are about"; price $6.99 each).
 * GET            the page (3 books, Maya's video, questions)
 * POST buy=slug  opens a Stripe checkout for one book (no account needed)
 * GET ?sid=cs_…  after paying: records the sale once, emails the buyer their link, shows the download buttons
 * GET ?dl=cs_…&f=pdf|epub   sends the file (only for a paid, recorded checkout; files live outside the web folder)
 * Sales are kept in studio-data/ebook-sales.json (server only). Book files: studio-data/ebooks/<slug>.pdf / .epub */
declare(strict_types=1);
require __DIR__ . '/lib.php';

const EB_PRICE = 699;
const EB_BOOKS = [
  'simply' => ['title' => 'AI Explained Simply', 'sub' => 'A Plain-Words Guide for Everyone', 'file' => 'AI-Explained-Simply',
    'who' => 'Start here',
    'about' => 'No technical background needed. What AI really is, where it already hides in your day, how to use it for real help with letters, bills and learning, and how to keep your family safe from cloned voices, deepfakes and new scams.'],
  'beginners' => ['title' => 'AI for Beginners', 'sub' => 'Your Step-by-Step Start with AI Tools', 'file' => 'AI-for-Beginners',
    'who' => 'Your first real projects',
    'about' => 'One clear step at a time, from your first conversation with an AI assistant to finished writing, pictures, videos and voices you will be glad to share, with the habits that matter most: ask precisely, check everything, stay safe and honest.'],
  'pros' => ['title' => 'AI for Pros', 'sub' => 'Agents, Automation and Quality at Scale', 'file' => 'AI-for-Pros',
    'who' => 'For builders',
    'about' => 'How to brief coding agents and give them standing rules, deploy without losing work, connect APIs and connectors safely, schedule agents that respect a budget, chain picture, video and voice models, and build checkers that catch what the models miss.'],
];

function eb_sales(): array { return st_read(ST_DATA . '/ebook-sales.json', []); }
function eb_file(string $slug, string $f): string { return ST_DATA . '/ebooks/' . $slug . '.' . $f; }
function eb_url(string $q = ''): string { return ST_SITE . '/books.php' . $q; }
function eb_h(string $s): string { return htmlspecialchars($s, ENT_QUOTES); }

/** Check a checkout with Stripe and record it once. Returns the sale, or [] if it is not a paid book checkout. */
function eb_settle(string $sid): array {
  if (!preg_match('/^cs_[A-Za-z0-9_]{10,200}$/', $sid)) return [];
  $have = eb_sales()[$sid] ?? null;
  if ($have) return $have;
  $s = st_stripe('GET', '/v1/checkout/sessions/' . $sid);
  $slug = (string)($s['metadata']['ebook'] ?? '');
  if (($s['payment_status'] ?? '') !== 'paid' || !isset(EB_BOOKS[$slug]) || ($s['metadata']['site'] ?? '') !== 'spark-studio') return [];
  if ((int)($s['amount_subtotal'] ?? 0) < EB_PRICE) { st_log('ebook settle: low amount', ['sid' => substr($sid, 0, 24)]); return []; }
  $email = (string)($s['customer_details']['email'] ?? $s['customer_email'] ?? '');
  $sale = ['slug' => $slug, 't' => time(), 'email' => $email, 'dl' => 0, 'pi' => (string)($s['payment_intent'] ?? '')];
  $new = false;
  st_locked('ebooks', function () use ($sid, &$sale, &$new) {
    $all = eb_sales();
    if (isset($all[$sid])) { $sale = $all[$sid]; return; }
    $all[$sid] = $sale; $new = true;
    st_write(ST_DATA . '/ebook-sales.json', $all);
  });
  if ($new && $email !== '') {
    $b = EB_BOOKS[$slug]; $link = eb_url('?sid=' . rawurlencode($sid));
    st_mail($email, 'Your book: ' . $b['title'],
      "Thank you for buying {$b['title']} by Joseph Townsel.\n\nDownload it here (PDF for any phone, tablet or computer, plus a Kindle file):\n$link\n\nKeep this email: the link works whenever you want to download the book again.\n\nSpark Studios");
  }
  return $sale;
}

// ---------- download ----------
if (isset($_GET['dl'])) {
  $sid = (string)$_GET['dl']; $f = ($_GET['f'] ?? 'pdf') === 'epub' ? 'epub' : 'pdf';
  $sale = preg_match('/^cs_[A-Za-z0-9_]{10,200}$/', $sid) ? (eb_sales()[$sid] ?? null) : null;
  $path = $sale ? eb_file($sale['slug'], $f) : '';
  if (!$sale || !empty($sale['refunded']) || !is_file($path) || !st_rate_ok('ebdl:' . $sid, 30, 86400)) { http_response_code(404); header('Content-Type: text/plain'); echo "That download link isn't valid. Please use the link in your email, or contact us from the Help Center."; exit; }
  st_locked('ebooks', function () use ($sid) { $all = eb_sales(); if (isset($all[$sid])) { $all[$sid]['dl'] = (int)($all[$sid]['dl'] ?? 0) + 1; st_write(ST_DATA . '/ebook-sales.json', $all); } });
  header('Content-Type: ' . ($f === 'pdf' ? 'application/pdf' : 'application/epub+zip'));
  header('Content-Disposition: attachment; filename="' . EB_BOOKS[$sale['slug']]['file'] . '.' . $f . '"');
  header('Content-Length: ' . filesize($path)); header('Cache-Control: private, no-store'); header('X-Robots-Tag: noindex');
  readfile($path); exit;
}

// ---------- buy ----------
$err = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
  $slug = (string)($_POST['buy'] ?? '');
  $ip = $_SERVER['REMOTE_ADDR'] ?? '';
  if (!isset(EB_BOOKS[$slug])) $err = 'Please pick a book.';
  elseif (st_stripe_mode() === '') $err = 'The book store opens soon.';
  elseif (!st_rate_ok('ebbuy:' . $ip, 15)) $err = 'Too many tries. Please wait a few minutes.';
  else {
    $b = EB_BOOKS[$slug];
    $s = st_stripe('POST', '/v1/checkout/sessions', ['mode' => 'payment', 'allow_promotion_codes' => 'true',
      'success_url' => eb_url('?sid={CHECKOUT_SESSION_ID}'), 'cancel_url' => eb_url('#books'),
      'metadata' => ['site' => 'spark-studio', 'ebook' => $slug],
      'line_items' => [['quantity' => 1, 'price_data' => ['currency' => 'usd', 'unit_amount' => EB_PRICE,
        'product_data' => ['name' => $b['title'] . ' by Joseph Townsel (ebook: PDF + Kindle)', 'tax_code' => 'txcd_10302000']]]]]);
    if (!empty($s['url'])) { header('Location: ' . $s['url'], true, 303); exit; }
    st_log('ebook checkout failed', ['error' => $s['error']['message'] ?? '?']);
    $err = 'We could not open the payment page. Please try again.';
  }
}

// ---------- after paying ----------
$sale = []; $wait = false;
if (isset($_GET['sid'])) { $sale = eb_settle((string)$_GET['sid']); $wait = !$sale; }
$sid = $sale ? (string)$_GET['sid'] : '';
header('Cache-Control: ' . ($sid || $wait ? 'private, no-store' : 'public, max-age=300'));
$v = 2;   // bump when the video or covers change
?><!doctype html><html lang="en"><head><meta charset="utf-8"><script>try{document.documentElement.setAttribute("data-theme",localStorage.getItem("spark-theme")||"dark")}catch(e){document.documentElement.setAttribute("data-theme","dark")}</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI Books by Joseph Townsel · Spark Studios</title>
<meta name="description" content="Three books to learn AI in plain words: AI Explained Simply, AI for Beginners and AI for Pros, by Joseph Townsel. Read on any phone, tablet, computer or Kindle.">
<?php if ($sid || $wait): ?><meta name="robots" content="noindex"><?php endif; ?>
<meta property="og:title" content="AI Books by Joseph Townsel"><meta property="og:description" content="Learn AI in plain words, one step at a time."><meta property="og:image" content="<?= eb_h(ST_SITE) ?>/img/books/share.jpg">
<link rel="icon" href="img/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">
<style>
:root{--bg:#F7F8FC;--card:#fff;--ink:#0F172A;--mut:#475569;--line:#E2E8F0;--acc:#2563EB;--acc2:#7C3AED;--ok:#047857;--err:#B91C1C}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#070A14;--card:#0F1424;--ink:#F1F5FF;--mut:#A3AECB;--line:#232B42;--acc:#60A5FA;--acc2:#A78BFA;--ok:#6EE7B7;--err:#FDA4AF}}
:root[data-theme="dark"]{--bg:#070A14;--card:#0F1424;--ink:#F1F5FF;--mut:#A3AECB;--line:#232B42;--acc:#60A5FA;--acc2:#A78BFA;--ok:#6EE7B7;--err:#FDA4AF}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 Inter,system-ui,sans-serif}
.in{max-width:1060px;margin:0 auto;padding:0 16px}a{color:var(--acc)}
header{border-bottom:1px solid var(--line);background:var(--card)}header .in{display:flex;align-items:center;justify-content:space-between;padding-block:14px}
.logo{display:flex;align-items:center;gap:10px;font:700 19px 'Space Grotesk',Inter,sans-serif;color:var(--ink);text-decoration:none}.back{font-weight:600;text-decoration:none}
h1,h2,h3{font-family:'Space Grotesk',Inter,sans-serif;line-height:1.15;letter-spacing:-.02em}
h1{font-size:clamp(30px,5.5vw,46px);margin:34px 0 6px;text-align:center}.lead{text-align:center;color:var(--mut);font-size:19px;margin:0 auto 26px;max-width:640px}
.g{background:linear-gradient(100deg,var(--acc),var(--acc2));-webkit-background-clip:text;background-clip:text;color:transparent}
.books{display:grid;gap:18px;grid-template-columns:repeat(auto-fit,minmax(270px,1fr))}
.bk{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:16px;display:flex;flex-direction:column;gap:10px}
.bk img{width:100%;height:auto;aspect-ratio:2/3;object-fit:cover;border-radius:10px;box-shadow:0 10px 30px rgba(0,0,0,.25)}
.tag{font:700 13px Inter,sans-serif;text-transform:uppercase;letter-spacing:.06em;color:var(--acc2)}
.bk h2{font-size:23px;margin:0}.bk .sub{color:var(--mut);margin:0;font-size:15px}.bk p.ab{margin:0;font-size:15.5px;flex:1}
.buy{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:6px}.price{font:700 22px 'Space Grotesk',Inter,sans-serif}
.btn{min-height:48px;border:0;border-radius:12px;background:linear-gradient(100deg,var(--acc),var(--acc2));color:#fff;font:700 16px Inter,sans-serif;padding:0 22px;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center}
.btn.sec{background:var(--card);color:var(--ink);border:1px solid var(--line)}
.vid{max-width:560px;margin:34px auto 0;text-align:center}.vid video{width:100%;border-radius:18px;border:1px solid var(--line);background:#000;display:block}
.vid p{color:var(--mut);margin:10px 0 0;font-size:15px}
.box{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:22px;margin:24px auto;max-width:760px}
.ok{color:var(--ok);font-weight:700}.err{color:var(--err);font-weight:700;text-align:center}
.faq{max-width:760px;margin:40px auto 0}.faq h2{font-size:24px}
details{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 18px;margin:10px 0}summary{font-weight:700;cursor:pointer}details p{margin:10px 0 2px}
footer{border-top:1px solid var(--line);margin-top:50px;padding:24px 0 40px;color:var(--mut);font-size:15px}
footer .in{display:flex;flex-wrap:wrap;gap:8px 18px;justify-content:space-between}footer a{color:inherit}
</style></head><body>
<header><div class="in"><a class="logo" href="./"><svg width="30" height="30" viewBox="0 0 32 32" aria-hidden="true"><defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3B82F6"/><stop offset="1" stop-color="#A855F7"/></linearGradient></defs><rect width="32" height="32" rx="9" fill="url(#lg)"/><path d="M16 7l2.6 6.4L25 16l-6.4 2.6L16 25l-2.6-6.4L7 16l6.4-2.6z" fill="#fff"/></svg>Spark Studios</a><a class="back" href="./">← Back to the studio</a></div></header>
<main class="in">
<?php if ($sid): $b = EB_BOOKS[$sale['slug']]; ?>
<div class="box" style="margin-top:34px">
<p class="ok">Thank you! Your book is ready.</p>
<h2 style="margin:6px 0"><?= eb_h($b['title']) ?></h2>
<p>Download it below. We also emailed you this link so you can download it again any time.</p>
<p style="display:flex;gap:10px;flex-wrap:wrap"><a class="btn" href="books.php?dl=<?= eb_h(rawurlencode($sid)) ?>&amp;f=pdf">Download the PDF</a><a class="btn sec" href="books.php?dl=<?= eb_h(rawurlencode($sid)) ?>&amp;f=epub">Download for Kindle (EPUB)</a></p>
<p style="color:var(--mut);font-size:15px;margin-bottom:0">The PDF reads on any phone, tablet or computer. To read on a Kindle, send the EPUB file with Amazon's free Send to Kindle.</p>
</div>
<?php elseif ($wait): ?>
<div class="box" style="margin-top:34px"><p><b>We're confirming your payment.</b> This usually takes a few seconds.</p><p><a class="btn" href="">Check again</a></p><p style="color:var(--mut);font-size:15px;margin-bottom:0">Your download link is also on its way to your email. Still stuck? <a href="help.html#contact">Contact us</a>.</p></div>
<?php endif; ?>

<h1 id="books">Learn AI with <span class="g">three books</span></h1>
<p class="lead">Written by Joseph Townsel from everything he learned building Spark Studios with AI. Plain words, real stories and steps you can follow, whatever you want to create.</p>
<?php if ($err): ?><p class="err"><?= eb_h($err) ?></p><?php endif; ?>
<div class="books">
<?php foreach (EB_BOOKS as $slug => $b): ?>
<section class="bk">
<img src="img/books/cover-<?= $slug ?>.jpg?v=<?= $v ?>" width="600" height="900" alt="<?= eb_h($b['title']) ?> by Joseph Townsel, book cover" loading="lazy">
<span class="tag"><?= eb_h($b['who']) ?></span>
<h2><?= eb_h($b['title']) ?></h2><p class="sub"><?= eb_h($b['sub']) ?></p>
<p class="ab"><?= eb_h($b['about']) ?></p>
<form class="buy" method="post" action="books.php"><span class="price">$6.99</span><input type="hidden" name="buy" value="<?= $slug ?>"><button class="btn" type="submit">Buy the book</button></form>
</section>
<?php endforeach; ?>
</div>

<div class="vid">
<video controls playsinline preload="metadata" poster="img/books/maya-poster.jpg?v=<?= $v ?>"><source src="img/books/maya-ai-books.mp4?v=<?= $v ?>" type="video/mp4"></video>
<p>Maya, our AI-created spokesperson, on which book fits you.</p>
</div>

<div class="faq">
<h2>Questions</h2>
<details><summary>What do I get?</summary><p>A PDF you can read on any phone, tablet or computer, plus an EPUB file for Kindle and other e-readers. You download them right after paying, and we email you the link too.</p></details>
<details><summary>Which book should I start with?</summary><p>New to AI? Start with <b>AI Explained Simply</b>. Ready to create your first real projects? <b>AI for Beginners</b>. Already using AI for work and want to run it every day? <b>AI for Pros</b>.</p></details>
<details><summary>Do I need an account?</summary><p>No. You pay on a secure checkout page and download right away. No account or subscription.</p></details>
<details><summary>Lost your download link?</summary><p>Check your email for the message we sent after you paid, or <a href="help.html#contact">contact us</a> and we'll send it again.</p></details>
</div>
</main>
<footer><div class="in"><span>© 2026 Spark Studios</span><span><a href="./">Studio</a> · <a href="help.html">Help Center</a> · <a href="help.html#contact">Contact us</a> · <a href="terms.html">Terms</a> · <a href="terms.html#refunds">Refunds</a> · <a href="privacy.html">Privacy</a></span></div></footer>
</body></html>
