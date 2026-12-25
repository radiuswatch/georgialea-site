<?php
// Admin → Studio (Joseph 2026-12-20: "I need to see this in my app planet admin area").
// Read-only view of Spark Studios (appplanetusa.com/studio/): status, money in, AI cost, accounts, creations and credit history.
// Data is read from the studio's private folder; nothing here writes to it. Keys, limits and giving credits stay on the
// studio's own admin page (button at the top), which keeps the keys in one place.
const SSA_DATA = '/home1/thrypjmy/studio-data';
const SSA_SITE = 'https://appplanetusa.com/studio';
// Fresh start (Joseph, 2026-12-21: "Zero out the totals start fresh"): the Site visitors, Money and Activity totals only count
// from this moment. Nothing is deleted: the lists below and the Balances (real money held) still show everything. To bring the
// old totals back, set this to ''.
const SSA_FRESH = '2026-12-21T12:32:31Z';
function ssa_fresh(): int { return SSA_FRESH === '' ? 0 : (int)strtotime(SSA_FRESH); }

function ssa_dir(): string { return rtrim(getenv('STUDIO_DATA') ?: SSA_DATA, '/'); }
function ssa_json(string $f, $d = []) { $j = json_decode((string)@file_get_contents(ssa_dir() . '/' . $f), true); return is_array($j) ? $j : $d; }
function ssa_all(string $sub): array {
  $o = [];
  foreach ((glob(ssa_dir() . "/$sub/*.json") ?: []) as $f) { $j = json_decode((string)@file_get_contents($f), true); if (is_array($j)) $o[] = $j; }
  usort($o, fn($a, $b) => strcmp($b['created'] ?? '', $a['created'] ?? ''));
  return $o;
}
function ssa_ledger(): array {
  $f = ssa_dir() . '/ledger.jsonl';
  return is_file($f) ? array_values(array_filter(array_map(fn($l) => json_decode($l, true), file($f, FILE_IGNORE_NEW_LINES) ?: []))) : [];
}
/** Badge on the tab: creations that failed today (each was refunded automatically). */
function ssa_failed_today(): int {
  $d = gmdate('Y-m-d');
  return count(array_filter(ssa_all('jobs'), fn($j) => ($j['status'] ?? '') === 'failed' && strpos($j['created'] ?? '', $d) === 0));
}
function ssa_et(string $iso, string $fmt = 'M j, g:i A'): string { $t = strtotime($iso); if (!$t) return ''; $d = new DateTime('@' . $t); $d->setTimezone(new DateTimeZone('America/New_York')); return $d->format($fmt); }

/** Site visitors card (Joseph, 2026-12-21). Visitors come from the studio's cookie-free counter (studio/track.php, stats/<day>.json);
 *  sign-ups, creations and paid top-ups are counted from the studio's own records for the same days. */
