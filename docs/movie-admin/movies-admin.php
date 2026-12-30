<?php
// Admin → Movies (Joseph 2026-12-19: "add the tab in the admin for movies and add the same site tracking as I did for home tours").
// Read-only view of the Emma and Bailey movie orders at doglovers.space/movie (separate site, same hosting account): movies waiting
// for approval (with the review link), every order, sales and the site tracker. Data is read from the movie site's data folder;
// nothing here writes to it. Approve / redo stays on the movie review page (same buttons as the alert email).
const MVA_DATA = '/home1/thrypjmy/movie-orders';
const MVA_SITE = 'https://doglovers.space/movie';
const MVA_PRICE = 39.99;   // used when a paid note has no amount
const MVA_ADV = ['berry-woods' => 'The Berry Woods Adventure', 'dinosaur' => 'The Lost Baby Dinosaur', 'superhero' => 'The Super Hero Adventure', 'christmas' => 'Christmas in Berry Woods', 'birthday' => "Bailey's Big Birthday Party"];
const MVA_STATUS = ['new' => 'Making preview', 'preview_ready' => 'Preview sent', 'paid' => 'Paid', 'in_production' => 'Being made', 'awaiting_approval' => 'Waiting for you',
  'redo_requested' => 'Redo asked', 'delivered' => 'Delivered', 'cancelled' => 'Cancelled'];
const MVA_TEV = ['view' => 'Page views', 'clip' => 'Sample clip plays', 'card' => 'Adventure picked', 'begin' => 'Started the order form',
  'start' => 'Free preview requested', 'preview' => 'Preview page views', 'buy' => 'Buy button clicks'];
const MVA_SOURCES = ['google' => 'Google', 'bing' => 'Bing', 'yahoo' => 'Yahoo', 'duckduckgo' => 'DuckDuckGo', 'facebook' => 'Facebook', 'instagram' => 'Instagram',
  'tiktok' => 'TikTok', 'youtube' => 'YouTube', 'x' => 'X', 'linkedin' => 'LinkedIn', 'pinterest' => 'Pinterest', 'snapchat' => 'Snapchat', 'reddit' => 'Reddit', 'email' => 'Email', 'direct' => 'Direct / typed in'];

function mva_dir(): string { return rtrim(getenv('MOVIE_DATA') ?: MVA_DATA, '/'); }
/** Every order, newest first. */
function mva_orders(): array {
  $o = [];
  foreach ((glob(mva_dir() . '/orders/*/order.json') ?: []) as $f) { $j = json_decode((string)@file_get_contents($f), true); if (is_array($j) && !empty($j['key'])) $o[] = $j; }
  usort($o, fn($a, $b) => strcmp($b['created'] ?? '', $a['created'] ?? ''));
  return $o;
}
/** Badge on the tab: movies waiting for Joseph's approval. */
function mva_waiting(): int { return count(array_filter(mva_orders(), fn($x) => ($x['status'] ?? '') === 'awaiting_approval')); }
/** The payment of an order: [time, amount, note] from its first "paid" history entry, or null. Amount comes from "$12.34" in the note. */
function mva_paid(array $x): ?array {
  foreach (($x['history'] ?? []) as $h) if (($h['status'] ?? '') === 'paid') {
    $n = (string)($h['note'] ?? '');
    $amt = preg_match('/\$\s*([0-9]+(?:\.[0-9]{1,2})?)/', $n, $m) ? (float)$m[1] : (preg_match('/test/i', $n) ? 0.0 : MVA_PRICE);   // a test code (e.g. MOVIETEST100) = free
    return [$h['at'], $amt, $n];
  }
  return null;
}
function mva_et(string $iso, string $fmt = 'M j, g:i A'): string { $t = strtotime($iso); if (!$t) return ''; $d = new DateTime('@' . $t); $d->setTimezone(new DateTimeZone('America/New_York')); return $d->format($fmt) . ($fmt === 'M j, g:i A' ? ' ET' : ''); }

