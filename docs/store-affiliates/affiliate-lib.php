<?php
// Store affiliates (Joseph, 2026-12-08): "add a banner ... for both dog and cat stores for an affiliate that pays 50% on all sales that come
// from their code on a weekly payout on all items in the store".
// - Free sign-up at appplanetusa.com/affiliate/. Joseph approves each one in Admin → Creators → Store → Store affiliate earnings.
// - The affiliate shares /doglovers/store/?a=CODE or /catlovers/store/?a=CODE (or any store page with ?a=CODE). The code is remembered
//   for AF_DAYS days (cookie). Every purchase on those two stores in that time (single items, carts, personalized books, gifts) records
//   the code, and 50% of what the customer paid goes to the affiliate.
// - One code per sale: a school/team fundraiser link and an affiliate link replace each other (the last link the buyer clicked wins), so a
//   sale never pays two 50% shares. No commission when the buyer's email is the affiliate's own.
// - Weekly payout: sales Monday to Sunday are paid by hand the following Friday. The admin lists what each affiliate is owed and
//   records each payment. The affiliate's private page (portal/affiliate.php?t=TOKEN) shows links, sales and earnings (no buyer names or emails).
// Data: portal-data/affiliates.json {list:{CODE:{...}}}. Sales: creator-sales.json, fields 'af' and 'af_amt' on each sale.
require_once __DIR__ . '/creator-shop.php';
require_once __DIR__ . '/creator-store.php';   // st_head / st_foot page layout

const AF_STORES = ['doglovers', 'catlovers'];
const AF_SHARE = 0.5;
const AF_DAYS = 30;
const AF_COOKIE = 'apu_af';
// Payouts by Apple Pay or Zelle only (Joseph, 2026-12-08: "I only want to pay via Apple Pay and Zelle").
// Older sign-ups keep what they chose; it shows as is until they send a new Apple Pay or Zelle phone/email.
const AF_PAY = ['applepay' => 'Apple Pay', 'zelle' => 'Zelle'];
/** An Apple Pay / Zelle destination: an email, or a US phone number (10 digits, or 11 starting with 1). */
function af_pay_to_ok(string $t): bool { if (norm_email($t)) return true; $d = preg_replace('/\D/', '', $t); return strlen($d) === 10 || (strlen($d) === 11 && $d[0] === '1'); }

function af_data(): array { return store_read('affiliates') + ['list' => []]; }
function af_get(string $code): ?array { return af_data()['list'][$code] ?? null; }
function af_code_ok(string $c): string { $c = strtoupper(trim($c)); return preg_match('/^[A-Z0-9]{4,16}$/', $c) ? $c : ''; }
function af_live(?array $a): bool { return $a && ($a['status'] ?? '') === 'live'; }
function af_link(array $a, string $cid): string { return CS_SITE . '/' . $cid . '/store/?a=' . rawurlencode($a['code']); }
function af_page_link(array $a): string { return CS_SITE . '/portal/affiliate.php?t=' . $a['token']; }
/** Monday 00:00 of the week a time falls in (server time). */
function af_week_start(int $t): int { return strtotime('monday this week', strtotime(date('Y-m-d', $t))); }

/** Call on any Dog Lovers / Cat Lovers page before output: ?a=CODE remembers the affiliate for AF_DAYS days. */
function af_track(string $cid = ''): ?array {
  if ($cid !== '' && !in_array($cid, AF_STORES, true)) return null;
  $q = af_code_ok((string)($_GET['a'] ?? ''));
  if ($q !== '' && ($a = af_get($q)) && af_live($a)) {
    if (!headers_sent()) {
      setcookie(AF_COOKIE, $q, ['expires' => time() + AF_DAYS * 86400, 'path' => '/', 'secure' => true, 'httponly' => true, 'samesite' => 'Lax']);
      if (!empty($_COOKIE['apu_fr'])) setcookie('apu_fr', '', ['expires' => time() - 3600, 'path' => '/', 'secure' => true, 'httponly' => true, 'samesite' => 'Lax']);   // last link wins
    }
    $_COOKIE[AF_COOKIE] = $q; unset($_COOKIE['apu_fr']); return $a;
  }
  return af_current($cid);
}
function af_current(string $cid = ''): ?array {
  if ($cid !== '' && !in_array($cid, AF_STORES, true)) return null;
  $c = af_code_ok((string)($_COOKIE[AF_COOKIE] ?? '')); if ($c === '') return null;
  $a = af_get($c); return af_live($a) ? $a : null;
}
/** Sale fields for a paid checkout: ['af' => CODE, 'af_amt' => 50%] or [] (no code, a fundraiser sale, or the affiliate buying for themselves). */
function af_sale_fields(array $md, string $buyer, float $amount): array {
  $c = af_code_ok((string)($md['af'] ?? '')); if ($c === '' || ($md['fr'] ?? '') !== '') return [];
  $a = af_get($c); if (!$a || in_array($a['status'], ['pending', 'rejected'], true)) return [];
  if ($buyer !== '' && norm_email($buyer) === $a['email']) return [];
  return ['af' => $c, 'af_amt' => round($amount * AF_SHARE, 2)];
}

