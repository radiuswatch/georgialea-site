<?php
/** Free-book codes (Joseph, 2026-12-13): a code shown only in Emma & Bailey posts makes one book free until a set date.
 *  The claim is recorded like a sale (amount 0, 'free' => code, 'src' => where they came from) and the buyer gets the same
 *  one-time download email. One claim per email per code; claiming again sends a fresh link. Free claims never count as sales. */
require_once __DIR__ . '/creator-store.php';

const CF_CODES = [
  'BAILEYXMAS' => ['creator' => 'doglovers', 'item' => 'doglovers41', 'until' => '2026-12-25 23:59:59 America/New_York'],
];

function cf_code(string $code, string $cid): ?array {
  $code = strtoupper(trim($code)); $x = CF_CODES[$code] ?? null;
  if (!$x || $x['creator'] !== $cid || time() > strtotime($x['until'])) return null;
  return $x + ['code' => $code];
}
function cf_active(string $cid): ?array { foreach (CF_CODES as $k => $x) if ($x['creator'] === $cid && time() <= strtotime($x['until'])) return $x + ['code' => $k]; return cf_month($cid); }

/** Free download of the month (Joseph, 2026-12-27: "pick a new coloring book as our free download of the month and let it
 *  run for 30 days then automatically choose another"). Dog Lovers and Cat Lovers each give away one coloring book for 30 days,
 *  no code needed. When a month ends, the next visit picks another book that hasn't been free yet (all used -> start over).
 *  Only coloring books: no posters, novels, personalized books or Christmas books outside Nov-Dec.
 *  Data: portal-data/free-month.json {creator: {code, item, from, until, used: [item ids], past: [{code, item, from, until}]}} */
const CF_MONTH = ['doglovers', 'catlovers'];
const CF_MONTH_DAYS = 30;
function cf_month_ok(array $it): bool {
  $n = (string)($it['name'] ?? ''); $m = (int)cf_day(time(), 'n');
  if (empty($it['on']) || empty($it['file']) || !empty($it['pers'])) return false;
  if (stripos($n, 'Poster') === 0 || stripos($n, 'Lighthouse Key') !== false || (float)preg_replace('/[^0-9.]/', '', (string)($it['price'] ?? '')) >= 10) return false;   // posters, novels
  if ($m < 11 && preg_match('/christmas|santa|xmas/i', $n)) return false;
  return true;
}
function cf_month_data(): array { return json_decode((string)@file_get_contents(pd_dir() . '/free-month.json'), true) ?: []; }
function cf_month(string $cid): ?array {
  if (!in_array($cid, CF_MONTH, true)) return null;
  $x = cf_month_data()[$cid] ?? null;
  if (!$x || time() > strtotime($x['until']) || !cf_month_ok(st_data()['items'][$x['item']] ?? [])) $x = cf_month_next($cid);
  return $x ? ['creator' => $cid, 'item' => $x['item'], 'until' => $x['until'], 'code' => $x['code'], 'month' => true] : null;
}
function cf_month_next(string $cid): ?array {
  $nov = (int)cf_day(time(), 'n') === 11;   // a Christmas book is only picked in November, so its 30 days end in December
  $items = array_filter(st_data()['items'], fn($it) => ($it['creator'] ?? '') === $cid && cf_month_ok($it) && ($nov || !preg_match('/christmas|santa|xmas/i', (string)($it['name'] ?? ''))));
  if (!$items) return null;
  return store_update('free-month', function (&$d) use ($cid, $items) {
    $x = $d[$cid] ?? ['used' => [], 'past' => []];
    if (!empty($x['item']) && time() <= strtotime($x['until']) && isset($items[$x['item']])) return $x;   // another visitor just picked
    if (!empty($x['code'])) $x['past'][] = ['code' => $x['code'], 'item' => $x['item'], 'from' => $x['from'], 'until' => $x['until']];
    $left = array_diff(array_keys($items), $x['used'] ?? []); if (!$left) { $x['used'] = []; $left = array_keys($items); }
    if (count($left) > 1 && !empty($x['item'])) $left = array_diff($left, [$x['item']]);   // never the same book twice in a row
    $left = array_values($left); $pick = $left[random_int(0, count($left) - 1)];
    $day = cf_day(time());
    $x['code'] = 'MONTH-' . strtoupper($cid) . '-' . str_replace('-', '', $day); $x['item'] = $pick; $x['from'] = date('c');   // code is per store, so visits and claims stay apart
    $x['until'] = (new DateTime($day . ' 23:59:59', new DateTimeZone('America/New_York')))->modify('+' . (CF_MONTH_DAYS - 1) . ' days')->format('Y-m-d H:i:s') . ' America/New_York';
    $x['used'][] = $pick; $d[$cid] = $x; return $x;
  });
}
/** Every offer this creator has had: the fixed codes plus each free-of-the-month period. */
function cf_all(string $cid): array {
  $o = []; foreach (CF_CODES as $k => $c) if ($c['creator'] === $cid) $o[$k] = $c;
  $m = cf_month_data()[$cid] ?? null;
  if ($m) { foreach (($m['past'] ?? []) as $p) $o[$p['code']] = ['creator' => $cid, 'item' => $p['item'], 'until' => $p['until'], 'month' => true];
    $o[$m['code']] = ['creator' => $cid, 'item' => $m['item'], 'until' => $m['until'], 'month' => true]; }
  return $o;
}