function mva_tracker_html(array $orders): string {
  $days = in_array((int)($_GET['days'] ?? 30), [7, 30, 90], true) ? (int)($_GET['days'] ?? 30) : 30;
  $dir = mva_dir() . '/stats'; $vis = 0; $ev = []; $src = []; $daily = [];
  $from = gmdate('Y-m-d', strtotime('-' . ($days - 1) . ' days'));
  for ($t = strtotime($from); $t <= time(); $t += 86400) { $day = gmdate('Y-m-d', $t); $j = json_decode((string)@file_get_contents("$dir/$day.json"), true) ?: [];
    $u = count($j['u'] ?? []); $vis += $u; $daily[$day] = $u;
    foreach (($j['e'] ?? []) as $k => $n) $ev[$k] = ($ev[$k] ?? 0) + $n; foreach (($j['src'] ?? []) as $k => $n) $src[$k] = ($src[$k] ?? 0) + $n; }
  $since = strtotime($from . ' 00:00:00 UTC'); $prev = 0; $paid = 0;
  foreach ($orders as $x) { if (strtotime($x['created'] ?? '') >= $since) $prev++; $p = mva_paid($x); if ($p && $p[1] > 0 && strtotime($p[0]) >= $since) $paid++; }
  $n = fn($v) => number_format((float)$v); $box = fn($v, $l) => '<div class="lv-st"><b>' . $v . '</b><span>' . $l . '</span></div>';
  $o = '<section class="q" id="tracker"><h3>Site tracker <small>· last ' . $days . ' days · ' . implode(' ', array_map(fn($d) => $d === $days ? "<b>$d</b>" : '<a href="admin.php?tab=movies&days=' . $d . '#tracker">' . $d . '</a>', [7, 30, 90])) . ' days</small></h3>'
    . '<p class="hint">Visitors to the movie site, counted once a day with no cookies (same as the Home Tours tracker). Previews and paid movies are real orders from the list below.</p><div class="lv-sts">'
    . $box($n($vis), 'Visitors');
  foreach (MVA_TEV as $k => $l) $o .= $box($n($ev[$k] ?? 0), h($l));
  $o .= $box($n($prev), 'Free previews made') . $box($n($paid), 'Paid movies') . $box($vis ? round(100 * $paid / $vis, 1) : 0, 'Sales per 100 visitors') . '</div>';
  $mx = max(1, max($daily ?: [0]));
  $o .= '<p class="hint" style="margin-top:14px"><b>Visitors per day</b></p><div style="display:flex;align-items:flex-end;gap:2px;height:70px">';
  foreach ($daily as $day => $v) $o .= '<div title="' . h(date('M j', strtotime($day)) . ': ' . $v . ' visitors') . '" style="flex:1;min-width:2px;background:#31C971;border-radius:2px 2px 0 0;height:' . max(2, round(66 * $v / $mx)) . 'px;opacity:' . ($v ? 1 : .25) . '"></div>';
  $o .= '</div>';
  arsort($src);
  if ($src) $o .= '<p class="hint" style="margin-top:14px"><b>Where visitors came from:</b> ' . implode(' · ', array_map(fn($k, $v) => h(strpos($k, 'site:') === 0 ? substr($k, 5) : (MVA_SOURCES[$k] ?? ucfirst($k))) . ' ' . $v, array_keys(array_slice($src, 0, 10, true)), array_slice($src, 0, 10, true))) . '</p>';
  return $o . '</section>';
}