/** Earnings for one affiliate. 'owed' = earned in finished weeks minus paid; 'week' = this week so far (paid next Friday after it ends). */
function af_totals(array $a, ?array $sales = null): array {
  $sales = array_values(array_filter($sales ?? cs_sales()['sales'], fn($s) => ($s['af'] ?? '') === $a['code']));
  usort($sales, fn($x, $y) => strcmp($y['date'], $x['date']));
  $wk = af_week_start(time()); $earned = 0.0; $week = 0.0; $sum = 0.0;
  foreach ($sales as $s) { $v = (float)($s['af_amt'] ?? 0); $earned += $v; $sum += (float)$s['amount']; if (strtotime($s['date']) >= $wk) $week += $v; }
  $paid = round(array_sum(array_map(fn($p) => (float)$p['amount'], $a['payouts'] ?? [])), 2);
  return ['sales' => $sales, 'count' => count($sales), 'sum' => round($sum, 2), 'earned' => round($earned, 2), 'week' => round($week, 2), 'paid' => $paid,
    'owed' => max(0, round($earned - $week - $paid, 2))];
}
/** For the admin: affiliates waiting for approval, and the total owed for finished weeks. */
function af_summary(): array {
  $L = af_data()['list']; $S = cs_sales()['sales']; $owed = 0.0; $n = 0; $week = 0.0; $earned = 0.0; $paid = 0.0;
  foreach ($L as $a) { if ($a['status'] === 'pending' || $a['status'] === 'rejected') continue; $T = af_totals($a, $S);
    $owed += $T['owed']; $week += $T['week']; $earned += $T['earned']; $paid += $T['paid']; if ($T['owed'] > 0) $n++; }
  return ['pending' => count(array_filter($L, fn($a) => $a['status'] === 'pending')), 'live' => count(array_filter($L, fn($a) => $a['status'] === 'live')),
    'owed' => round($owed, 2), 'owed_n' => $n, 'week' => round($week, 2), 'earned' => round($earned, 2), 'paid' => round($paid, 2)];
}

/** The affiliate banner on the store pages, under the 30% ticker. */
function af_banner(string $cid): string {
  if (!in_array($cid, AF_STORES, true)) return '';
  return '<style>.afban{display:flex;align-items:center;gap:10px 14px;margin:0 0 12px;padding:11px 16px;border-radius:18px;text-decoration:none;color:#fff;'
    . 'background:linear-gradient(120deg,#0f7a4a,#13a35f 55%,#0f7a4a);background-size:200% 100%;animation:afbg 8s ease infinite;border:2px solid #ffd84a;box-shadow:0 6px 20px #0006}'
    . '.afban .ai2{font-size:28px;line-height:1;flex:none}.afban .at{flex:1;min-width:0;line-height:1.3}.afban b{display:block;font:800 16.5px/1.2 Inter,sans-serif}.afban small{display:block;font-size:13px;opacity:.95;margin-top:2px}'
    . '.afban .ag{flex:none;background:#ffd84a;color:#1a1300;font:800 14px Inter;padding:9px 14px;border-radius:99px;white-space:nowrap}.afban:hover .ag{transform:scale(1.05)}'
    . '@keyframes afbg{0%,100%{background-position:0 0}50%{background-position:100% 0}}@media(max-width:520px){.afban{flex-wrap:wrap;padding:10px 12px}.afban b{font-size:15px}.afban .ag{width:100%;text-align:center}}'
    . '@media(prefers-reduced-motion:reduce){.afban{animation:none}}</style>'
    . '<a class="afban" href="/affiliate/"><span class="ai2" aria-hidden="true">💸</span><span class="at"><b>Become an affiliate: earn 50% of every sale from your link</b>'
    . '<small>Every item in the store · paid weekly · free to join</small></span><span class="ag">Join free →</span></a>';
}

/** A new sign-up from the public form. Returns [ok, token or message]. */
function af_signup(array $p): array {
  if (!empty($p['website'])) return [false, 'Something went wrong. Please try again.'];   // honeypot
  $name = clean($p['name'] ?? '', 80); $em = norm_email($p['email'] ?? ''); $how = isset(AF_PAY[$p['pay'] ?? '']) ? $p['pay'] : '';
  $to = clean($p['pay_to'] ?? '', 120);
  if ($name === '' || !$em) return [false, 'Please fill in your name and a valid email.'];
  if ($how === '' || $to === '') return [false, 'Tell us how to pay you each week: Apple Pay or Zelle.'];
  if (!af_pay_to_ok($to)) return [false, 'Enter the phone number or email you use for ' . AF_PAY[$how] . '.'];
  if (empty($p['ok_terms'])) return [false, 'Please tick the box to agree to the affiliate terms.'];
  // Already registered (Joseph, 2026-12-08): say so, and email the private page link (never open someone's page from a typed email).
  foreach (af_data()['list'] as $x) if ($x['email'] === $em && $x['status'] !== 'rejected') {
    if (!af_cn_get($em)) af_cn_join($x);   // older store-only account: add ClipNow with the same code
    af_send_page_link($x);
    return [false, 'You\'re already registered. One sign-up covers the Dog Lovers and Cat Lovers stores and ClipNow, and your code and links are the same on every site. We just emailed your private page link to ' . $em . '.', 'already'];
  }
  $cn = af_cn_get($em);   // already a ClipNow affiliate: the stores join the same account, with the same code
  $want = $cn ? af_code_ok((string)$cn['code']) : '';
  $C = af_cn_read()['codes'];
  $base = substr(preg_replace('/[^A-Z0-9]/', '', strtoupper($name)), 0, 8); if (strlen($base) < 3) $base = 'PAL';
  $a = ['name' => $name, 'email' => $em, 'phone' => clean($p['phone'] ?? '', 30), 'pay' => $how, 'pay_to' => $to, 'where' => clean($p['where'] ?? '', 300),
    'status' => 'pending', 'token' => new_id(16), 'created' => date('c'), 'approved' => '', 'payouts' => [], 'log' => [['at' => date('c'), 'what' => 'signed up']]];
  if ($cn) $a['log'][] = ['at' => date('c'), 'what' => 'joined the stores from an existing ClipNow affiliate account'];
  $code = store_update('affiliates', function (&$d) use ($a, $base, $want, $C) {
    $d['list'] = $d['list'] ?? [];
    if ($want !== '' && !isset($d['list'][$want])) $c = $want;
    else do { $c = $base . random_int(10, 999); } while (isset($d['list'][$c]) || isset($C[strtolower($c)]));   // free on every site
    $d['list'][$c] = ['code' => $c] + $a; return $c;
  });
  $a['code'] = $code;
  if (!$cn) af_cn_join($a);   // one sign-up, every program: the same account on ClipNow
  @send_mail_text(PORTAL_NOTIFY, 'New store affiliate sign-up: ' . $name, "$name signed up as a Dog Lovers / Cat Lovers store affiliate.\n\nEmail: $em" . ($a['phone'] ? "\nPhone: " . $a['phone'] : '')
    . "\nPaid by: " . AF_PAY[$how] . ' (' . $to . ')' . ($a['where'] ? "\nWhere they'll share: " . $a['where'] : '')
    . ($cn ? "\nAlready a ClipNow affiliate, so it's the same account and code." : "\nAlso enrolled in the ClipNow affiliate program (same code).")
    . "\n\nApprove or reject it here:\nhttps://appplanetusa.com/portal/admin.php?tab=affiliates#aff\n", $em);
  @send_mail_text($em, 'We got your affiliate sign-up', "Hi $name,\n\nThanks for signing up as a Dog Lovers and Cat Lovers store affiliate. It's free.\n\n"
    . "We review every sign-up by hand, usually within one business day. When you're approved we'll email you your links.\n\n"
    . af_all_sites_text($a, (bool)$cn)
    . "Your private page (keep it to yourself):\n" . af_page_link($a) . "\n\nQuestions? Just reply to this email.\n\nApp Planet USA\n");
  return [true, $a['token']];
}

