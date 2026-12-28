<?php
// Fundraisers (Joseph, 2026-12-03): schools, teams and clubs raise money with the Dog Lovers and Cat Lovers stores.
// - Free to sign up at appplanetusa.com/fundraiser/start/. The organization picks how long the campaign runs (up to FR_MAX_DAYS).
// - Joseph approves each one in Admin → Creators → Store → Fundraisers. Approval emails the organization its private page.
// - Parents use the share link appplanetusa.com/fundraiser/?f=CODE. It remembers the fundraiser (cookie until the campaign ends),
//   and every purchase on those stores while the campaign runs records the code.
// - Sponsor price (Joseph, 2026-12-28: "the sponsor sets the price of each coloring book everything over $3.69 is their profit to keep
//   no more 50-50"; "Each fundraiser only can have one price set for that fundraiser"): the group picks ONE price at sign-up
//   ('price_c', cents). Every $3.69 store item (coloring books, posters, the personalized book) sells at that price to visitors
//   who came through the link, and the group keeps the price minus $3.69 per item. Novels keep their own price and earn nothing.
//   Fundraisers without 'price_c' (made before this change) keep the old 50% of each purchase.
// - The organization's private page (portal/fundraiser.php?t=TOKEN) shows totals and recent sales (no buyer names or emails),
//   the share link, a message for parents, and lets them change the end date. Joseph pays them out by hand and records it in the admin.
// Data: portal-data/fundraisers.json {list:{CODE:{...}}}. Sales: creator-sales.json, field 'fr' on each sale.
require_once __DIR__ . '/creator-shop.php';
require_once __DIR__ . '/creator-store.php';   // st_head / st_foot page layout

const FR_STORES = ['doglovers', 'catlovers'];
const FR_SHARE = 0.5;          // old fundraisers only (no 'price_c')
const FR_BASE_C = 369;         // our part of each item; the group keeps the rest of its price
const FR_PRICE_MIN_C = 469;    // at least $1.00 a book for the group
const FR_PRICE_MAX_C = 2500;
const FR_PRICE_DEF_C = 800;
const FR_MAX_DAYS = 92;
const FR_COOKIE = 'apu_fr';
const FR_LENGTHS = [7 => '1 week', 14 => '2 weeks', 21 => '3 weeks', 28 => '4 weeks', 42 => '6 weeks', 61 => '2 months', 92 => '3 months'];
const FR_KINDS = ['school' => 'School or PTA', 'team' => 'Sports team', 'club' => 'Club or troop', 'church' => 'Church or faith group', 'rescue' => 'Animal rescue or shelter', 'other' => 'Other group'];

function fr_data(): array { return store_read('fundraisers') + ['list' => []]; }
function fr_get(string $code): ?array { return fr_data()['list'][$code] ?? null; }
function fr_code_ok(string $c): string { $c = strtoupper(trim($c)); return preg_match('/^[A-Z0-9]{4,16}$/', $c) ? $c : ''; }
function fr_today(): string { return date('Y-m-d'); }
/** Where a sign-up came from (?src=eb on doglovers.space/fundraiser, Joseph 2026-12-13: "I would like to track it on the admin card"). */
function fr_src($v): string { return substr(preg_replace('/[^a-z0-9_-]/', '', strtolower((string)$v)), 0, 20); }
/** Sign-up page visitors (same private daily count as the free book, key FUNDRAISER in free-stats.json) and sign-ups by source. */
function fr_stats(): array {
  $j = json_decode((string)@file_get_contents(pd_dir() . '/free-stats.json'), true) ?: []; $v = $j['FUNDRAISER'] ?? [];
  $o = ['views' => (int)($v['v'] ?? 0), 'visitors' => array_sum(array_map('count', $v['days'] ?? [])), 'vsrc' => $v['src'] ?? [], 'signups' => 0, 'ssrc' => [], 'live' => 0];
  foreach (fr_data()['list'] as $f) { $o['signups']++; $s = ($f['src'] ?? '') !== '' ? $f['src'] : 'direct'; $o['ssrc'][$s] = ($o['ssrc'][$s] ?? 0) + 1; if (fr_running($f)) $o['live']++; }
  return $o;
}
/** Is this fundraiser taking sales right now? */
function fr_running(?array $f): bool { return $f && ($f['status'] ?? '') === 'live' && fr_today() >= ($f['start'] ?? '9') && fr_today() <= ($f['end'] ?? ''); }
function fr_link(array $f): string { return CS_SITE . '/fundraiser/?f=' . rawurlencode($f['code']); }
function fr_org_link(array $f): string { return CS_SITE . '/portal/fundraiser.php?t=' . $f['token']; }
function fr_end_text(array $f): string { return date('l, F j', strtotime($f['end'])); }
/** The fundraiser's one book price in cents (0 = an old 50% fundraiser). */
function fr_price_c(?array $f): int { return (int)($f['price_c'] ?? 0); }
/** Items that sell at the fundraiser price: every regular $3.69 item (coloring books, posters, personalized book), not novels or links. */
function fr_item_ok(array $it): bool { return ($it['type'] ?? 'pdf') !== 'link' && !in_array('novel', (array)($it['cats'] ?? []), true) && st_cents($it['price'] ?? '') === FR_BASE_C; }
/** What a fundraiser visitor pays for an item, in cents. */
function fr_unit_c(?array $f, array $it): int { return fr_price_c($f) > 0 && fr_item_ok($it) ? fr_price_c($f) : st_cents($it['price'] ?? ''); }
/** The group's profit on one item sold at the fundraiser price, in dollars. */
function fr_each(?array $f): float { return max(0, round((fr_price_c($f) - FR_BASE_C) / 100, 2)); }
/** "$4.31 of every book" (sponsor price) or "50% of every purchase" (old fundraisers). */
function fr_share_text(?array $f): string { return fr_price_c($f) > 0 ? money(fr_each($f)) . ' of every book' : '50% of every purchase'; }
/** The group's share of one sale (sales store 'fr_amt'; very old ones fall back to 50%). */
function fr_sale_amt(array $s): float { return (float)($s['fr_amt'] ?? round((float)$s['amount'] * FR_SHARE, 2)); }