// Claude & ChatGPT plugin card (Joseph, 2026-12-25: "add the tracking for new downloads and installs in the admin").
// Installs = AI apps that added the Spark Studios connector (each app registers itself, studio-data/oauth/client-*.json);
// connected = accounts that signed in from an app (users' 'apps'); plugin page = studio/track.php events on claude.html
// ('plug' in stats/<day>.json); GitHub = public counts for the plugin's repository, set SSA_PLUGIN_REPO once it exists.
const SSA_PLUGIN_REPO = 'radiuswatch/spark-studios-claude';
// Fresh start for this card (Joseph, 2026-12-25: "Can you zero the counts out"): only what happens after this moment counts.
// Nothing is deleted. SSA_PLUGIN_BASE = the plugin page counts already on that day (our own tests), taken off that day.
const SSA_PLUGIN_FRESH = '2026-12-25T18:58:39Z';
const SSA_PLUGIN_BASE = ['day' => '2026-12-25', 'v' => 2, 'u' => 2, 'copy' => 0, 'src' => ['claude' => 2]];   // e.g. 'owner/spark-studios-claude'
function ssa_github(string $repo): ?array {
  if ($repo === '') return null;
  $cf = sys_get_temp_dir() . '/ssa-gh-' . md5($repo) . '.json'; $c = json_decode((string)@file_get_contents($cf), true);
  if (is_array($c) && time() - ($c['t'] ?? 0) < 6 * 3600) return $c['d'];
  $ctx = stream_context_create(['http' => ['timeout' => 6, 'ignore_errors' => true, 'header' => "User-Agent: spark-studios-admin\r\nAccept: application/vnd.github+json\r\n"]]);
  $r = json_decode((string)@file_get_contents('https://api.github.com/repos/' . $repo, false, $ctx), true);
  $d = is_array($r) && isset($r['stargazers_count']) ? ['stars' => $r['stargazers_count'], 'forks' => $r['forks_count'], 'watch' => $r['subscribers_count'] ?? 0, 'url' => $r['html_url']] : ['missing' => true];
  @file_put_contents($cf, json_encode(['t' => time(), 'd' => $d])); return $d;
}
function ssa_plugin_html(array $users, array $jobs): string {
  $days = in_array((int)($_GET['days'] ?? 30), [7, 30, 90], true) ? (int)($_GET['days'] ?? 30) : 30;
  $fresh = strtotime(SSA_PLUGIN_FRESH); $since = max(strtotime('-' . $days . ' days'), $fresh); $n = fn($v) => number_format((float)$v);
  $box = fn($v, $l) => '<div class="lv-st"><b>' . $v . '</b><span>' . $l . '</span></div>';
  $app = function (string $name): string { $l = strtolower($name);
    foreach (['claude code' => 'Claude Code', 'claude' => 'Claude', 'chatgpt' => 'ChatGPT', 'openai' => 'ChatGPT', 'kimi' => 'Kimi', 'cursor' => 'Cursor'] as $k => $v) if (strpos($l, $k) !== false) return $v;
    return $name !== '' ? mb_substr($name, 0, 30) : 'Other app'; };
  // installs: app registrations
  $reg = []; $regAll = 0; $regNew = 0;
  foreach ((glob(ssa_dir() . '/oauth/client-*.json') ?: []) as $f) { $c = json_decode((string)@file_get_contents($f), true); if (!is_array($c)) continue;
    if (($c['created'] ?? 0) < $fresh) continue;
    $regAll++; $k = $app((string)($c['client_name'] ?? '')); $reg[$k]['all'] = ($reg[$k]['all'] ?? 0) + 1;
    if (($c['created'] ?? 0) >= $since) { $regNew++; $reg[$k]['new'] = ($reg[$k]['new'] ?? 0) + 1; } }
  // connected accounts
  $rows = []; $acc = []; $accNew = 0;
  foreach ($users as $u) foreach (($u['apps'] ?? []) as $a) { if (strtotime($a['since'] ?? '') < $fresh) continue; $k = $app((string)($a['name'] ?? '')); $acc[$u['id'] ?? ''] = 1;
    if (strtotime($a['since'] ?? '') >= $since) $accNew++;
    $rows[] = ['app' => $k, 'email' => $u['email'] ?? '', 'since' => $a['since'] ?? '', 'last' => $a['last'] ?? '', 'spent' => array_sum((array)($a['spent'] ?? []))]; }
  usort($rows, fn($x, $y) => strcmp($y['since'], $x['since']));
  // creations made from apps
  $made = 0; $madeC = 0; foreach ($jobs as $j) if (!empty($j['via']) && empty($j['demo']) && ($j['status'] ?? '') !== 'failed' && strtotime($j['created'] ?? '') >= $since) { $made++; $madeC += (int)($j['cost'] ?? 0); }
  // plugin page
  $pv = 0; $pu = 0; $pc = 0; $src = [];
  for ($t = $since; $t <= time() + 60; $t += 86400) { $j = json_decode((string)@file_get_contents(ssa_dir() . '/stats/' . gmdate('Y-m-d', $t) . '.json'), true) ?: []; $p = $j['plug'] ?? [];
    $b = gmdate('Y-m-d', $t) === SSA_PLUGIN_BASE['day'] ? SSA_PLUGIN_BASE : ['v' => 0, 'u' => 0, 'copy' => 0, 'src' => []];
    $pv += max(0, (int)($p['v'] ?? 0) - $b['v']); $pu += max(0, count($p['u'] ?? []) - $b['u']); $pc += max(0, (int)($p['copy'] ?? 0) - $b['copy']);
    foreach (($p['src'] ?? []) as $k => $v) if (($v -= $b['src'][$k] ?? 0) > 0) $src[$k] = ($src[$k] ?? 0) + $v; }
  $gh = ssa_github(SSA_PLUGIN_REPO);
  $o = '<section class="q lv-act lv-green" id="plugin"><h3>Claude &amp; ChatGPT plugin <small>· last ' . $days . ' days (counting since ' . h(ssa_et(SSA_PLUGIN_FRESH)) . ') · ' . implode(' ', array_map(fn($d) => $d === $days ? "<b>$d</b>" : '<a href="admin.php?tab=studio&days=' . $d . '#plugin">' . $d . '</a>', [7, 30, 90])) . '</small></h3>'
    . '<p class="hint">Installs are AI apps (Claude, ChatGPT, Claude Code and others) that added the Spark Studios connector. Connected accounts are people who then signed in with their Spark Studios account. The plugin page is sparkstudiosai.com/claude.html.</p><div class="lv-sts">'
    . $box($n($regNew), 'New installs') . $box($n($regAll), 'Installs, all time') . $box($n($accNew), 'New connected accounts') . $box($n(count($acc)), 'Accounts connected, all time')
    . $box($n($made), 'Creations from apps') . $box($n($madeC), 'Credits spent from apps') . $box($n($pu), 'Plugin page visitors') . $box($n($pc), 'Connector address copied') . '</div>';
  if ($reg) { arsort($reg); $o .= '<p class="hint" style="margin-top:14px"><b>Installs by app:</b> ' . implode(' · ', array_map(fn($k, $v) => h($k) . ' ' . $n($v['new'] ?? 0) . ' new, ' . $n($v['all']) . ' all time', array_keys($reg), $reg)) . '</p>'; }
  if ($src) { arsort($src); $o .= '<p class="hint"><b>Plugin page visitors came from:</b> ' . implode(' · ', array_map(fn($k, $v) => h(ucfirst(str_replace('site:', '', $k))) . ' ' . $n($v), array_keys($src), $src)) . '</p>'; }
  $o .= '<p class="hint"><b>GitHub (Claude Code plugin):</b> ' . ($gh === null ? 'the public repository is not set up yet.' : (!empty($gh['missing']) ? 'repository not found yet.'
    : '<a href="' . h($gh['url']) . '" target="_blank" rel="noopener">' . h(SSA_PLUGIN_REPO) . '</a> · ' . $n($gh['stars']) . ' stars · ' . $n($gh['forks']) . ' copies (forks) · ' . $n($gh['watch']) . ' watching')) . '</p>';
  if ($rows) { $o .= '<table class="lv-t"><tr><th>App</th><th>Account</th><th>Connected</th><th>Last used</th><th>Credits spent</th></tr>';
    foreach (array_slice($rows, 0, 50) as $r) $o .= '<tr><td>' . h($r['app']) . '</td><td>' . h($r['email']) . '</td><td>' . h(ssa_et($r['since'], 'M j, Y')) . '</td><td>' . h(ssa_et($r['last'], 'M j, g:i A')) . '</td><td>' . $n($r['spent']) . '</td></tr>';
    $o .= '</table>'; }
  return $o . '</section>';
}
function ssa_visitors_html(array $users, array $jobs, array $led): string {
  $days = in_array((int)($_GET['days'] ?? 30), [7, 30, 90], true) ? (int)($_GET['days'] ?? 30) : 30;
  $names = ['google' => 'Google', 'bing' => 'Bing', 'yahoo' => 'Yahoo', 'duckduckgo' => 'DuckDuckGo', 'facebook' => 'Facebook', 'instagram' => 'Instagram',
    'tiktok' => 'TikTok', 'youtube' => 'YouTube', 'x' => 'X', 'linkedin' => 'LinkedIn', 'pinterest' => 'Pinterest', 'snapchat' => 'Snapchat', 'reddit' => 'Reddit',
    'email' => 'Email', 'claude' => 'Claude', 'chatgpt' => 'ChatGPT', 'direct' => 'Direct / typed in'];
  $dir = ssa_dir() . '/stats'; $vis = 0; $views = 0; $src = []; $host = []; $daily = []; $today = 0; $ads = [];
  $from = max(gmdate('Y-m-d', strtotime('-' . ($days - 1) . ' days')), gmdate('Y-m-d', ssa_fresh()));
  for ($t = strtotime($from . ' 12:00:00 UTC'); gmdate('Y-m-d', $t) <= gmdate('Y-m-d'); $t += 86400) {
    $day = gmdate('Y-m-d', $t); $j = json_decode((string)@file_get_contents("$dir/$day.json"), true) ?: [];
    $u = count($j['u'] ?? []); $vis += $u; $views += (int)($j['v'] ?? 0); $daily[$day] = $u; if ($day === gmdate('Y-m-d')) $today = $u;
    foreach (($j['src'] ?? []) as $k => $n) $src[$k] = ($src[$k] ?? 0) + $n;
    foreach (($j['host'] ?? []) as $k => $n) $host[$k] = ($host[$k] ?? 0) + $n;
    foreach (($j['ad'] ?? []) as $k => $n) $ads[$k]['v'] = ($ads[$k]['v'] ?? 0) + $n;
  }
  $since = max(strtotime($from . ' 00:00:00 UTC'), ssa_fresh());
  $signups = count(array_filter($users, fn($u) => strtotime($u['created'] ?? '') >= $since));
  $made = count(array_filter($jobs, fn($j) => empty($j['demo']) && ($j['status'] ?? '') !== 'failed' && strtotime($j['created'] ?? '') >= $since));
  $paid = count(array_filter($led, fn($l) => strpos($l['why'] ?? '', 'top-up') === 0 && strpos($l['why'], '(live)') !== false && strtotime($l['t'] ?? '') >= $since));
  $n = fn($v) => number_format((float)$v); $box = fn($v, $l) => '<div class="lv-st"><b>' . $v . '</b><span>' . $l . '</span></div>';
  $per = fn($x) => $vis ? round(100 * $x / $vis, 1) : 0;
  $o = '<section class="q lv-act lv-green" id="visitors"><h3>Site visitors <small>· last ' . $days . ' days · ' . implode(' ', array_map(fn($d) => $d === $days ? "<b>$d</b>" : '<a href="admin.php?tab=studio&days=' . $d . '#visitors">' . $d . '</a>', [7, 30, 90])) . ' days' . (ssa_fresh() ? ' · counting from ' . h(ssa_et(SSA_FRESH)) : '') . '</small></h3>'
    . '<p class="hint">People who opened the studio (sparkstudiosai.com or appplanetusa.com/studio), counted once a day with no cookies. Bots are left out. Sign-ups, creations and top-ups come from the studio\'s own records.</p><div class="lv-sts">'
    . $box($n($today), 'Visitors today') . $box($n($vis), 'Visitors') . $box($n($views), 'Page views') . $box($n($signups), 'New accounts')
    . $box($n($made), 'Creations made') . $box($n($paid), 'Paid top-ups') . $box($per($signups), 'Sign-ups per 100 visitors') . $box($per($paid), 'Top-ups per 100 visitors') . '</div>';
  $mx = max(1, max($daily ?: [0]));
  // Which ads brought people (2026-12-22, Joseph: "see where the traffic is coming from so I know who's getting traction from the ads").
  // Ad links carry ?a=<account>-<ad>; visitors are counted per tag, and a new account keeps the tag it first arrived with (30 days).
  foreach ($users as $u) if (!empty($u['ad']) && strtotime($u['created'] ?? '') >= $since) $ads[$u['ad']]['s'] = ($ads[$u['ad']]['s'] ?? 0) + 1;
  if ($ads) {
    uasort($ads, fn($a, $b) => [($b['s'] ?? 0), ($b['v'] ?? 0)] <=> [($a['s'] ?? 0), ($a['v'] ?? 0)]); $acc = [];
    foreach ($ads as $k => $x) { $who = explode('-', $k, 2)[0]; $acc[$who]['v'] = ($acc[$who]['v'] ?? 0) + ($x['v'] ?? 0); $acc[$who]['s'] = ($acc[$who]['s'] ?? 0) + ($x['s'] ?? 0); }
    uasort($acc, fn($a, $b) => [$b['s'], $b['v']] <=> [$a['s'], $a['v']]);
    $o .= '<p class="hint" style="margin-top:14px"><b>Which accounts bring people</b></p><table class="lv-t"><tr><th>Account</th><th>Visitors</th><th>New accounts</th></tr>';
    foreach ($acc as $k => $x) $o .= '<tr><td>' . h(ucfirst($k)) . '</td><td>' . $n($x['v']) . '</td><td>' . $n($x['s']) . '</td></tr>';
    $o .= '</table><p class="hint" style="margin-top:14px"><b>Which ads bring people</b></p><table class="lv-t"><tr><th>Ad link</th><th>Visitors</th><th>New accounts</th></tr>';
    foreach (array_slice($ads, 0, 40, true) as $k => $x) $o .= '<tr><td>' . h($k) . '</td><td>' . $n($x['v'] ?? 0) . '</td><td>' . $n($x['s'] ?? 0) . '</td></tr>';
    $o .= '</table>';
  } else $o .= '<p class="hint" style="margin-top:14px"><b>Which ads bring people:</b> nothing yet. Ad links look like sparkstudiosai.com/?a=zuri-holiday-card.</p>';
  $o .= '<p class="hint" style="margin-top:14px"><b>Visitors per day</b></p><div style="display:flex;align-items:flex-end;gap:2px;height:70px">';
  foreach ($daily as $day => $v) $o .= '<div title="' . h(date('M j', strtotime($day)) . ': ' . $v . ' visitors') . '" style="flex:1;min-width:2px;background:#31C971;border-radius:2px 2px 0 0;height:' . max(1, round(66 * $v / $mx)) . 'px;opacity:' . ($v ? 1 : .12) . '"></div>';
  $o .= '</div><div style="display:flex;justify-content:space-between;font-size:12px;margin-top:4px"><span>' . h(date('M j', strtotime(array_key_first($daily)))) . '</span><span>Today</span></div>';
  arsort($src); arsort($host);
  $o .= $src ? '<p class="hint" style="margin-top:14px"><b>Where visitors came from:</b> ' . implode(' · ', array_map(fn($k, $v) => h(strpos($k, 'site:') === 0 ? substr($k, 5) : ($names[$k] ?? ucfirst($k))) . ' ' . $v, array_keys(array_slice($src, 0, 10, true)), array_slice($src, 0, 10, true))) . '</p>'
    : '<p class="hint" style="margin-top:14px">No visitors counted yet. Counting started Dec 21, 2026.</p>';
  if ($host) $o .= '<p class="hint"><b>Address used:</b> ' . implode(' · ', array_map(fn($k, $v) => h($k) . ' ' . $v, array_keys($host), $host)) . '</p>';
  return $o . '<p class="hint">Tip: add <code>?s=facebook</code> (or instagram, tiktok, youtube, email) to links you share, so those visits are named even when the app hides where they came from.</p></section>';
}