// ------------------------------------------------------------------ pages
/** appplanetusa.com/affiliate/ : how it works + the free sign-up form. */
function af_public_page(): void {
  $a = '#ffd84a'; $bg = '#10261b'; $err = ''; $already = false;
  if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') {
    require_once __DIR__ . '/ratelimit.php'; form_rate_guard('af-signup', 6);
    $res = af_signup($_POST); [$ok, $r] = $res; if ($ok) { header('Location: /portal/affiliate.php?t=' . $r . '&new=1', true, 303); return; } $err = $r; $already = ($res[2] ?? '') === 'already';
  }
  st_head('Become a Store Affiliate · Earn 50% · Free', 'Share the Dog Lovers and Cat Lovers stores and earn 50% of every sale from your link, on every item, paid weekly. Free to join.', CS_SITE . '/affiliate/', $a, $bg, CS_SITE . st_img_url('i', 'magicbook1'));   // share picture (SEO, 2026-12-09)
  echo '<header class="top"><p class="ai">Free to join</p><h1>Earn 50% of every sale you send us</h1><p class="lead">Share the <b>Dog Lovers</b> and <b>Cat Lovers</b> stores with your followers, friends or customers. '
    . 'You earn <b>50% of every purchase</b> made through your link: coloring books, posters and personalized books. Paid every week.</p></header>';
  echo '<ol class="steps" style="max-width:620px;margin:22px auto"><li><b>Sign up below.</b> It\'s free.</li><li><b>We approve you</b>, usually within one business day, and email you your links.</li>'
    . '<li><b>Share your links</b> anywhere: social posts, groups, your website, texts to friends. Your link is remembered for ' . AF_DAYS . ' days, so a sale still counts if they come back later.</li>'
    . '<li><b>Get paid weekly.</b> Sales from Monday to Sunday are paid the following Friday. Your private page shows every sale and what you\'ve earned.</li></ol>'
    . '<p class="msg" style="max-width:620px;margin:0 auto 16px"><b>Store purchases only.</b> You earn on purchases made in the Dog Lovers and Cat Lovers stores. '
    . 'No commission is paid on books bought on Amazon or anywhere else. Shoppers who arrive through your link won\'t see the Amazon button, so they buy in the store.</p>';   // 2026-12-09
  echo '<p class="msg" style="max-width:620px;margin:0 auto 16px"><b>One sign-up, every site.</b> Joining also makes you a <b>ClipNow</b> affiliate (clipnow.vip, the video clipping app). '
    . 'You get one code that works on the Dog Lovers store, the Cat Lovers store and ClipNow. Already signed up on any of them? Just enter the same email: you don\'t need to register again.</p>';
  echo '<form class="f" method="post">' . ($err ? '<p class="msg' . ($already ? '' : ' bad') . '">' . h($err) . '</p>' : '')
    . '<label>Your name<input name="name" maxlength="80" required value="' . h($_POST['name'] ?? '') . '"></label>'
    . '<label>Your email<input type="email" name="email" maxlength="120" required value="' . h($_POST['email'] ?? '') . '"></label>'
    . '<label>Phone (optional)<input name="phone" maxlength="30" value="' . h($_POST['phone'] ?? '') . '"></label>'
    . '<label>How should we pay you?<select name="pay">' . implode('', array_map(fn($k, $v) => '<option value="' . $k . '"' . (($_POST['pay'] ?? '') === $k ? ' selected' : '') . '>' . h($v) . '</option>', array_keys(AF_PAY), AF_PAY)) . '</select></label>'
    . '<label>Your Apple Pay or Zelle phone number or email<input name="pay_to" maxlength="120" required value="' . h($_POST['pay_to'] ?? '') . '" placeholder="(555) 555-1234 or you@email.com"></label>'
    . '<p class="small">We pay by Apple Pay or Zelle only.</p>'
    . '<label>Where will you share your link? (optional)<textarea name="where" maxlength="300" rows="3" placeholder="Instagram @…, a Facebook group, my blog…">' . h($_POST['where'] ?? '') . '</textarea></label>'
    . '<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">'
    . '<label class="ck"><input type="checkbox" name="ok_terms" value="1" required><span>I agree to the affiliate terms: I earn 50% of what customers pay for purchases made through my link within ' . AF_DAYS . ' days of clicking it, '
    . 'paid weekly (sales Monday to Sunday are paid the following Friday). Only purchases made in the Dog Lovers and Cat Lovers stores count: no commission is paid on Amazon sales or sales anywhere else. My own purchases and fundraiser sales don\'t count. I won\'t spam, make false claims or post my link where it isn\'t allowed, and I\'ll mention that I earn from my link. '
    . 'App Planet USA can end the program or my account at any time, and pays what I\'ve already earned. Affiliates paid $600 or more in a year may be asked for a W-9 for tax reporting. '
    . 'I also agree to the <a href="https://clipnow.vip/terms.html#affiliates" target="_blank" rel="noopener">ClipNow affiliate terms</a>, since this sign-up enrolls me there too.</span></label>'
    . '<button class="btn" type="submit" style="margin-top:16px">Sign up free</button></form>';
  st_foot();
}