/** Record the claim and email the one-time link. Returns [ok, message]. */
function cf_claim(string $cid, array $p): array {
  if (trim((string)($p['website'] ?? '')) !== '') return [false, 'Please try again.'];   // honeypot
  $x = cf_code((string)($p['code'] ?? ''), $cid);
  if (!$x && ($m = cf_month($cid)) && in_array(strtoupper(trim((string)($p['code'] ?? ''))), ['', $m['code']], true)) $x = $m;
  if (!$x) return [false, 'That code wasn\'t found or has ended. Check the spelling and try again.'];
  if (empty($p['adult'])) return [false, 'Please confirm you are a parent, guardian or adult (18+).'];
  $email = norm_email((string)($p['email'] ?? '')); if (!filter_var($email, FILTER_VALIDATE_EMAIL)) return [false, 'Please enter a valid email address.'];
  $c = cs_creator($cid); $it = st_data()['items'][$x['item']] ?? null;
  if (!$c || !$it || ($it['creator'] ?? '') !== $cid || empty($it['file'])) return [false, 'This free book isn\'t available right now. Please try again later.'];
  foreach (cs_sales()['sales'] as $sid => $s) if (($s['free'] ?? '') === $x['code'] && ($s['email'] ?? '') === $email) {
    cs_resend($sid); return [true, 'You already claimed this book, so we just emailed you a fresh download link. Check your inbox (and spam folder).']; }
  $src = preg_replace('/[^a-z0-9_-]/', '', strtolower((string)($p['src'] ?? ''))); $src = substr($src, 0, 20);
  $sid = 'FREE-' . strtoupper(bin2hex(random_bytes(6)));
  $sale = store_update('creator-sales', function (&$d) use ($sid, $cid, $it, $email, $x, $src, $p) {
    $d['sales'] = $d['sales'] ?? [];
    $d['sales'][$sid] = ['id' => $sid, 'ref' => 'CRP-' . $cid . '-' . strtoupper(substr(bin2hex(random_bytes(4)), 0, 8)), 'creator' => $cid, 'product' => $it['name'], 'file' => $it['file'],
      'amount' => 0, 'email' => $email, 'date' => date('c'), 'item' => $it['id'], 'token' => bin2hex(random_bytes(16)),
      'free' => $x['code'], 'src' => $src, 'news' => !empty($p['news']),
      'expires' => time() + CS_LINK_DAYS * 86400, 'downloads' => 0, 'first_dl' => 0, 'dl_who' => '', 'emailed' => false];
    return $d['sales'][$sid];
  });
  $ok = cs_email_link($sale, $c);
  if ($ok) store_update('creator-sales', function (&$d) use ($sid) { $d['sales'][$sid]['emailed'] = true; });
  if ($ok && !empty($x['month'])) return [true, 'Your free book is on its way! Check your inbox (and spam folder) for the download link.'];
  return $ok ? [true, 'Merry Christmas! Your free book is on its way. Check your inbox (and spam folder) for the download link.']
             : [false, 'We saved your claim but the email didn\'t send. Please reply to any of our emails or try again in a few minutes.'];
}

/** Free page visits (Joseph, 2026-12-13: "track the free book data on the dashboard card"). Same privacy as the store tracker:
 *  no cookies, a visitor = a daily hash. Data: portal-data/free-stats.json {code: {v, days: {day: {hash: 1}}, src: {source: n}}} */