/** Sales and totals for one fundraiser. */
function fr_totals(array $f): array {
  $sales = array_values(array_filter(cs_sales()['sales'], fn($s) => ($s['fr'] ?? '') === $f['code']));
  usort($sales, fn($a, $b) => strcmp($b['date'], $a['date']));
  $sum = round(array_sum(array_map(fn($s) => (float)$s['amount'], $sales)), 2);
  $share = round(array_sum(array_map('fr_sale_amt', $sales)), 2);
  $paid = round(array_sum(array_map(fn($p) => (float)$p['amount'], $f['payouts'] ?? [])), 2);
  return ['sales' => $sales, 'count' => count($sales), 'sum' => $sum, 'share' => $share, 'paid' => $paid, 'owed' => max(0, round($share - $paid, 2)),
    'pct' => ($f['goal'] ?? 0) > 0 ? min(100, (int)round($share / $f['goal'] * 100)) : 0];
}

/** Call on any Dog Lovers / Cat Lovers page before output: ?f=CODE remembers the fundraiser. Returns the running fundraiser or null. */
function fr_track(string $cid = ''): ?array {
  if ($cid !== '' && !in_array($cid, FR_STORES, true)) return null;
  $q = fr_code_ok((string)($_GET['f'] ?? ''));
  if ($q !== '' && ($f = fr_get($q)) && fr_running($f)) {
    if (!headers_sent()) setcookie(FR_COOKIE, $q, ['expires' => strtotime($f['end'] . ' 23:59:59') + 86400, 'path' => '/', 'secure' => true, 'httponly' => true, 'samesite' => 'Lax']);
    if (!headers_sent() && !empty($_COOKIE['apu_af'])) setcookie('apu_af', '', ['expires' => time() - 3600, 'path' => '/', 'secure' => true, 'httponly' => true, 'samesite' => 'Lax']);   // last link wins over a store affiliate (2026-12-08)
    $_COOKIE[FR_COOKIE] = $q; unset($_COOKIE['apu_af']); return $f;
  }
  return fr_current($cid);
}
/** The fundraiser this visitor came from, if it is still running. */
function fr_current(string $cid = ''): ?array {
  if ($cid !== '' && !in_array($cid, FR_STORES, true)) return null;
  $c = fr_code_ok((string)($_COOKIE[FR_COOKIE] ?? '')); if ($c === '') return null;
  $f = fr_get($c); return fr_running($f) ? $f : null;
}

/** Banner for the store pages: "$4.31 of every book supports …" for fundraiser visitors, otherwise the free sign-up invitation. */
function fr_banner(string $cid): string {
  if (!in_array($cid, FR_STORES, true)) return '';
  // Fun, playful and eye-catching (Joseph, 2026-12-03): moving rainbow, confetti, rounded font, wiggling emoji, bouncing button.
  $st = '<link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@600;700&display=swap" rel="stylesheet"><style>'
    . '.frban{position:relative;overflow:hidden;display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:12px 18px;margin:20px auto 8px;max-width:760px;padding:20px 20px 18px;border-radius:26px;text-decoration:none;color:#fff;text-align:center;'
    . 'background:linear-gradient(115deg,#ff2f86,#ff6a1f,#e8368f,#7b2cff,#1f8fff,#00a884,#ff2f86);background-size:400% 400%;animation:frRain 10s ease infinite;box-shadow:0 10px 30px #ff4f9a55,0 0 0 4px #ffffff40 inset}'
    . '.frban:before{content:"";position:absolute;inset:0;pointer-events:none;opacity:.55;background-image:radial-gradient(circle,#fff 2.5px,transparent 3px),radial-gradient(circle,#fff36b 2px,transparent 2.5px),radial-gradient(circle,#ffffffcc 1.8px,transparent 2.2px);'
    . 'background-size:46px 46px,62px 62px,34px 34px;background-position:0 0,20px 28px,12px 8px;animation:frConf 14s linear infinite}'
    . '.frban>*{position:relative}.frban .fi{font-size:46px;line-height:1;display:inline-block;animation:frWig 2.4s ease-in-out infinite;filter:drop-shadow(0 4px 6px #0003)}'
    . '.frban .ft{flex:1 1 300px;line-height:1.3}.frban b{display:block;font:700 23px/1.15 Fredoka,Inter,sans-serif;text-shadow:0 2px 0 #00000055,0 3px 14px #0006}'
    . '.frban small{display:block;font:600 14.5px/1.4 Inter,sans-serif;margin-top:6px;text-shadow:0 1px 2px #0006,0 1px 8px #0005}.frban small i{font-style:normal;background:#fff;color:#ff3d8b;border-radius:99px;padding:1px 8px;font-weight:800;text-shadow:none}'
    . '.frban .fg{display:inline-block;font:700 17px Fredoka,Inter,sans-serif;white-space:nowrap;background:#fff;color:#7b2cff;padding:11px 22px;border-radius:99px;box-shadow:0 5px 0 #0002;animation:frBob 1.8s ease-in-out infinite}'
    . '.frban:hover .fg{transform:scale(1.06)}'
    . '@keyframes frRain{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}@keyframes frConf{to{background-position:0 460px,20px 648px,12px 348px}}'
    . '@keyframes frWig{0%,100%{transform:rotate(-8deg)}50%{transform:rotate(10deg) scale(1.08)}}@keyframes frBob{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}'
    . '@media(max-width:560px){.frban b{font-size:20px}.frban .fg{width:100%}}@media(prefers-reduced-motion:reduce){.frban,.frban:before,.frban .fi,.frban .fg{animation:none}}</style>';
  if ($f = fr_current($cid)) return $st . '<a class="frban" href="/fundraiser/?f=' . h($f['code']) . '"><span class="fi" aria-hidden="true">💛</span><span class="ft"><b>Yay! ' . h(fr_share_text($f)) . ' supports ' . h($f['org']) . ' 🎉</b><small>Thank you! Every purchase until ' . h(fr_end_text($f)) . ' counts toward their goal.</small></span><span class="fg">See their progress →</span></a>';
  return $st . '<a class="frban" href="/fundraiser/start/"><span class="fi" aria-hidden="true">🎒</span><span class="ft"><b>Raise money for your school, team or club! 🎉</b><small>You set the price, and your group keeps <i>everything over $3.69</i> on every book. <i>Free</i> to sign up, and you pick how long it runs.</small></span><span class="fg">Start a fundraiser →</span></a>';
}