/** portal/affiliate.php?t=TOKEN : the affiliate's private page. */
function af_private_page(): void {
  header('X-Robots-Tag: noindex'); $t = (string)($_GET['t'] ?? ''); $x = null;
  if (preg_match('/^[a-f0-9]{32}$/', $t)) foreach (af_data()['list'] as $y) if (hash_equals($y['token'], $t)) $x = $y;
  if (!$x) { http_response_code(404); echo 'Not found'; return; }
  $a = '#ffd84a'; $bg = '#10261b';
  st_head('Your affiliate page', 'Your store affiliate earnings.', af_page_link($x), $a, $bg);
  echo '<meta name="robots" content="noindex"><header class="top"><p class="ai">Private page · keep this link to yourself</p><h1>Hi ' . h($x['name']) . '!</h1>';
  if (!empty($_GET['new'])) echo '<p class="msg">Thanks for signing up! We emailed you a copy of this link. We review every sign-up by hand, usually within one business day.</p>';
  if ($x['status'] === 'pending') { echo '<p class="lead">Your store affiliate account is waiting for approval. We\'ll email ' . h($x['email']) . ' with your links as soon as it\'s ready.</p></header>' . af_all_sites_html($x); st_foot(); return; }
  if ($x['status'] === 'rejected') { echo '<p class="lead">We weren\'t able to approve this affiliate account. Questions? Use the contact form on either store.</p></header>'; st_foot(); return; }
  $T = af_totals($x);
  echo '<p class="lead">' . ($x['status'] === 'live' ? 'You earn 50% of every sale from your links. Paid weekly: sales Monday to Sunday are paid the following Friday.' : 'This affiliate account is stopped, so new sales no longer count. We pay what you\'ve already earned.') . '</p></header>';
  $box = fn($n, $l) => '<div style="flex:1;min-width:140px;padding:16px;border-radius:16px;background:#ffffff12;text-align:center"><div style="font:800 26px Inter">' . $n . '</div><div class="small">' . $l . '</div></div>';
  echo '<div style="display:flex;flex-wrap:wrap;gap:12px;max-width:760px;margin:20px auto">' . $box($T['count'], 'sales') . $box(h(money($T['week'])), 'this week so far') . $box(h(money($T['owed'])), 'to be paid Friday') . $box(h(money($T['paid'])), 'paid to you') . '</div>';
  if ($x['status'] === 'live') {
    echo '<h2 style="text-align:center">Your links</h2>';
    foreach (AF_STORES as $cid) { $c = cs_creator($cid); if (!$c) continue; $u = af_link($x, $cid);
      echo '<div class="acct" style="font-size:15px;word-break:break-all;margin-top:10px">' . h($c['name']) . ': <b>' . h($u) . '</b> <button type="button" class="pill" onclick="navigator.clipboard.writeText(' . h(json_encode($u)) . ');this.textContent=\'Copied!\'">Copy</button></div>'; }
    echo '<p class="small" style="text-align:center">Your code is <b>' . h($x['code']) . '</b>. Add <b>?a=' . h($x['code']) . '</b> to any Dog Lovers or Cat Lovers store page. Please mention that you earn from your link (for example #ad or "affiliate link").</p>';
  }
  echo '<h2 style="text-align:center">Your sales</h2>';
  if (!$T['sales']) echo '<p class="sec" style="text-align:center">No sales yet. Share your links to get started!</p>';
  else { echo '<div style="max-width:760px;margin:0 auto;overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:14px"><tr style="text-align:left;opacity:.7"><th style="padding:6px">Date</th><th style="padding:6px">Item</th><th style="padding:6px">Sale</th><th style="padding:6px">Your 50%</th></tr>';
    foreach ($T['sales'] as $s) echo '<tr style="border-top:1px solid #ffffff1a"><td style="padding:6px">' . h(fmt_date($s['date'])) . '</td><td style="padding:6px">' . h($s['product']) . '</td><td style="padding:6px">' . h(money($s['amount'])) . '</td><td style="padding:6px">' . h(money($s['af_amt'])) . '</td></tr>';
    echo '</table><p class="small">Buyer names and emails are private and never shown.</p></div>'; }
  if (!empty($x['payouts'])) { echo '<h2 style="text-align:center">Payments to you</h2><ul style="max-width:620px;margin:0 auto">';
    foreach (array_reverse($x['payouts']) as $p) echo '<li>' . h(fmt_date($p['at'])) . ': ' . h(money($p['amount'])) . ($p['note'] ? ' · ' . h($p['note']) : '') . '</li>'; echo '</ul>'; }
  echo af_all_sites_html($x);
  echo '<p class="small" style="text-align:center;margin-top:24px">' . (isset(AF_PAY[$x['pay']]) && $x['pay_to'] !== '' ? 'We pay by ' . h(AF_PAY[$x['pay']]) . ' to ' . h($x['pay_to']) . '.' : 'Add your Apple Pay or Zelle phone number or email in your ClipNow affiliate dashboard so we can pay you.') . ' To change it, or for any question, use the contact form on either store.</p>';
  st_foot();
}