function mva_admin_view(): void {
  $o = mva_orders();
  echo '<h1>Personalized <span>Movies</span></h1><p class="hint">Emma and Bailey movies sold at <a href="' . h(MVA_SITE . '/') . '" target="_blank" rel="noopener">doglovers.space/movie</a>. '
    . 'Approve or send back a movie on its review page (same buttons as the "Approve movie" email).</p>';
  // Waiting for approval
  $rev = array_filter($o, fn($x) => ($x['status'] ?? '') === 'awaiting_approval');
  echo '<section class="q" id="approve"><h3>Waiting for your approval' . ($rev ? ' (' . count($rev) . ')' : '') . '</h3>';
  if (!$rev) echo '<p class="hint">Nothing waiting. When a movie is finished you get an email, and it shows here too.</p>';
  else foreach ($rev as $x) echo '<p><b>' . h($x['child']['name'] ?? '') . '</b> · ' . h(MVA_ADV[$x['adventure'] ?? ''] ?? ($x['adventure'] ?? '')) . ' · ' . h(ucfirst($x['style'] ?? 'cartoon'))
    . ' <a class="pill" href="' . h(MVA_SITE . '/review.php?k=' . rawurlencode($x['key']) . '&t=' . rawurlencode($x['review_token'] ?? '')) . '" target="_blank" rel="noopener">Review, approve or redo →</a></p>';
  echo '</section>';
  // Sales
  $sl = []; $free = 0;
  foreach ($o as $x) { $p = mva_paid($x); if (!$p) continue; if ($p[1] <= 0) { $free++; continue; }
    $sl[] = ['at' => $p[0], 'amt' => $p[1], 'who' => $x['child']['name'] ?? '', 'what' => (MVA_ADV[$x['adventure'] ?? ''] ?? '') . ' · ' . ucfirst($x['style'] ?? 'cartoon'), 'note' => $p[2]]; }
  usort($sl, fn($a, $b) => strcmp($b['at'], $a['at']));
  $sum = fn($from) => array_sum(array_map(fn($z) => $z['amt'], array_filter($sl, fn($z) => strtotime($z['at']) >= $from)));
  $tz = new DateTimeZone('America/New_York'); $d0 = (new DateTime('today', $tz))->getTimestamp(); $m0 = (new DateTime('first day of this month 00:00', $tz))->getTimestamp();
  $box = fn($n, $l) => '<div class="lv-st"><b>' . $n . '</b><span>' . $l . '</span></div>';
  echo '<section class="q" id="sales"><h3>Sales</h3><div class="lv-sts">' . $box(h(money($sum($d0))), 'Today') . $box(h(money($sum(time() - 7 * 86400))), 'Last 7 days')
    . $box(h(money($sum($m0))), 'This month') . $box(h(money($sum(0))), 'All time') . $box(count($sl), 'Movies sold') . $box($free, 'Free / test movies')
    . $box(count($o), 'Free previews made') . '</div>';
  if (!$sl) echo '<p class="hint">No paid movies yet. A movie counts as sold when it is marked paid (the Shopify order number and amount go in its note).</p>';
  else { echo '<table class="lv-t"><tr><th>Date</th><th>Child</th><th>Movie</th><th>Amount</th></tr>';
    foreach (array_slice($sl, 0, 15) as $z) echo '<tr><td>' . h(mva_et($z['at'], 'M j')) . '</td><td>' . h($z['who']) . '</td><td>' . h($z['what']) . '<br><small>' . h($z['note']) . '</small></td><td><b>' . h(money($z['amt'])) . '</b></td></tr>';
    echo '</table>'; }
  echo '</section>';
  echo mva_tracker_html($o);
  // All orders
  echo '<section class="q" id="orders"><h3>All orders (' . count($o) . ')</h3>';
  if (!$o) echo '<p class="hint">No orders yet.</p>';
  else { echo '<table class="lv-t"><tr><th>Started</th><th>Child</th><th>Movie</th><th>Status</th><th>Customer</th><th></th></tr>';
    foreach (array_slice($o, 0, 100) as $x) { $p = mva_paid($x);
      echo '<tr><td>' . h(mva_et($x['created'] ?? '')) . '</td><td><b>' . h($x['child']['name'] ?? '') . '</b><br><small>' . h(($x['occasion'] ?? '') . ' · ' . ($x['relationship'] ?? '')) . '</small></td>'
        . '<td>' . h(MVA_ADV[$x['adventure'] ?? ''] ?? ($x['adventure'] ?? '')) . '<br><small>' . h(ucfirst($x['style'] ?? 'cartoon')) . '</small></td>'
        . '<td>' . h(MVA_STATUS[$x['status'] ?? ''] ?? ($x['status'] ?? '')) . ($p ? '<br><small>' . h($p[1] > 0 ? money($p[1]) . ' paid' : 'Free / test') . '</small>' : '') . '</td>'
        . '<td><small>' . h($x['email'] ?? '') . '</small></td>'
        . '<td><a href="' . h(!empty($x['review_token']) ? MVA_SITE . '/review.php?k=' . rawurlencode($x['key']) . '&t=' . rawurlencode($x['review_token']) : MVA_SITE . '/p.php?k=' . rawurlencode($x['key'])) . '" target="_blank" rel="noopener">Open</a></td></tr>'; }
    echo '</table>'; }
  echo '</section>';
  echo '<style>.lv-sts{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:10px;margin:8px 0 14px}.lv-st{border:1px solid #e5e0d6;border-radius:12px;padding:12px;background:#fbf9f5}'
    . '.lv-st b{display:block;font-size:22px}.lv-st span{font-size:12.5px;color:#777}#tracker .lv-st b,#sales .lv-st b{color:#15803d;font-weight:800}#tracker .lv-st span,#sales .lv-st span{color:#15803d;font-weight:800}#tracker .hint b{color:#15803d}'
    . '.lv-t{width:100%;border-collapse:collapse;font-size:14px}.lv-t th,.lv-t td{text-align:left;padding:6px 4px;border-bottom:1px solid #eee;vertical-align:top}@media(max-width:600px){.lv-t{font-size:12px}}</style>';
}