/** Day and date labels in US Eastern time (the offer ends 11:59 PM ET). */
function cf_day(int $t, string $f = 'Y-m-d'): string { return (new DateTime('@' . $t))->setTimezone(new DateTimeZone('America/New_York'))->format($f); }
function cf_stats_file(): string { return pd_dir() . '/free-stats.json'; }
function cf_visit(string $code, string $src): void {
  require_once __DIR__ . '/traffic.php';
  $ua = substr((string)($_SERVER['HTTP_USER_AGENT'] ?? ''), 0, 400); if ($ua === '' || tr_is_bot($ua)) return;
  $day = cf_day(time()); $who = substr(hash('sha256', $day . '|' . ($_SERVER['REMOTE_ADDR'] ?? '') . '|' . $ua . '|' . tr_salt(st_stats_dir())), 0, 16);
  $h = @fopen(cf_stats_file(), 'c+'); if (!$h) return; flock($h, LOCK_EX);
  $j = json_decode(stream_get_contents($h) ?: '{}', true); if (!is_array($j)) $j = [];
  $x = &$j[$code]; $x['v'] = ($x['v'] ?? 0) + 1;
  if (empty($x['days'][$day][$who]) && count($x['days'][$day] ?? []) < 50000) { $x['days'][$day][$who] = 1; $s = $src !== '' ? $src : 'direct'; $x['src'][$s] = ($x['src'][$s] ?? 0) + 1; }
  unset($x); ftruncate($h, 0); rewind($h); fwrite($h, json_encode($j, JSON_UNESCAPED_SLASHES)); fflush($h); flock($h, LOCK_UN); fclose($h);
}
/** Per code for this creator: visitors, page views, claims, downloaded, news opt-ins, sources. The test claim (src "test") is left out. */
function cf_report(string $cid): array {
  $j = json_decode((string)@file_get_contents(cf_stats_file()), true) ?: []; $o = [];
  foreach (cf_all($cid) as $k => $c) {
    $v = $j[$k] ?? []; $o[$k] = ['until' => $c['until'], 'views' => (int)($v['v'] ?? 0), 'visitors' => array_sum(array_map('count', $v['days'] ?? [])),
      'vsrc' => $v['src'] ?? [], 'claims' => 0, 'dl' => 0, 'news' => 0, 'csrc' => []]; }
  foreach (cs_sales()['sales'] as $x) { $k = $x['free'] ?? ''; if ($k === '' || !isset($o[$k]) || ($x['src'] ?? '') === 'test') continue;
    $o[$k]['claims']++; $o[$k]['dl'] += cs_downloaded($x) ? 1 : 0; $o[$k]['news'] += empty($x['news']) ? 0 : 1;
    $s = ($x['src'] ?? '') ?: 'direct'; $o[$k]['csrc'][$s] = ($o[$k]['csrc'][$s] ?? 0) + 1; }
  return $o;
}