// ------------------------------------------------------------------ admin (Creators → Store → Store affiliate earnings)
function af_admin_html(callable $f, callable $hid): string {
  $L = af_data()['list']; uasort($L, fn($a, $b) => strcmp($b['created'], $a['created'])); $S = cs_sales()['sales']; $M = af_summary();
  $wk = af_week_start(time()); $fri = date('l, M j', strtotime('friday this week', $wk));
  $stat = fn($n, $l, $w = false) => '<div class="stat' . ($w ? ' warn' : '') . '"><b>' . $n . '</b><span>' . $l . '</span></div>';
  $o = '<section class="q" id="aff"><h3>Store affiliate earnings <small>· separate from fundraisers</small></h3>'
    . '<div class="stats pstats">' . $stat(h(money($M['owed'])), 'Owed now (pay by ' . h($fri) . ')', $M['owed'] > 0) . $stat(h(money($M['week'])), 'Earned this week (paid next Friday)')
    . $stat(h(money($M['earned'])), 'Earned, all time') . $stat(h(money($M['paid'])), 'Paid out') . $stat($M['live'], 'Active affiliates') . $stat($M['pending'], 'Waiting for approval', $M['pending'] > 0) . '</div>'
    . '<p class="hint">Anyone can sign up free at <a href="/affiliate/" target="_blank">appplanetusa.com/affiliate/</a>. Approve to email them their links. They earn 50% of every Dog Lovers / Cat Lovers sale from their link '
    . '(remembered ' . AF_DAYS . ' days; not their own purchases; a fundraiser link replaces it). Weekly: pay sales from Monday to Sunday the following Friday, then record the payment here.</p>';
  if (!$L) return $o . '<p>No affiliates yet.</p></section>';
  foreach ($L as $c => $x) {
    $T = af_totals($x, $S); $tag = ['pending' => 'pending', 'live' => 'live'][$x['status']] ?? '';
    $o .= '<div class="st-l" style="grid-template-columns:1fr"><div><b>' . h($x['name']) . '</b><span class="st-tag ' . $tag . '">' . h(['pending' => 'Waiting', 'live' => 'Active', 'stopped' => 'Stopped', 'rejected' => 'Rejected'][$x['status']] ?? $x['status']) . '</span>'
      . '<br><small>Code ' . h($c) . ' · ' . h($x['email']) . ($x['phone'] ? ', ' . h($x['phone']) : '') . ' · signed up ' . h(fmt_date($x['created'])) . '</small>'
      . '<br><small>' . ($x['pay_to'] !== '' ? 'Pay by ' . h(AF_PAY[$x['pay']] ?? $x['pay']) . ': ' . h($x['pay_to']) : '<b style="color:#F5C451">Payout not set yet</b> (they add it in their ClipNow dashboard)') . '</small>'
      . (($x['from'] ?? '') === 'clipnow' ? '<br><small>Signed up on ClipNow (one account, same code on every site)</small>' : '') . ($x['where'] ? '<br><small>Shares on: ' . h($x['where']) . '</small>' : '');
    if ($x['status'] !== 'pending' && $x['status'] !== 'rejected')
      $o .= '<p style="margin:6px 0">' . $T['count'] . ($T['count'] === 1 ? ' sale · ' : ' sales · ') . h(money($T['sum'])) . ' total · earned ' . h(money($T['earned'])) . ' · this week ' . h(money($T['week'])) . ' · paid ' . h(money($T['paid'])) . ' · <b>owed now ' . h(money($T['owed'])) . '</b></p>'
        . '<p style="margin:4px 0"><small><a href="' . h(af_page_link($x)) . '" target="_blank">their private page</a></small></p>';
    if ($T['sales']) $o .= af_admin_sales($x, $T);   // "See sales" list (Joseph, 2026-12-08)
    if ($x['status'] === 'pending') $o .= $f('cr_st_af') . $hid('code', $c) . $hid('do', 'approve') . '<button class="pill" type="submit">Approve and email them</button></form> '
      . $f('cr_st_af', ' onsubmit="return confirm(\'Reject this affiliate and tell them?\')"') . $hid('code', $c) . $hid('do', 'reject') . '<button class="pill danger" type="submit">Reject</button></form>';
    elseif ($x['status'] === 'live') $o .= $f('cr_st_af', ' onsubmit="return confirm(\'Stop this affiliate? New sales stop counting; what they earned is still owed.\')"') . $hid('code', $c) . $hid('do', 'stop') . '<button class="pill danger" type="submit">Stop</button></form>';
    elseif ($x['status'] === 'stopped') $o .= $f('cr_st_af') . $hid('code', $c) . $hid('do', 'restart') . '<button class="pill" type="submit">Turn back on</button></form>';
    if ($x['status'] !== 'pending' && $x['status'] !== 'rejected') $o .= ' ' . $f('cr_st_af') . $hid('code', $c) . $hid('do', 'pay') . '<input name="amount" inputmode="decimal" placeholder="Amount paid" value="' . ($T['owed'] > 0 ? h(number_format($T['owed'], 2, '.', '')) : '') . '" style="width:120px"> ' . '<select name="note" aria-label="Paid by" style="width:auto">' . implode('', array_map(fn($m) => '<option' . ($m === (AF_PAY[$x['pay']] ?? '') ? ' selected' : '') . '>' . $m . '</option>', ['Apple Pay', 'Zelle'])) . '</select>' . ' <button class="pill" type="submit">Record payment</button></form>';
    $o .= '</div></div>';
  }
  return $o . '</section>';
}
function af_admin_post(): array {
  $c = af_code_ok((string)($_POST['code'] ?? '')); $do = (string)($_POST['do'] ?? ''); $x = $c !== '' ? af_get($c) : null;
  if (!$x) return ['Affiliate not found.', 'store', ''];
  $log = function (string $st, string $what) use ($c) { store_update('affiliates', function (&$d) use ($c, $st, $what) { if ($st !== '') $d['list'][$c]['status'] = $st; if ($st === 'live' && empty($d['list'][$c]['approved'])) $d['list'][$c]['approved'] = date('c'); $d['list'][$c]['log'][] = ['at' => date('c'), 'what' => $what]; }); };
  if ($do === 'approve' && $x['status'] === 'pending') {
    $log('live', 'approved'); $x = af_get($c);
    $links = ''; foreach (AF_STORES as $cid) if ($cr = cs_creator($cid)) $links .= $cr['name'] . ":\n" . af_link($x, $cid) . "\n\n";
    $ok = send_mail_text($x['email'], 'You\'re approved: your affiliate links', "Hi " . $x['name'] . ",\n\nYou're approved as a Dog Lovers and Cat Lovers store affiliate.\n\nYOUR LINKS (share these):\n" . $links
      . "You earn 50% of every purchase made through your links, on every item, for " . AF_DAYS . " days after someone clicks. Please mention that you earn from your link (for example #ad).\n\n"
      . "PAYMENT: weekly. Sales from Monday to Sunday are paid the following Friday by " . (AF_PAY[$x['pay']] ?? '') . " to " . $x['pay_to'] . ".\n\n"
      . "YOUR PRIVATE PAGE (sales and earnings):\n" . af_page_link($x) . "\nKeep this one to yourself.\n\nQuestions? Just reply to this email.\n\nApp Planet USA\n");
    return ['Approved ' . $x['name'] . '. ' . ($ok ? 'They were emailed their links.' : 'The email could not be sent; send them ' . af_page_link($x)), 'store', ''];
  }
  if ($do === 'reject' && $x['status'] === 'pending') {
    $log('rejected', 'rejected');
    @send_mail_text($x['email'], 'About your affiliate sign-up', "Hi " . $x['name'] . ",\n\nThank you for signing up. Unfortunately we aren't able to approve this affiliate account. If you have questions, just reply to this email.\n\nApp Planet USA\n");
    return ['Rejected; they were told.', 'store', ''];
  }
  if ($do === 'stop' && $x['status'] === 'live') { $log('stopped', 'stopped by admin'); return ['Stopped. New sales no longer count; what they earned is still owed.', 'store', '']; }
  if ($do === 'restart' && $x['status'] === 'stopped') { $log('live', 'turned back on by admin'); return ['Turned back on.', 'store', '']; }
  if ($do === 'pay') {
    $amt = round((float)preg_replace('/[^0-9.]/', '', (string)($_POST['amount'] ?? '')), 2); if ($amt <= 0) return ['Enter the amount you paid.', 'store', ''];
    store_update('affiliates', function (&$d) use ($c, $amt) { $d['list'][$c]['payouts'][] = ['at' => date('c'), 'amount' => $amt, 'note' => in_array($_POST['note'] ?? '', ['Apple Pay', 'Zelle'], true) ? $_POST['note'] : 'Zelle']; });
    return ['Recorded a payment of ' . money($amt) . ' to ' . $x['name'] . '.', 'store', ''];
  }
  return ['Nothing changed.', 'store', ''];
}