function ssa_admin_view(): void {
  $cfg = ssa_json('config.json');
  $users = array_values(array_filter(ssa_all('users'), fn($x) => empty($x['deleted']))); $jobs = ssa_all('jobs'); $led = ssa_ledger();
  $emails = array_column($users, 'email', 'id');
  echo '<h1>Spark <span>Studio</span></h1><p class="hint">The AI studio at <a href="' . h(SSA_SITE . '/') . '" target="_blank" rel="noopener">appplanetusa.com/studio</a> (test version, hidden from Google). '
    . 'Keys, limits and giving credits are on the studio\'s own admin page.</p><p style="margin:14px 0 18px"><a class="pill" href="' . h(SSA_SITE . '/admin/') . '" target="_blank" rel="noopener">Studio settings →</a> <a class="pill" href="https://fal.ai/dashboard/usage-billing/credits" target="_blank" rel="noopener" style="margin-left:8px">Top up fal.ai →</a></p>';
  // Waitlist from the coming-soon page, at the top (Joseph, 2026-12-23)
  $wait = array_reverse(ssa_json('waitlist.json'));
  echo '<section class="q lv-green" id="waitlist" style="border:2px solid #2563EB"><h3>Waitlist (' . count($wait) . ')</h3><p class="hint">People who left their email on the coming-soon page. Email them when the studio opens.</p>';
  if (!$wait) echo '<p class="hint">No one yet.</p>';
  else { echo '<table class="lv-t"><tr><th>Email</th><th>Joined</th><th>Came from</th></tr>';
    foreach ($wait as $w) echo '<tr><td>' . h($w['email'] ?? '') . '</td><td>' . h(ssa_et($w['t'] ?? '', 'M j, Y')) . '</td><td>' . h(($w['s'] ?? '') ?: '-') . '</td></tr>';
    echo '</table>'; }
  echo '</section>';
  // Status
  $mode = empty($cfg['stripe_key']) ? '' : (strpos($cfg['stripe_key'], '_live_') !== false ? 'live' : 'test');
  $ok = fn($b, $y, $n) => $b ? '<b style="color:#15803d">' . $y . '</b>' : '<b style="color:#b91c1c">' . $n . '</b>';
  echo '<section class="q"><h3>Status</h3><p>AI service (fal.ai): ' . $ok(!empty($cfg['fal_key']), 'connected', 'no key yet (sample pictures only)')
    . ' · Payments: ' . ($mode === 'live' ? '<b style="color:#15803d">LIVE</b>' : ($mode === 'test' ? '<b style="color:#b45309">TEST mode (fake cards)</b>' : '<b style="color:#b91c1c">no Stripe key (top-ups closed)</b>'))
    . ' · Human check: ' . $ok(!empty($cfg['turnstile_secret']), 'on', 'off')
    . ' · Studio: ' . $ok(($cfg['open'] ?? true) !== false, 'open', 'paused') . '</p></section>';
  // Balances banner at the top, in credits (1 credit = 1 cent) (Joseph, 2026-12-20)
  $fbT = ssa_json('fal-balance.json'); $heldC = array_sum(array_map(fn($u) => (int)($u['credits'] ?? 0), $users));
  $falC = isset($fbT['usd']) && $fbT['usd'] !== null ? (int)round($fbT['usd'] * 100) : null;
  $cr = fn($c) => number_format($c) . ' credits';
  $st = fn($b, $color, $l) => '<div class="lv-st"><b style="color:' . $color . '">' . $b . '</b><span>' . $l . '</span></div>';
  echo '<section class="q lv-green" style="border:2px solid #2563EB"><h3>Balances</h3><div class="lv-sts">'
    . ($falC === null ? $st('–', '#6b7280', 'fal.ai credits (add the Admin key in studio Settings)')
       : $st(h($cr($falC)), ($falC < $heldC || $falC < ($fbT['low'] ?? 20) * 100) ? '#b91c1c' : '#15803d', 'fal.ai balance (' . h(money($falC / 100)) . ')' . (isset($fbT['t']) ? ', checked ' . h(ssa_et(date('c', (int)$fbT['t']))) : '')))
    . $st(h($cr($heldC)), '#15803d', 'Credits people hold (' . h(money($heldC / 100)) . ')')
    . ($falC === null ? '' : $st(($falC - $heldC < 0 ? '−' : '+') . h($cr(abs($falC - $heldC))), $falC - $heldC < 0 ? '#b91c1c' : '#15803d',
        $falC - $heldC < 0 ? 'Short: add at least ' . h(money(($heldC - $falC) / 100)) . ' to fal.ai' : 'Spare at fal.ai (' . h(money(($falC - $heldC) / 100)) . ')'))
    . '</div><p class="hint">1 credit = 1¢, so fal.ai dollars are shown as credits too.</p></section>';
  echo ssa_visitors_html($users, $jobs, $led);
  echo ssa_plugin_html($users, $jobs);
  // Money and Activity count only from the fresh start (SSA_FRESH)
  $f0 = ssa_fresh();
  $ledF = array_values(array_filter($led, fn($l) => strtotime($l['t'] ?? '') >= $f0));
  $jobsF = array_values(array_filter($jobs, fn($j) => strtotime($j['created'] ?? '') >= $f0));
  $usersF = array_values(array_filter($users, fn($u) => strtotime($u['created'] ?? '') >= $f0));
  // Money
  $tops = array_filter($ledF, fn($l) => strpos($l['why'] ?? '', 'top-up') === 0);
  $live = array_filter($tops, fn($l) => strpos($l['why'], '(live)') !== false);
  $packCents = [1000 => 1000, 2625 => 2500, 5500 => 5000, 11500 => 10000];   // credits → dollars paid (cents)
  $cash = fn($set, $from) => array_sum(array_map(fn($l) => ($packCents[(int)$l['delta']] ?? (int)$l['delta']) / 100, array_filter($set, fn($l) => strtotime($l['t']) >= $from)));
  $tz = new DateTimeZone('America/New_York'); $d0 = (new DateTime('today', $tz))->getTimestamp(); $m0 = (new DateTime('first day of this month 00:00', $tz))->getTimestamp();
  $real = array_filter($jobsF, fn($j) => empty($j['demo']) && ($j['status'] ?? '') !== 'failed');
  $aiCost = array_sum(array_map(fn($j) => (int)($j['wholesale'] ?? 0), $real)) / 100;
  $used = array_sum(array_map(fn($j) => (int)($j['cost'] ?? 0), array_filter($jobsF, fn($j) => ($j['status'] ?? '') === 'done'))) / 100;
  $spend = ssa_json('spend.json'); $today = (int)($spend[date('Y-m-d')] ?? 0) / 100;
  $box = fn($n, $l) => '<div class="lv-st"><b>' . $n . '</b><span>' . $l . '</span></div>';
  echo '<section class="q lv-green" id="sales"><h3>Money' . ($f0 ? ' <small>· since ' . h(ssa_et(SSA_FRESH)) . '</small>' : '') . '</h3><div class="lv-sts">' . $box(h(money($cash($live, $d0))), 'Top-ups today') . $box(h(money($cash($live, time() - 7 * 86400))), 'Last 7 days')
    . $box(h(money($cash($live, $m0))), 'This month') . $box(h(money($cash($live, 0))), 'All time') . $box(count($live), 'Live top-ups') . $box(count($tops) - count($live), 'Test top-ups')
    . $box(h(money($used)), 'Credits used') . $box(h(money($aiCost)), 'AI cost (est.)')
    . $box(h(money($today)), 'AI spend today (limit ' . h(money(((int)($cfg['daily_spend_cap_cents'] ?? 2000)) / 100)) . ')') . '</div>'
    . '<p class="hint">Top-up money is paid out by Stripe like your other sales. "Credits people hold" (in Balances above) is money already paid for creations not made yet: keep at least that much in fal.ai.</p></section>';
  // Activity
  $dd = gmdate('Y-m-d');
  echo '<section class="q lv-act lv-green"><h3>Activity' . ($f0 ? ' <small>· since ' . h(ssa_et(SSA_FRESH)) . '</small>' : '') . '</h3><div class="lv-sts">' . $box(count($usersF), 'New accounts') . $box(count(array_filter($usersF, fn($u) => strpos($u['created'] ?? '', $dd) === 0)), 'New today')
    . $box(count($jobsF), 'Creations') . $box(count(array_filter($jobsF, fn($j) => strpos($j['created'] ?? '', $dd) === 0)), 'Creations today')
    . $box(count(array_filter($jobsF, fn($j) => !empty($j['free']))), 'Free tries') . $box(count(array_filter($jobsF, fn($j) => ($j['status'] ?? '') === 'failed')), 'Failed (refunded)') . '</div></section>';
  // Creations
  echo '<section class="q" id="jobs"><h3>Creations (newest 60)</h3>';
  if (!$jobs) echo '<p class="hint">Nothing made yet.</p>';
  else { echo '<table class="lv-t"><tr><th>When</th><th>Who</th><th>What</th><th>Credits</th><th>Result</th></tr>';
    foreach (array_slice($jobs, 0, 60) as $j) { $st = $j['status'] ?? '';
      echo '<tr><td>' . h(ssa_et($j['created'] ?? '')) . '</td><td><small>' . h(!empty($j['free']) ? 'free try' : ($emails[$j['uid'] ?? ''] ?? '?')) . '</small></td>'
        . '<td>' . h(ucfirst($j['tool'] ?? '') . ' · ' . ($j['model'] ?? '')) . (!empty($j['demo']) ? ' <small>(sample)</small>' : '') . '<br><small>' . h(mb_substr($j['prompt'] ?? '', 0, 90)) . '</small></td>'
        . '<td>' . (int)($j['cost'] ?? 0) . '</td><td>' . ($st === 'done' ? '<a href="' . h(SSA_SITE . '/media.php?id=' . rawurlencode($j['id'])) . '" target="_blank" rel="noopener">Open</a>'
          : ($st === 'failed' ? '<b style="color:#b91c1c">Failed</b>' . (!empty($j['refunded']) ? ', refunded' : '') . '<br><small>' . h(mb_substr($j['error'] ?? '', 0, 160)) . '</small>' : h($st === 'running' ? 'Being made' : $st))) . '</td></tr>'; }
    echo '</table>'; }
  echo '</section>';
  // Accounts
  echo '<section class="q"><h3>Accounts (' . count($users) . ')</h3>';
  if (!$users) echo '<p class="hint">No accounts yet.</p>';
  else { echo '<table class="lv-t"><tr><th>Email</th><th>Credits</th><th>Creations</th><th>Joined</th></tr>';
    foreach (array_slice($users, 0, 150) as $u) echo '<tr><td>' . h($u['email'] ?? '') . '</td><td>' . (int)($u['credits'] ?? 0) . '</td><td>' . count($u['jobs'] ?? []) . '</td><td>' . h(ssa_et($u['created'] ?? '', 'M j, Y')) . '</td></tr>';
    echo '</table>'; }
  echo '</section>';
  // Credit history
  echo '<section class="q"><h3>Credit history (newest 50)</h3>';
  if (!$led) echo '<p class="hint">Nothing yet.</p>';
  else { echo '<table class="lv-t"><tr><th>When</th><th>Who</th><th>Change</th><th>Balance</th><th>Why</th></tr>';
    foreach (array_slice(array_reverse($led), 0, 50) as $l) echo '<tr><td>' . h(ssa_et($l['t'] ?? '')) . '</td><td><small>' . h($l['email'] ?? '') . '</small></td><td>' . (($l['delta'] ?? 0) > 0 ? '+' : '') . (int)($l['delta'] ?? 0) . '</td><td>' . (int)($l['balance'] ?? 0) . '</td><td>' . h($l['why'] ?? '') . '</td></tr>';
    echo '</table>'; }
  echo '</section>';
  // Rule (Joseph, 2026-12-21): all text in the stat boxes, and everything in the Activity and Site visitors cards, is bold green.
  // A warning number keeps its own red (set inline, which wins).
  echo '<style>.lv-sts{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:10px;margin:8px 0 14px}.lv-st{border:1px solid #e5e0d6;border-radius:12px;padding:12px;background:#fbf9f5}.lv-st b,.lv-st span,.lv-act,.lv-act h3,.lv-act h3 small,.lv-act .hint,.lv-act .hint b,.lv-act a{color:#15803d;font-weight:800}'
    . '.lv-st b{display:block;font-size:22px}.lv-st span{font-size:12.5px;color:#777}#sales .lv-st b,#sales .lv-st span{color:#15803d;font-weight:800}.lv-green,.lv-green :not([style*="b91c1c"]){color:#15803d!important;font-weight:800}'
    . '.lv-t{width:100%;border-collapse:collapse;font-size:14px}.lv-t th,.lv-t td{text-align:left;padding:6px 4px;border-bottom:1px solid #eee;vertical-align:top}@media(max-width:600px){.lv-t{font-size:12px}}</style>';
}