/** Admin page behind the free-book tile (Joseph, 2026-12-13: "I want to see traffic when I tap free book button on card"). */
function cf_admin_view(): void {
  require_once __DIR__ . '/traffic.php'; $j = json_decode((string)@file_get_contents(cf_stats_file()), true) ?: []; $n = fn($v) => number_format((float)$v);
  $lab = fn($k) => $k === 'store' ? 'Store checkout box' : ($k === 'links' ? 'Link page button' : ($k === 'direct' ? 'Direct / TikTok / Instagram bio' : (TR_SOURCES[$k] ?? ($k === 'yt' ? 'YouTube' : ($k === 'fb' ? 'Facebook' : ucfirst($k))))));
  $o = '';
  $all = []; foreach (CF_MONTH as $m) $all += cf_all($m); $all = CF_CODES + $all;
  foreach ($all as $code => $c) {
    $v = $j[$code] ?? []; $days = []; $byS = [];
    foreach (($v['days'] ?? []) as $d => $u) $days[$d]['v'] = count($u);
    foreach (($v['src'] ?? []) as $k => $x) $byS[$k]['v'] = $x;
    $cl = 0; $dl = 0; $nw = 0;
    foreach (cs_sales()['sales'] as $x) { if (($x['free'] ?? '') !== $code || ($x['src'] ?? '') === 'test') continue;
      $cl++; $dl += cs_downloaded($x) ? 1 : 0; $nw += empty($x['news']) ? 0 : 1;
      $d = cf_day(strtotime((string)$x['date'])); $days[$d]['c'] = ($days[$d]['c'] ?? 0) + 1;
      $k = ($x['src'] ?? '') ?: 'direct'; $byS[$k]['c'] = ($byS[$k]['c'] ?? 0) + 1; }
    $vis = array_sum(array_map(fn($x) => $x['v'] ?? 0, $days)); $it = st_data()['items'][$c['item']] ?? [];
    $o .= '<section class="q"><h3>🎁 Free book: ' . h($it['name'] ?? $c['item']) . ' <small>· code ' . h($code) . ' · ' . (time() > strtotime($c['until']) ? 'ended ' : 'free until ') . h(cf_day(strtotime($c['until']), 'M j')) . ' · <a href="/' . h($c['creator']) . '/free/" target="_blank">open the page</a></small></h3>'
      . '<p class="hint">Visitors to the free page are counted once a day, with no cookies (same as the store tracker). Claims are parents who entered the code and email; downloaded = they opened the emailed link. Your test claim is left out.</p>'
      . '<div class="stats pstats cr-stats">'
      . '<div class="stat"><span>Visitors</span><b>' . $n($vis) . '</b><small style="display:block;opacity:.75;font-size:12px">' . $n($v['v'] ?? 0) . ' page views</small></div>'
      . '<div class="stat"><span>Claims</span><b>' . $n($cl) . '</b><small style="display:block;opacity:.75;font-size:12px">' . ($vis ? number_format(100 * $cl / $vis, 1) . ' per 100 visitors' : '—') . '</small></div>'
      . '<div class="stat"><span>Downloaded</span><b>' . $n($dl) . '</b><small style="display:block;opacity:.75;font-size:12px">' . ($cl ? round(100 * $dl / $cl) . '% of claims' : '—') . '</small></div>'
      . '<div class="stat"><span>Want news</span><b>' . $n($nw) . '</b><small style="display:block;opacity:.75;font-size:12px">parents on your list</small></div></div>';
    $o .= '<p style="margin:10px 0 0"><a class="pill" href="free-list.php?code=' . rawurlencode($code) . '">⬇️ Download news list (CSV) · ' . $n($nw) . ' parent' . ($nw === 1 ? '' : 's') . '</a></p>'
      . '<p class="hint">Only parents who ticked "Send me news". Upload it to your email service (Mailchimp, Kit, MailerLite); every marketing email needs an unsubscribe link and your mailing address.</p>';
    arsort($byS);
    $o .= '<p class="hint" style="margin-top:14px"><b>Where they came from</b></p><div style="overflow-x:auto"><table class="split salestbl"><thead><tr><th>Source</th><th>Visitors</th><th>Claims</th></tr></thead><tbody>';
    if (!$byS) $o .= '<tr><td colspan="3" class="muted">No visits yet. The ad posts tonight.</td></tr>';
    uasort($byS, fn($a, $b) => (($b['v'] ?? 0) + ($b['c'] ?? 0)) <=> (($a['v'] ?? 0) + ($a['c'] ?? 0)));
    foreach ($byS as $k => $x) $o .= '<tr><td>' . h($lab($k)) . '</td><td>' . $n($x['v'] ?? 0) . '</td><td>' . $n($x['c'] ?? 0) . '</td></tr>';
    $o .= '</tbody></table></div>';
    $from = $days ? min(array_keys($days)) : cf_day(time()); $to = min(cf_day(time()), cf_day(strtotime($c['until'])));
    $o .= '<p class="hint" style="margin-top:14px"><b>Day by day</b></p><div style="overflow-x:auto"><table class="split salestbl"><thead><tr><th>Day</th><th>Visitors</th><th>Claims</th></tr></thead><tbody>';
    for ($t = strtotime($to . ' 12:00 UTC'); $t >= strtotime($from . ' 12:00 UTC'); $t -= 86400) { $d = gmdate('Y-m-d', $t); $o .= '<tr><td>' . h(gmdate('D M j', $t)) . '</td><td>' . $n($days[$d]['v'] ?? 0) . '</td><td>' . $n($days[$d]['c'] ?? 0) . '</td></tr>'; }
    $o .= '</tbody></table></div></section>';
  }
  echo $o ?: '<p class="hint">No free-book codes yet.</p>';
}