// ------------------------------------------------------------------ code box at checkout (Joseph, 2026-12-08: "add the code box at checkout")
// Stripe Checkout can't show our own fields on this account (Managed Payments refuses them), so the box comes up on the store right
// before Stripe: tapping any Buy / Gift / Checkout button asks "Have a code?" (optional). A store affiliate code or a running school
// fundraiser code works the same as arriving through that link (it replaces any earlier link; one code per sale).
/** Normalize + look up a typed code. Returns ['kind' => 'af'|'fr', 'code' => CODE, 'label' => text] or null. */
function af_code_lookup(string $cid, string $raw): ?array {
  $c = strtoupper(preg_replace('/[^A-Za-z0-9]/', '', $raw)); if ($c === '' || strlen($c) > 16 || !in_array($cid, AF_STORES, true)) return null;
  require_once __DIR__ . '/fundraiser-lib.php';
  if (($f = fr_get($c)) && fr_running($f)) return ['kind' => 'fr', 'code' => $c, 'label' => '50% of your purchase supports ' . $f['org'] . '. Thank you!'];
  if (($a = af_get($c)) && af_live($a)) return ['kind' => 'af', 'code' => $c, 'label' => 'Code ' . $c . ' applied.'];
  return null;
}
/** Apply a typed code before checkout (sets the same cookie as the link). '' = no code typed, 'ok', or 'bad'. */
function af_apply_code(string $cid, string $raw): string {
  if (trim($raw) === '') return '';
  $x = af_code_lookup($cid, $raw); if (!$x) return 'bad';
  $g = $_GET; $_GET = [$x['kind'] === 'fr' ? 'f' : 'a' => $x['code']];
  if ($x['kind'] === 'fr') fr_track($cid); else af_track($cid);
  $_GET = $g; return 'ok';
}
/** The code currently remembered for this visitor (fundraiser first, as at checkout), for prefilling the box. */
function af_code_now(string $cid): string {
  require_once __DIR__ . '/fundraiser-lib.php';
  if ($f = fr_current($cid)) return $f['code'];
  return ($a = af_current($cid)) ? $a['code'] : '';
}
/** The "Have a code?" step: a small dialog shown when any form posting to creator-buy.php is submitted. */
function af_code_box(string $cid): string {
  if (!in_array($cid, AF_STORES, true)) return '';
  $now = af_code_now($cid); $bad = ($_GET['code'] ?? '') === 'bad';
  return '<style>.cdlg{position:fixed;inset:0;z-index:90;display:flex;align-items:center;justify-content:center;padding:16px;background:#000a}.cdlg[hidden]{display:none}'
    . '.cdlg .cb{width:100%;max-width:420px;background:#1d1729;color:#f6efe9;border:2px solid #ffd84a;border-radius:20px;padding:22px 20px;box-shadow:0 20px 60px #000c;box-sizing:border-box}'
    . '.cdlg h3{margin:0 0 6px;font:800 20px Inter,sans-serif}.cdlg p{margin:0 0 12px;font-size:14px;line-height:1.45;opacity:.9}.cdlg input{width:100%;box-sizing:border-box;padding:13px 14px;border-radius:12px;border:2px solid #ffffff40;background:#ffffff12;color:#fff;font:700 17px Inter;text-transform:uppercase;letter-spacing:.04em}'
    . '.cdlg input:focus{outline:0;border-color:#ffd84a}.cdlg .cm{min-height:20px;margin:8px 0 0;font-size:13.5px;font-weight:700}.cdlg .cm.ok{color:#3ddc84}.cdlg .cm.bad{color:#ff8a8a}'
    . '.cdlg .cgo{display:block;width:100%;margin-top:12px;padding:14px;border:0;border-radius:14px;background:#ffd84a;color:#1a1300;font:800 16px Inter;cursor:pointer}.cdlg .cgo[disabled]{opacity:.6}'
    . '.cdlg .cx{display:block;width:100%;margin-top:8px;padding:8px;border:0;background:none;color:#f6efe9;opacity:.75;font:600 13.5px Inter;cursor:pointer;text-decoration:underline}</style>'
    . ($bad ? '<p class="msg bad" style="text-align:center;max-width:620px;margin:12px auto">That code wasn\'t found or has ended. Check it and try again, or check out without a code.</p>' : '')
    . '<div class="cdlg" id="cdlg" hidden role="dialog" aria-modal="true" aria-labelledby="cdT"><div class="cb"><h3 id="cdT">🎟️ Have a code?</h3>'
    . '<p>Got an affiliate or school fundraiser code? Type it here. It\'s optional and doesn\'t change your price.</p>'
    . '<input id="cdI" maxlength="16" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="Code (optional)" value="' . h($now) . '" aria-label="Affiliate or fundraiser code">'
    . '<p class="cm" id="cdM" aria-live="polite"></p><button type="button" class="cgo" id="cdG">Continue to checkout →</button><button type="button" class="cx" id="cdX">Cancel</button></div></div>'
    . '<script>(function(){var D=document.getElementById("cdlg"),I=document.getElementById("cdI"),M=document.getElementById("cdM"),G=document.getElementById("cdG"),X=document.getElementById("cdX"),F=null;document.body.appendChild(D);'
    . 'function msg(t,k){M.textContent=t;M.className="cm "+(k||"");}'
    . 'function go(code){var h=F.querySelector("input[name=code]");if(!h){h=document.createElement("input");h.type="hidden";h.name="code";F.appendChild(h);}h.value=code;F.dataset.coded="1";D.hidden=true;F.submit();}'
    . 'function check(code,retry){return fetch("/portal/creator-buy.php?check="+encodeURIComponent(code)+"&c=' . h($cid) . '",{credentials:"same-origin"}).then(function(r){return r.text();}).then(function(t){'
    . 'var m=!retry&&t.match(/document\\.cookie\\s*=\\s*"(humans_\\d+=[^";]*)/);if(m){document.cookie=m[1]+"; path=/";return check(code,true);}return JSON.parse(t);});}'
    . 'document.addEventListener("submit",function(e){var f=e.target;if(!f||!/creator-buy\\.php$/.test(f.getAttribute("action")||"")||f.dataset.coded==="1"||e.defaultPrevented)return;'
    . 'e.preventDefault();F=f;msg("");G.disabled=false;D.hidden=false;setTimeout(function(){I.focus();},50);});'
    . 'G.onclick=function(){var c=I.value.replace(/[^A-Za-z0-9]/g,"").toUpperCase();if(!c){go("");return;}G.disabled=true;msg("Checking…");'
    . 'check(c,false).then(function(j){if(j.ok){msg("✓ "+j.label,"ok");setTimeout(function(){go(c);},700);}else{G.disabled=false;msg("That code wasn\'t found or has ended. Fix it, or clear the box to continue without a code.","bad");}},'
    . 'function(){go(c);});};'   // can't check right now: the server checks it again
    . 'I.addEventListener("keydown",function(e){if(e.key==="Enter"){e.preventDefault();G.click();}});X.onclick=function(){D.hidden=true;};D.addEventListener("click",function(e){if(e.target===D)D.hidden=true;});'
    . 'document.addEventListener("keydown",function(e){if(e.key==="Escape")D.hidden=true;});})();</script>';
}