/** A new sign-up from the public form. Returns [ok, message]. */
function fr_signup(array $p): array {
  if (!empty($p['website'])) return [false, 'Something went wrong. Please try again.'];   // honeypot
  $org = clean($p['org'] ?? '', 80); $who = clean($p['contact'] ?? '', 80); $em = norm_email($p['email'] ?? '');
  $kind = isset(FR_KINDS[$p['kind'] ?? '']) ? $p['kind'] : 'other'; $city = clean($p['city'] ?? '', 60);
  $goal = (int)preg_replace('/[^0-9]/', '', (string)($p['goal'] ?? '')); $len = $p['length'] ?? '';
  $pc = (int)round((float)preg_replace('/[^0-9.]/', '', (string)($p['price'] ?? '')) * 100);
  $days = isset(FR_LENGTHS[(int)$len]) ? (int)$len : 0; $end = '';
  if ($len === 'date') { $e = (string)($p['end'] ?? ''); $t = strtotime($e); $d = $t ? (int)round(($t - strtotime(fr_today())) / 86400) : 0;
    if (!preg_match('/^\d{4}-\d{2}-\d{2}$/', $e) || $d < 3 || $d > FR_MAX_DAYS) return [false, 'Pick an end date between 3 days and 3 months from today.']; $end = $e; }
  if ($org === '' || $who === '' || !$em) return [false, 'Please fill in the group name, your name and a valid email.'];
  if (!$days && $end === '') return [false, 'Pick how long the fundraiser runs.'];
  if ($goal < 50 || $goal > 100000) return [false, 'Set a goal between $50 and $100,000.'];
  if ($pc < FR_PRICE_MIN_C || $pc > FR_PRICE_MAX_C) return [false, 'Set a book price between ' . money(FR_PRICE_MIN_C / 100) . ' and ' . money(FR_PRICE_MAX_C / 100) . '.'];
  if (empty($p['ok_terms'])) return [false, 'Please tick the box to agree to the fundraiser terms.'];
  // Payouts by Apple Pay or Zelle only (Joseph, 2026-12-08: "I only want to pay via Apple Pay and Zelle").
  $pm = ['applepay' => 'Apple Pay', 'zelle' => 'Zelle'][$p['pay'] ?? ''] ?? ''; $pt = clean($p['pay_to'] ?? '', 120); $pay = '';
  if ($pm !== '' || $pt !== '') {
    $dg = preg_replace('/\D/', '', $pt);
    if ($pm === '') return [false, 'Choose Apple Pay or Zelle for the payout, or leave both payout boxes empty and tell us later.'];
    if (!norm_email($pt) && strlen($dg) !== 10 && !(strlen($dg) === 11 && $dg[0] === '1')) return [false, 'Enter the phone number or email the group uses for ' . $pm . '.'];
    $pay = $pm . ': ' . $pt;
  }
  $base = substr(preg_replace('/[^A-Z0-9]/', '', strtoupper($org)), 0, 10); if (strlen($base) < 3) $base = 'FUND';
  $f = ['org' => $org, 'kind' => $kind, 'city' => $city, 'contact' => $who, 'email' => $em, 'phone' => clean($p['phone'] ?? '', 30), 'goal' => $goal, 'price_c' => $pc,
    'days' => $days, 'end_pick' => $end, 'pay_to' => $pay, 'about' => clean($p['about'] ?? '', 400), 'src' => fr_src($p['src'] ?? ''),
    'status' => 'pending', 'start' => '', 'end' => '', 'token' => new_id(16), 'created' => date('c'), 'payouts' => [], 'log' => [['at' => date('c'), 'what' => 'signed up']]];
  $code = store_update('fundraisers', function (&$d) use ($f, $base) {
    $d['list'] = $d['list'] ?? [];
    do { $c = $base . random_int(10, 99); } while (isset($d['list'][$c]));
    $d['list'][$c] = ['code' => $c] + $f; return $c;
  });
  $f['code'] = $code;
  @send_mail_text(PORTAL_NOTIFY, 'New fundraiser sign-up: ' . $org, "$org signed up for a coloring book fundraiser.\n\nType: " . FR_KINDS[$kind] . ($city ? "\nCity: $city" : '') . "\nContact: $who, $em" . ($f['phone'] ? ', ' . $f['phone'] : '')
    . "\nGoal: \$$goal\nBook price: " . money($pc / 100) . " (group keeps " . money(($pc - FR_BASE_C) / 100) . " a book)\nLength: " . ($days ? FR_LENGTHS[$days] . ' from approval' : 'until ' . $end) . ($f['pay_to'] ? "\nPay to: " . $f['pay_to'] : '') . ($f['about'] ? "\nAbout: " . $f['about'] : '')
    . "\n\nApprove or reject it here:\nhttps://appplanetusa.com/portal/admin.php?tab=creators&v=store#fund\n", $em);
  @send_mail_text($em, 'We got your fundraiser sign-up: ' . $org, "Hi $who,\n\nThanks for signing up $org for a Dog Lovers and Cat Lovers coloring book fundraiser. It's free.\n\n"
    . "We review every sign-up by hand, usually within one business day. When it's approved we'll email you:\n- your share link for parents and supporters,\n- your private page, where you can see your sales and your profit as they come in, and change the end date.\n\n"
    . "You can check on it anytime here:\n" . fr_org_link($f) . "\n\nKeep that link private: anyone with it can see your fundraiser's page.\n\nQuestions? Just reply to this email.\n\nApp Planet USA\nhttps://appplanetusa.com/fundraiser/\n");
  return [true, $f['token']];
}

/** The organization changes its end date from its private page. */
function fr_set_end(string $token, string $end): string {
  $t = strtotime($end); if (!preg_match('/^\d{4}-\d{2}-\d{2}$/', $end) || !$t) return 'Pick a date.';
  return store_update('fundraisers', function (&$d) use ($token, $end) {
    foreach ($d['list'] ?? [] as $c => $f) if (hash_equals($f['token'], $token)) {
      if ($f['status'] !== 'live') return 'You can change the end date once the fundraiser is approved.';
      $max = date('Y-m-d', strtotime($f['start'] . ' +' . FR_MAX_DAYS . ' days'));
      if ($end < fr_today()) return 'The end date can\'t be in the past.';
      if ($end > $max) return 'A fundraiser can run up to 3 months, so the latest end date is ' . date('F j, Y', strtotime($max)) . '.';
      $d['list'][$c]['end'] = $end; $d['list'][$c]['log'][] = ['at' => date('c'), 'what' => 'end date changed to ' . $end . ' by the organization'];
      return 'Saved. Your fundraiser now runs until ' . date('l, F j', strtotime($end)) . '.';
    }
    return 'Fundraiser not found.';
  });
}