/** /<creator>/free/ : the claim page. */
function cf_page(string $cid): void {
  $c = cs_creator($cid); $L = CS_PAGES[$cid] ?? null; if (!$c || !$L) { http_response_code(404); echo 'Not found'; return; }
  $act = cf_active($cid); $it = $act ? (st_data()['items'][$act['item']] ?? null) : null;
  $msg = ''; $good = false;
  if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') { require_once __DIR__ . '/ratelimit.php'; form_rate_guard('free-claim', 8); [$good, $msg] = cf_claim($cid, $_POST); }
  $url = CS_SITE . "/$cid/free/"; $src = (string)($_GET['src'] ?? $_POST['src'] ?? '');
  if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST' && $act) cf_visit($act['code'], substr(preg_replace('/[^a-z0-9_-]/', '', strtolower($src)), 0, 20));
  st_head(($it ? 'Free: ' . $it['name'] : 'Free coloring book') . ' | ' . $c['name'],
    $it ? (!empty($act['month']) ? 'This month\'s free coloring book: ' . $it['name'] . '. Enter your email for the printable PDF. A new free book every month.' : 'Parents: claim ' . $it['name'] . ' free with the code from our Emma & Bailey posts. A printable PDF you can print at home.') : 'Free coloring book codes from ' . $c['name'] . '.',
    $url, $L['accent'], $L['bg'], $it ? CS_SITE . st_img_url('i', $it['id']) : '', cs_wall($cid));
  if (!$act || !$it) { echo '<header class="top"><h1>This free offer has ended</h1><p class="lead">Thank you for being part of the Emma &amp; Bailey family! Our books are in the store.</p></header><p style="text-align:center"><a class="btn" href="/' . h($cid) . '/store/" style="max-width:320px;margin:0 auto">Visit the store</a></p>'; st_foot(); return; }
  $until = date('F j', strtotime($act['until'])); $mo = !empty($act['month']);
  echo '<header class="top"><p class="ai">🎁 ' . ($mo ? 'Free download of the month · until ' : 'Free until ') . h($until) . '</p><h1>' . h($it['name']) . ', free!</h1>'
    . ($mo ? '<p class="lead">This month\'s free coloring book. Enter your email and we\'ll send you the printable PDF. A new free book every month!</p></header>'
           : '<p class="lead">A gift from Emma &amp; Bailey. Enter the code from our posts and your email, and we\'ll send you the printable PDF.</p></header>')
    . '<div style="text-align:center;margin:10px 0 18px"><img src="' . h(st_img_url('i', $it['id'])) . '" alt="' . h($it['name']) . ' cover" style="width:220px;max-width:70%;border-radius:14px;box-shadow:0 10px 40px #0006"></div>';
  if ($good) { echo '<p class="msg" style="max-width:520px;margin:0 auto 16px;text-align:center">' . h($msg) . '</p><p style="text-align:center"><a class="btn" href="/' . h($cid) . '/store/" style="max-width:320px;margin:0 auto">See more books</a></p>'; st_foot(); return; }
  echo '<form class="f" method="post">' . ($msg ? '<p class="msg bad">' . h($msg) . '</p>' : '')
    . ($mo ? '<input type="hidden" name="code" value="' . h($act['code']) . '">' : '<label>Code<input name="code" maxlength="20" required autocapitalize="characters" value="' . h($_POST['code'] ?? $_GET['code'] ?? '') . '" placeholder="Code from our post"></label>')
    . '<label>Your email<input type="email" name="email" maxlength="120" required value="' . h($_POST['email'] ?? '') . '"></label>'
    . '<input type="hidden" name="src" value="' . h(substr(preg_replace('/[^a-z0-9_-]/i', '', $src), 0, 20)) . '">'
    . '<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">'
    . '<label class="ck"><input type="checkbox" name="adult" value="1" required><span>I am a parent, guardian or adult (18+).</span></label>'
    . '<label class="ck"><input type="checkbox" name="news" value="1"><span>' . ($mo ? 'Email me about new books and next month\'s free book' : 'Email me about new Emma &amp; Bailey books and episodes') . ' (optional, unsubscribe anytime).</span></label>'
    . '<button class="btn" type="submit" style="margin-top:16px">Send my free book</button>'
    . '<p class="small">One free copy per email. Downloadable PDF only: nothing is printed or shipped. ' . h($c['name']) . ' is an AI-generated digital creator from App Planet USA.</p></form>';
  st_foot();
}