/** Admin: every sale from one affiliate, newest first. Status: payments are matched to the oldest earnings first, so each sale is
 *  "Paid", "Owed" (a finished week, pay this Friday) or "This week" (paid the Friday after this week ends). */
function af_admin_sales(array $x, array $T): string {
  $wk = af_week_start(time()); $left = $T['paid']; $st = [];
  foreach (array_reverse($T['sales']) as $s) { $v = (float)($s['af_amt'] ?? 0);
    if (strtotime($s['date']) >= $wk) $st[$s['id']] = ['This week', ''];
    elseif ($left + 0.005 >= $v) { $left -= $v; $st[$s['id']] = ['Paid', 'live']; }
    else { $left = 0; $st[$s['id']] = ['Owed', 'pending']; } }
  $o = '<details style="margin:8px 0"><summary style="cursor:pointer;font-weight:700">See ' . ($T['count'] === 1 ? '1 sale' : $T['count'] . ' sales') . '</summary>'
    . '<div style="overflow-x:auto"><table class="split" style="width:100%;margin-top:8px;font-size:13.5px"><thead><tr><th>Date</th><th>Store</th><th>Item</th><th>Buyer</th><th>Sale</th><th>Their 50%</th><th>Status</th></tr></thead><tbody>';
  foreach ($T['sales'] as $s) { $c = cs_creator((string)$s['creator']); [$lbl, $cls] = $st[$s['id']] ?? ['', ''];
    $o .= '<tr><td>' . h(date('M j, g:i a', strtotime($s['date']))) . '</td><td>' . h($c['name'] ?? $s['creator']) . '</td><td>' . h($s['product']) . '</td><td>' . h($s['email'] ?? '') . '</td>'
      . '<td>' . h(money($s['amount'])) . '</td><td>' . h(money($s['af_amt'] ?? 0)) . '</td><td><span class="st-tag ' . $cls . '" style="margin:0">' . h($lbl) . '</span></td></tr>'; }
  return $o . '</tbody></table></div></details>';
}