/** The ready-to-send message for parents. */
function fr_parent_msg(array $f): string {
  return "Hi everyone! " . $f['org'] . " is raising money with Dog Lovers and Cat Lovers coloring books. " . ucfirst(fr_share_text($f)) . " bought through our link goes to " . $f['org']
    . ". There are coloring books for kids and adults, posters, and personalized coloring books made from your own pet photos. Everything is a downloadable PDF you print at home.\n\n"
    . "Shop here until " . fr_end_text($f) . ":\n" . fr_link($f) . "\n\nThank you for your support!";
}

// ------------------------------------------------------------------ pages
/** appplanetusa.com/fundraiser/  (?f=CODE: the fundraiser's public page; /fundraiser/start/: sign-up) */
function fr_public_page(bool $start = false): void {
  $f = null; $q = fr_code_ok((string)($_GET['f'] ?? '')); if ($q !== '') { $f = fr_get($q); fr_track(); }
  if ($q !== '' && (!$f || !in_array($f['status'], ['live', 'stopped'], true))) { http_response_code(404); $f = null; $start = false; }
  $a = '#f2a93b'; $bg = '#1b1530';
  if ($f) {
    $T = fr_totals($f); $run = fr_running($f); $ended = fr_today() > $f['end'] || $f['status'] === 'stopped';
    st_head($f['org'] . ' Coloring Book Fundraiser', ucfirst(fr_share_text($f)) . ' supports ' . $f['org'] . '. Dog and cat coloring books, posters and personalized books: downloadable PDFs you print at home.', fr_link($f), $a, $bg, CS_SITE . st_img_url('i', 'magicbook1'));   // share picture (SEO, 2026-12-09)
    echo '<header class="top"><p class="ai">Coloring book fundraiser</p><h1>Support ' . h($f['org']) . '</h1><p class="lead">' . ($run ? h(ucfirst(fr_share_text($f))) . ' goes to ' . h($f['org']) . ' until ' . h(fr_end_text($f)) . '.' : ($ended ? 'This fundraiser has ended. Thank you to everyone who took part!' : 'This fundraiser starts soon.')) . '</p></header>';
    echo '<div style="max-width:620px;margin:22px auto;padding:20px;border-radius:18px;background:#ffffff12"><div style="display:flex;justify-content:space-between;font-weight:800"><span>' . h(money($T['share'])) . ' raised</span><span>Goal ' . h(money($f['goal'])) . '</span></div>'
      . '<div style="height:18px;border-radius:99px;background:#ffffff22;margin-top:10px;overflow:hidden"><div style="height:100%;width:' . max(2, $T['pct']) . '%;background:' . $a . ';border-radius:99px"></div></div>'
      . '<p class="small" style="text-align:center">' . $T['count'] . ' purchase' . ($T['count'] === 1 ? '' : 's') . ' so far' . ($run ? ' · ' . max(0, (int)round((strtotime($f['end']) - strtotime(fr_today())) / 86400)) . ' days left' : '') . '</p></div>';
    if ($run) {
      echo '<h2 style="text-align:center">Pick a store</h2><div class="grid">';
      foreach (FR_STORES as $cid) { $c = cs_creator($cid); if (!$c) continue;
        echo '<article class="card"><div class="bd" style="text-align:center">' . (!empty($c['photo']) ? '<img src="/portal/creator-photo.php?c=' . h($cid) . '" alt="" width="96" height="96" style="border-radius:50%;margin:0 auto;object-fit:cover">' : '')
          . '<h3>' . h($c['name']) . '</h3><p>' . h(CS_PAGES[$cid]['bio']) . '</p><a class="btn" href="/' . h($cid) . '/store/?f=' . h($f['code']) . '">Shop ' . h($c['name']) . '</a></div></article>'; }
      echo '</div><p class="small" style="text-align:center;margin-top:16px">Shop from this page and ' . h(fr_share_text($f)) . ' goes to ' . h($f['org']) . (fr_price_c($f) > 0 ? ' (books and posters are ' . h(money(fr_price_c($f) / 100)) . ' each through this fundraiser)' : '') . '. Everything is a downloadable PDF; nothing is printed or shipped. Your orders are always in <a href="/portal/my-orders.php">My orders</a>.</p>';
    }
    echo '<section class="cta"><h2>Run your own fundraiser</h2><p class="lead">Schools, teams and clubs set their own book price and keep everything over $3.69. Free to sign up.</p><a class="btn" href="/fundraiser/start/" style="max-width:320px;margin:14px auto 0">Start a fundraiser</a></section>';
    st_foot(); return;
  }
  $err = ''; $done = false;
  if ($start && ($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST' && is_file(__DIR__ . '/creator-free.php')) { require_once __DIR__ . '/creator-free.php'; cf_visit('FUNDRAISER', fr_src($_GET['src'] ?? '')); }
  if ($start && ($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') {
    require_once __DIR__ . '/ratelimit.php'; form_rate_guard('fr-signup', 6);
    [$ok, $r] = fr_signup($_POST); if ($ok) { header('Location: /portal/fundraiser.php?t=' . $r . '&new=1', true, 303); return; } $err = $r;
  }
  st_head($start ? 'Start a Coloring Book Fundraiser · Free' : 'Coloring Book Fundraisers for Schools, Teams and Clubs', $start ? 'Sign up your school, team, club or church in two minutes. Pick your goal and dates, share one link, and your group keeps everything over $3.69 on every book.' : 'Raise money with Dog Lovers and Cat Lovers coloring books. You set the book price and your group keeps everything over $3.69. Free to sign up, you choose how long it runs.', CS_SITE . '/fundraiser/' . ($start ? 'start/' : ''), $a, $bg, CS_SITE . st_img_url('i', 'magicbook1'));   // share picture (SEO, 2026-12-09)
  echo '<header class="top"><p class="ai">Free to sign up</p><h1>' . ($start ? 'Start your coloring book fundraiser' : 'Coloring book fundraisers') . '</h1><p class="lead">For schools, PTAs, teams, clubs, churches and animal rescues. Share one link with families. <b>You set one price for every book, and your group keeps everything over $3.69</b> while your fundraiser runs.</p></header>';
  echo '<ol class="steps" style="max-width:620px;margin:22px auto"><li><b>Sign up below.</b> It\'s free. Pick your book price, your goal and how long it runs, from 1 week to 3 months.</li><li><b>We approve it</b>, usually within one business day, and email you your share link.</li>'
    . '<li><b>Share the link</b> with families and supporters. They shop the Dog Lovers and Cat Lovers stores: coloring books for kids and adults, posters and personalized books.</li>'
    . '<li><b>Watch it grow.</b> Your private page shows every sale and your profit. When it ends, we send your group its share.</li></ol>'
    . '<p class="msg" style="max-width:620px;margin:0 auto 16px"><b>Store purchases only.</b> Your group earns on purchases made in the Dog Lovers and Cat Lovers stores. '
    . 'Nothing is paid on books bought on Amazon or anywhere else. Supporters who arrive through your link won\'t see the Amazon button, so they buy in the store.</p>';   // 2026-12-09
  if (!$start) { echo '<p style="text-align:center"><a class="btn" href="/fundraiser/start/" style="max-width:320px;margin:0 auto">Start a fundraiser</a></p>'; st_foot(); return; }
  $min = date('Y-m-d', strtotime('+3 days')); $max = date('Y-m-d', strtotime('+' . FR_MAX_DAYS . ' days'));
  echo '<form class="f" method="post"><input type="hidden" name="src" value="' . h(fr_src($_POST['src'] ?? $_GET['src'] ?? '')) . '">' . ($err ? '<p class="msg bad">' . h($err) . '</p>' : '')
    . '<label>Group name<input name="org" maxlength="80" required value="' . h($_POST['org'] ?? '') . '" placeholder="Lincoln Elementary PTA"></label>'
    . '<label>Type of group<select name="kind">' . implode('', array_map(fn($k, $v) => '<option value="' . $k . '"' . (($_POST['kind'] ?? '') === $k ? ' selected' : '') . '>' . h($v) . '</option>', array_keys(FR_KINDS), FR_KINDS)) . '</select></label>'
    . '<label>City and state<input name="city" maxlength="60" value="' . h($_POST['city'] ?? '') . '" placeholder="Atlanta, GA"></label>'
    . '<label>Your name<input name="contact" maxlength="80" required value="' . h($_POST['contact'] ?? '') . '"></label>'
    . '<label>Your email<input type="email" name="email" maxlength="120" required value="' . h($_POST['email'] ?? '') . '"></label>'
    . '<label>Phone (optional)<input name="phone" maxlength="30" value="' . h($_POST['phone'] ?? '') . '"></label>'
    . '<label>Book price for your fundraiser (dollars)<input name="price" id="frP" inputmode="decimal" maxlength="6" required value="' . h($_POST['price'] ?? number_format(FR_PRICE_DEF_C / 100, 2)) . '"></label>'
    . '<p class="small" id="frPs">One price for every coloring book and poster bought through your link. Each one costs us $3.69; your group keeps the rest.</p>'
    . '<label>Fundraising goal (dollars)<input name="goal" inputmode="numeric" maxlength="7" required value="' . h($_POST['goal'] ?? '500') . '"></label>'
    . '<label>How long should it run?<select name="length" id="frL">' . implode('', array_map(fn($k, $v) => '<option value="' . $k . '"' . ((string)($_POST['length'] ?? '28') === (string)$k ? ' selected' : '') . '>' . h($v) . '</option>', array_keys(FR_LENGTHS), FR_LENGTHS))
    . '<option value="date"' . (($_POST['length'] ?? '') === 'date' ? ' selected' : '') . '>Pick an end date</option></select></label>'
    . '<label id="frE" style="' . (($_POST['length'] ?? '') === 'date' ? '' : 'display:none') . '">End date<input type="date" name="end" min="' . $min . '" max="' . $max . '" value="' . h($_POST['end'] ?? '') . '"></label>'
    . '<p class="small">It starts the day we approve it. You can change the end date later from your private page (up to 3 months in all).</p>'
    . '<label>How should we pay the group? (optional, you can tell us later)<select name="pay"><option value="">Choose later</option>'
      . implode('', array_map(fn($k, $v) => '<option value="' . $k . '"' . (($_POST['pay'] ?? '') === $k ? ' selected' : '') . '>' . $v . '</option>', ['applepay', 'zelle'], ['Apple Pay', 'Zelle'])) . '</select></label>'
    . '<label>The group\'s Apple Pay or Zelle phone number or email<input name="pay_to" maxlength="120" value="' . h($_POST['pay_to'] ?? '') . '" placeholder="(555) 555-1234 or treasurer@school.org"></label>'
    . '<p class="small">We pay by Apple Pay or Zelle only.</p>'
    . '<label>Tell us about your group (optional)<textarea name="about" maxlength="400" rows="3">' . h($_POST['about'] ?? '') . '</textarea></label>'
    . '<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">'
    . '<label class="ck"><input type="checkbox" name="ok_terms" value="1" required><span>I can sign up on behalf of this group. I understand it\'s free, that books and posters bought through our link sell at the price we set and the group keeps everything over $3.69 on each one while the fundraiser runs, that only purchases made in the Dog Lovers and Cat Lovers stores count (nothing is paid on Amazon sales or sales anywhere else), and that App Planet USA sends the group\'s share after the fundraiser ends.</span></label>'
    . '<button class="btn" type="submit" style="margin-top:16px">Sign up free</button></form>'
    . '<script>(function(){var s=document.getElementById("frL"),e=document.getElementById("frE");s.onchange=function(){e.style.display=s.value==="date"?"":"none";};'
    . 'var p=document.getElementById("frP"),o=document.getElementById("frPs");function u(){var v=parseFloat(p.value.replace(/[^0-9.]/g,""));o.textContent="One price for every coloring book and poster bought through your link. Each one costs us $3.69; "+(v>=4.69&&v<=25?"your group keeps $"+(v-3.69).toFixed(2)+" a book.":"pick a price from $4.69 to $25.00.");}p.addEventListener("input",u);u();})();</script>';
  st_foot();
}

/** portal/fundraiser.php?t=TOKEN : the organization's private page. */
function fr_org_page(): void {
  header('X-Robots-Tag: noindex'); $t = (string)($_GET['t'] ?? $_POST['t'] ?? ''); $f = null;
  if (preg_match('/^[a-f0-9]{32}$/', $t)) foreach (fr_data()['list'] as $x) if (hash_equals($x['token'], $t)) $f = $x;
  if (!$f) { http_response_code(404); echo 'Not found'; return; }
  $msg = '';
  if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') { require_once __DIR__ . '/ratelimit.php'; form_rate_guard('fr-org', 20); $msg = fr_set_end($t, (string)($_POST['end'] ?? '')); $f = fr_get($f['code']); }
  $a = '#f2a93b'; $bg = '#1b1530'; $T = fr_totals($f);
  st_head($f['org'] . ' · Fundraiser', 'Your fundraiser page.', fr_org_link($f), $a, $bg);
  echo '<meta name="robots" content="noindex"><header class="top"><p class="ai">Private page · keep this link to yourself</p><h1>' . h($f['org']) . '</h1>';
  if (!empty($_GET['new'])) echo '<p class="msg">Thanks for signing up! We emailed you a copy of this link. We review every sign-up by hand, usually within one business day.</p>';
  if ($msg) echo '<p class="msg">' . h($msg) . '</p>';
  if ($f['status'] === 'pending') { echo '<p class="lead">Your fundraiser is waiting for approval. We\'ll email ' . h($f['email']) . ' as soon as it\'s ready, with your share link.</p></header>'; st_foot(); return; }
  if ($f['status'] === 'rejected') { echo '<p class="lead">We weren\'t able to approve this fundraiser. Questions? Email us through the contact form on any of our stores.</p></header>'; st_foot(); return; }
  $run = fr_running($f); $ended = fr_today() > $f['end'] || $f['status'] === 'stopped';
  echo '<p class="lead">' . ($run ? 'Running until ' . h(fr_end_text($f)) . '.' : ($ended ? 'This fundraiser has ended. Thank you!' : 'Starts ' . h(date('l, F j', strtotime($f['start']))) . '.')) . '</p></header>';
  $box = fn($n, $l) => '<div style="flex:1;min-width:140px;padding:16px;border-radius:16px;background:#ffffff12;text-align:center"><div style="font:800 26px Inter">' . $n . '</div><div class="small">' . $l . '</div></div>';
  echo '<div style="display:flex;flex-wrap:wrap;gap:12px;max-width:760px;margin:20px auto">' . $box($T['count'], 'purchases') . $box(h(money($T['sum'])), 'total sales') . $box(h(money($T['share'])), fr_price_c($f) > 0 ? 'your profit (' . h(money(fr_each($f))) . ' a book at ' . h(money(fr_price_c($f) / 100)) . ')' : 'your 50%') . $box(h(money($T['paid'])), 'paid to you so far') . '</div>';
  echo '<div style="max-width:760px;margin:0 auto"><div style="height:16px;border-radius:99px;background:#ffffff22;overflow:hidden"><div style="height:100%;width:' . max(2, $T['pct']) . '%;background:' . $a . '"></div></div><p class="small" style="text-align:center">' . $T['pct'] . '% of your ' . h(money($f['goal'])) . ' goal</p></div>';
  if ($run) {
    echo '<h2 style="text-align:center">Your share link</h2><div class="acct" style="font-size:16px;word-break:break-all"><b>' . h(fr_link($f)) . '</b></div>'
      . '<p style="text-align:center"><button type="button" class="btn" style="max-width:280px;margin:12px auto 0" onclick="navigator.clipboard.writeText(' . h(json_encode(fr_link($f))) . ');this.textContent=\'Copied!\'">Copy link</button></p>'
      . '<h2 style="text-align:center">Message for parents</h2><form class="f"><textarea id="frM" rows="8" readonly>' . h(fr_parent_msg($f)) . '</textarea>'
      . '<button type="button" class="btn" style="margin-top:10px" onclick="navigator.clipboard.writeText(document.getElementById(\'frM\').value);this.textContent=\'Copied!\'">Copy message</button></form>';
  }
  if ($f['status'] === 'live' && !$ended) {
    $max = date('Y-m-d', strtotime($f['start'] . ' +' . FR_MAX_DAYS . ' days'));
    echo '<h2 style="text-align:center">Change the end date</h2><form class="f" method="post"><input type="hidden" name="t" value="' . h($t) . '"><label>End date<input type="date" name="end" min="' . fr_today() . '" max="' . $max . '" value="' . h($f['end']) . '" required></label>'
      . '<p class="small">Up to ' . h(date('F j, Y', strtotime($max))) . ' (3 months from the start). Only purchases made while it runs count.</p><button class="btn" type="submit" style="margin-top:10px">Save end date</button></form>';
  }
  echo '<h2 style="text-align:center">Every sale from your link</h2>';
  if (!$T['sales']) echo '<p class="sec" style="text-align:center">No sales yet. Share your link to get started!</p>';
  else { echo '<div style="max-width:760px;margin:0 auto;overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:14px"><tr style="text-align:left;opacity:.7"><th style="padding:6px">Date</th><th style="padding:6px">Item</th><th style="padding:6px">Sale</th><th style="padding:6px">' . (fr_price_c($f) > 0 ? 'Your profit' : 'Your 50%') . '</th></tr>';
    foreach ($T['sales'] as $s)   /* every sale (2026-12-08) */ echo '<tr style="border-top:1px solid #ffffff1a"><td style="padding:6px">' . h(fmt_date($s['date'])) . '</td><td style="padding:6px">' . h($s['product']) . '</td><td style="padding:6px">' . h(money($s['amount'])) . '</td><td style="padding:6px">' . h(money(fr_sale_amt($s))) . '</td></tr>';
    echo '</table><p class="small">Buyer names and emails are private and never shown.</p></div>'; }
  if (!empty($f['payouts'])) { echo '<h2 style="text-align:center">Payments to your group</h2><ul style="max-width:620px;margin:0 auto">';
    foreach ($f['payouts'] as $p) echo '<li>' . h(fmt_date($p['at'])) . ': ' . h(money($p['amount'])) . ($p['note'] ? ' · ' . h($p['note']) : '') . '</li>'; echo '</ul>'; }
  echo '<p class="small" style="text-align:center;margin-top:24px">We send your group its share after the fundraiser ends.' . ($T['owed'] > 0 ? ' Still to be paid: <b>' . h(money($T['owed'])) . '</b>.' : '') . ' Questions? Use the contact form on any of our stores.</p>';
  st_foot();
}

// ------------------------------------------------------------------ admin (Creators → Store)
function fr_admin_html(callable $f, callable $hid): string {
  $L = fr_data()['list']; uasort($L, fn($a, $b) => strcmp($b['created'], $a['created']));
  $pend = array_filter($L, fn($x) => $x['status'] === 'pending');
  $o = '<section class="q" id="fund"><h3>Fundraisers <small>· ' . count($pend) . ' waiting for approval</small></h3><p class="hint">Schools, teams and clubs sign up free at <a href="/fundraiser/start/" target="_blank">appplanetusa.com/fundraiser/start/</a>. '
    . 'Approve to start it today and email them their links. Each group sets one book price; their visitors pay it for every $3.69 book and poster and the group keeps everything over $3.69 (fundraisers from before Dec 28 keep 50%); pay them by hand after it ends and record it here.</p>';
  if (!$L) return $o . '<p>No fundraisers yet.</p></section>';
  foreach ($L as $c => $x) {
    $T = fr_totals($x); $tag = $x['status'] === 'pending' ? 'pending' : (fr_running($x) ? 'live' : '');
    $lbl = $x['status'] === 'live' ? (fr_running($x) ? 'Running' : (fr_today() > $x['end'] ? 'Ended' : 'Starts ' . $x['start'])) : ucfirst($x['status']);
    $o .= '<div class="st-l" style="grid-template-columns:1fr"><div><b>' . h($x['org']) . '</b> · ' . h(FR_KINDS[$x['kind']] ?? '') . ($x['city'] ? ' · ' . h($x['city']) : '') . '<span class="st-tag ' . $tag . '">' . h($lbl) . '</span>'
      . '<br><small>Code ' . h($c) . ' · ' . h($x['contact']) . ', ' . h($x['email']) . ($x['phone'] ? ', ' . h($x['phone']) : '') . ' · goal ' . h(money($x['goal'])) . (fr_price_c($x) > 0 ? ' · book price ' . h(money(fr_price_c($x) / 100)) . ' (they keep ' . h(money(fr_each($x))) . ')' : ' · 50% split')
      . ' · ' . ($x['start'] ? h($x['start']) . ' to ' . h($x['end']) : 'length: ' . h($x['days'] ? FR_LENGTHS[$x['days']] : 'until ' . $x['end_pick'])) . '</small>'
      . ($x['pay_to'] ? '<br><small>Pay to: ' . h($x['pay_to']) . '</small>' : '') . ($x['about'] ? '<br><small>About: ' . h($x['about']) . '</small>' : '')
      . '<p style="margin:6px 0">' . $T['count'] . ($T['count'] === 1 ? ' sale · ' : ' sales · ') . h(money($T['sum'])) . ' total · their share: <b>' . h(money($T['share'])) . '</b> · paid ' . h(money($T['paid'])) . ' · <b>' . (fr_today() > ($x['end'] ?: '9') || $x['status'] === 'stopped' ? 'owed ' : 'to pay after it ends: ') . h(money($T['owed'])) . '</b></p>';
    if ($T['sales']) $o .= fr_admin_sales($x, $T);   // "See sales" list (Joseph, 2026-12-08)
    if ($x['status'] !== 'pending') $o .= '<p style="margin:4px 0"><small>Share link: <a href="' . h(fr_link($x)) . '" target="_blank">' . h(fr_link($x)) . '</a> · <a href="' . h(fr_org_link($x)) . '" target="_blank">their private page</a></small></p>';
    if ($x['status'] === 'pending') $o .= $f('cr_st_fr') . $hid('code', $c) . $hid('do', 'approve') . '<button class="pill" type="submit">Approve and email them</button></form> '
      . $f('cr_st_fr', ' onsubmit="return confirm(\'Reject this fundraiser and tell them?\')"') . $hid('code', $c) . $hid('do', 'reject') . '<button class="pill danger" type="submit">Reject</button></form>';
    elseif ($x['status'] === 'live' && fr_today() <= $x['end']) $o .= $f('cr_st_fr', ' onsubmit="return confirm(\'Stop this fundraiser now? New sales stop counting.\')"') . $hid('code', $c) . $hid('do', 'stop') . '<button class="pill danger" type="submit">Stop now</button></form>';
    if ($x['status'] !== 'pending' && $x['status'] !== 'rejected') $o .= ' ' . $f('cr_st_fr') . $hid('code', $c) . $hid('do', 'pay') . '<input name="amount" inputmode="decimal" placeholder="Amount paid" style="width:120px"> ' . '<select name="note" aria-label="Paid by" style="width:auto">' . implode('', array_map(fn($m) => '<option' . ($m === (str_starts_with((string)$x['pay_to'], 'Apple Pay') ? 'Apple Pay' : 'Zelle') ? ' selected' : '') . '>' . $m . '</option>', ['Apple Pay', 'Zelle'])) . '</select>' . ' <button class="pill" type="submit">Record payment</button></form>';
    $o .= '</div></div>';
  }
  return $o . '</section>';
}
function fr_admin_post(): array {
  $c = fr_code_ok((string)($_POST['code'] ?? '')); $do = (string)($_POST['do'] ?? ''); $x = $c !== '' ? fr_get($c) : null;
  if (!$x) return ['Fundraiser not found.', 'store', ''];
  if ($do === 'approve' && $x['status'] === 'pending') {
    $start = fr_today(); $end = $x['days'] ? date('Y-m-d', strtotime("$start +{$x['days']} days")) : $x['end_pick'];
    if ($end < $start) $end = date('Y-m-d', strtotime("$start +28 days"));
    $end = min($end, date('Y-m-d', strtotime("$start +" . FR_MAX_DAYS . ' days')));
    store_update('fundraisers', function (&$d) use ($c, $start, $end) { $d['list'][$c]['status'] = 'live'; $d['list'][$c]['start'] = $start; $d['list'][$c]['end'] = $end; $d['list'][$c]['approved'] = date('c'); $d['list'][$c]['log'][] = ['at' => date('c'), 'what' => 'approved']; });
    $x = fr_get($c);
    $ok = send_mail_text($x['email'], 'Your fundraiser is live: ' . $x['org'], "Hi " . $x['contact'] . ",\n\nGood news: the " . $x['org'] . " coloring book fundraiser is approved and running now, until " . fr_end_text($x) . ".\n\n"
      . "YOUR SHARE LINK (send this to families and supporters):\n" . fr_link($x) . "\n\n" . (fr_price_c($x) > 0 ? "Books and posters bought through that link are " . money(fr_price_c($x) / 100) . " each, and " . money(fr_each($x)) . " of every one goes to " . $x['org'] : "50% of every purchase made through that link goes to " . $x['org']) . ".\n\n"
      . "YOUR PRIVATE PAGE (sales, your profit, a ready-to-send message for parents, and the end date):\n" . fr_org_link($x) . "\nKeep this one to yourself.\n\n"
      . "We send your group its share after the fundraiser ends. Questions? Just reply to this email.\n\nApp Planet USA\n");
    return ['Approved: runs ' . $start . ' to ' . $end . '. ' . ($ok ? 'They were emailed their links.' : 'The email could not be sent; send them ' . fr_org_link($x)), 'store', ''];
  }
  if ($do === 'reject' && $x['status'] === 'pending') {
    store_update('fundraisers', function (&$d) use ($c) { $d['list'][$c]['status'] = 'rejected'; $d['list'][$c]['log'][] = ['at' => date('c'), 'what' => 'rejected']; });
    @send_mail_text($x['email'], 'About your fundraiser sign-up: ' . $x['org'], "Hi " . $x['contact'] . ",\n\nThank you for signing up " . $x['org'] . ". Unfortunately we aren't able to run this fundraiser. If you have questions, just reply to this email.\n\nApp Planet USA\n");
    return ['Rejected; they were told.', 'store', ''];
  }
  if ($do === 'stop' && $x['status'] === 'live') {
    store_update('fundraisers', function (&$d) use ($c) { $d['list'][$c]['status'] = 'stopped'; $d['list'][$c]['log'][] = ['at' => date('c'), 'what' => 'stopped by admin']; });
    return ['Stopped. New sales no longer count toward it.', 'store', ''];
  }
  if ($do === 'pay') {
    $amt = round((float)preg_replace('/[^0-9.]/', '', (string)($_POST['amount'] ?? '')), 2); if ($amt <= 0) return ['Enter the amount you paid.', 'store', ''];
    store_update('fundraisers', function (&$d) use ($c, $amt) { $d['list'][$c]['payouts'][] = ['at' => date('c'), 'amount' => $amt, 'note' => in_array($_POST['note'] ?? '', ['Apple Pay', 'Zelle'], true) ? $_POST['note'] : 'Zelle']; });
    return ['Recorded a payment of ' . money($amt) . ' to ' . $x['org'] . '.', 'store', ''];
  }
  return ['Nothing changed.', 'store', ''];
}

// ------------------------------------------------------------------ contact form on the stores (Joseph, 2026-12-03)
const FR_TOPICS = ['order' => 'An order or download', 'pers' => 'A personalized book', 'fund' => 'Fundraisers', 'other' => 'Something else'];
function st_contact_html(string $cid): string {
  $sent = ($_GET['sent'] ?? '') === '1';
  return '<section class="cta" id="contact" style="text-align:left"><h2 style="text-align:center">Questions? Ask us</h2>'
    . ($sent ? '<p class="msg" style="text-align:center">Thanks! We got your message and will reply by email, usually within one business day.</p>' : '')
    . (($_GET['sent'] ?? '') === '0' ? '<p class="msg bad" style="text-align:center">Please fill in your name, a valid email and your question, then try again.</p>' : '')
    . '<form class="f" method="post" action="/portal/store-contact.php"><input type="hidden" name="c" value="' . h($cid) . '">'
    . '<label>Your name<input name="name" maxlength="80" required></label><label>Your email<input type="email" name="email" maxlength="120" required></label>'
    . '<label>About<select name="topic">' . implode('', array_map(fn($k, $v) => '<option value="' . $k . '">' . h($v) . '</option>', array_keys(FR_TOPICS), FR_TOPICS)) . '</select></label>'
    . '<label>Your question<textarea name="msg" maxlength="2000" rows="4" required></textarea></label><input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">'
    . '<button class="btn" type="submit" style="margin-top:14px">Send</button><p class="small">Looking for something you bought? Your orders are always in <a href="/portal/my-orders.php?c=' . h($cid) . '">My orders</a>.</p></form></section>';
}

/** Admin: every sale for one fundraiser, newest first. Payments are matched to the oldest sales first, so each sale is "Paid",
 *  "Owed" (the fundraiser has ended or was stopped: pay the group) or "Running" (paid after it ends). */
function fr_admin_sales(array $x, array $T): string {
  $ended = fr_today() > ($x['end'] ?: '9') || $x['status'] === 'stopped'; $left = $T['paid']; $st = [];
  foreach (array_reverse($T['sales']) as $s) { $v = fr_sale_amt($s);
    if ($left + 0.005 >= $v) { $left -= $v; $st[$s['id']] = ['Paid', 'live']; }
    else { $left = 0; $st[$s['id']] = $ended ? ['Owed', 'pending'] : ['Running', '']; } }
  $o = '<details style="margin:8px 0"><summary style="cursor:pointer;font-weight:700">See ' . ($T['count'] === 1 ? '1 sale' : $T['count'] . ' sales') . '</summary>'
    . '<div style="overflow-x:auto"><table class="split" style="width:100%;margin-top:8px;font-size:13.5px"><thead><tr><th>Date</th><th>Store</th><th>Item</th><th>Buyer</th><th>Sale</th><th>Their share</th><th>Status</th></tr></thead><tbody>';
  foreach ($T['sales'] as $s) { $c = cs_creator((string)$s['creator']); [$lbl, $cls] = $st[$s['id']] ?? ['', ''];
    $o .= '<tr><td>' . h(date('M j, g:i a', strtotime($s['date']))) . '</td><td>' . h($c['name'] ?? $s['creator']) . '</td><td>' . h($s['product']) . '</td><td>' . h($s['email'] ?? '') . '</td>'
      . '<td>' . h(money($s['amount'])) . '</td><td>' . h(money(fr_sale_amt($s))) . '</td><td><span class="st-tag ' . $cls . '" style="margin:0">' . h($lbl) . '</span></td></tr>'; }
  return $o . '</tbody></table></div></details>';
}