// ---------------------------------------------------------------- One affiliate account across all sites (Joseph, 2026-12-08:
// "when affiliate signup it enrolls them in all programs across all sites so they don't have to register for each separately";
// "If they try the system tells them that their already registered and it's the same link across all sites").
// The Dog Lovers / Cat Lovers store program (this file) and the ClipNow affiliate program (clipnow-data/affiliates.json) share one
// account per email and ONE code (MAYA42 here, maya42 on ClipNow). A sign-up on either site creates the other at once; ClipNow
// does the same from its side (clipper/admin/lib.php cn_store_join). School fundraisers and Card Studio partners stay separate.
const AF_CN_SITE = 'https://clipnow.vip';
function af_cn_read(): array {
  $f = clipnow_data_dir() . '/affiliates.json'; $d = is_file($f) ? json_decode((string)@file_get_contents($f), true) : null;
  return (is_array($d) ? $d : []) + ['by_id' => [], 'codes' => [], 'emails' => []];
}
function af_cn_get(string $email): ?array { $d = af_cn_read(); $id = $d['emails'][strtolower($email)] ?? ''; return $id !== '' ? ($d['by_id'][$id] ?? null) : null; }
/** Create the ClipNow affiliate account for a store affiliate (same email, name, code and payout), under ClipNow's own lock
 *  (it locks affiliates.json itself, like cn_locked). Returns the ClipNow code, or '' if ClipNow's data can't be reached. */
function af_cn_join(array $a): string {
  $dir = clipnow_data_dir(); if (!is_dir($dir)) return '';
  $f = "$dir/affiliates.json"; $h = @fopen($f, 'c+'); if (!$h || !flock($h, LOCK_EX)) return '';
  try {
    $d = json_decode((string)stream_get_contents($h), true) ?: []; $d += ['by_id' => [], 'codes' => [], 'emails' => []];
    $em = strtolower((string)$a['email']);
    if (isset($d['emails'][$em])) return (string)($d['by_id'][$d['emails'][$em]]['code'] ?? '');
    $code = strtolower((string)$a['code']);
    if (isset($d['codes'][$code])) { $b = substr($code, 0, 12); do { $code = $b . random_int(10, 999); } while (isset($d['codes'][$code])); }   // rare: taken there
    $id = 'a' . bin2hex(random_bytes(6));
    $d['by_id'][$id] = ['id' => $id, 'email' => $em, 'name' => (string)$a['name'], 'code' => $code,
      'handle' => (isset(AF_PAY[$a['pay'] ?? '']) && ($a['pay_to'] ?? '') !== '') ? AF_PAY[$a['pay']] . ': ' . $a['pay_to'] : '',
      'created' => time(), 'status' => 'active', 'clicks' => 0, 'paid_cents' => 0, 'payouts' => [], 'from' => 'appplanet'];
    $d['codes'][$code] = $id; $d['emails'][$em] = $id;
    ftruncate($h, 0); rewind($h); fwrite($h, json_encode($d, JSON_UNESCAPED_SLASHES)); fflush($h); @chmod($f, 0600);
    return $code;
  } finally { flock($h, LOCK_UN); fclose($h); }
}
/** Plain-text paragraph for emails: one account, the same code on every site. */
function af_all_sites_text(array $x, bool $hadCn = false): string {
  $cn = af_cn_get($x['email']);
  return ($hadCn ? "You were already a ClipNow affiliate, so the stores joined the same account.\n" : "One sign-up covers every site: you're also a ClipNow affiliate (clipnow.vip).\n")
    . "Your code is " . $x['code'] . " on every site." . ($cn ? " Your ClipNow link: " . AF_CN_SITE . "/?ref=" . $cn['code'] . "\nSee your ClipNow sales: open " . AF_CN_SITE . "/affiliates and enter " . $x['email'] . " to get a sign-in link." : '') . "\n\n";
}
/** Private page box: the same account and code on the stores and ClipNow. */
function af_all_sites_html(array $x): string {
  $cn = af_cn_get($x['email']);
  $o = '<section style="max-width:620px;margin:26px auto;padding:16px 18px;border-radius:16px;background:#ffffff12"><h2 style="margin:0 0 6px;font-size:20px">One account, every site</h2>'
    . '<p class="small" style="margin:0 0 8px">You only register once. Your code <b>' . h($x['code']) . '</b> works on the Dog Lovers store, the Cat Lovers store and ClipNow.</p>';
  if ($cn && ($cn['status'] ?? '') === 'active') {
    $u = AF_CN_SITE . '/?ref=' . $cn['code'];
    $o .= '<div class="acct" style="font-size:15px;word-break:break-all">ClipNow: <b>' . h($u) . '</b> <button type="button" class="pill" onclick="navigator.clipboard.writeText(' . h(json_encode($u)) . ');this.textContent=\'Copied!\'">Copy</button></div>'
      . '<p class="small" style="margin:8px 0 0">ClipNow sales and payouts are on your ClipNow dashboard: open <a href="' . AF_CN_SITE . '/affiliates" target="_blank" rel="noopener">clipnow.vip/affiliates</a> and enter ' . h($x['email']) . ' to get a sign-in link.</p>';
  }
  return $o . '</section>';
}
/** Email a store affiliate their private page link (used when they try to sign up again). */
function af_send_page_link(array $x): bool {
  return @send_mail_text($x['email'], 'Your affiliate page', "Hi " . $x['name'] . ",\n\nSomeone (hopefully you) tried to sign up again with this email. You're already registered, so there's nothing more to do.\n\n"
    . af_all_sites_text($x) . "Your private page (keep it to yourself):\n" . af_page_link($x) . "\n\nApp Planet USA\n");
}
