<?php
// Admin → Studio (Joseph 2026-12-20: "I need to see this in my app planet admin area").
// Read-only view of Spark Studios (appplanetusa.com/studio/): status, money in, AI cost, accounts, creations and credit history.
// Data is read from the studio's private folder; nothing here writes to it. Keys, limits and giving credits stay on the
// studio's own admin page (button at the top), which keeps the keys in one place.
const SSA_DATA = '/home1/thrypjmy/studio-data';
const SSA_SITE = 'https://appplanetusa.com/studio';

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

function ssa_admin_view(): void {
  $cfg = ssa_json('config.json');
  $users = ssa_all('users'); $jobs = ssa_all('jobs'); $led = ssa_ledger();
  $emails = array_column($users, 'email', 'id');
  echo '<h1>Spark <span>Studio</span></h1><p class="hint">The AI studio at <a href="' . h(SSA_SITE . '/') . '" target="_blank" rel="noopener">appplanetusa.com/studio</a> (test version, hidden from Google). '
    . 'Keys, limits and giving credits are on the studio\'s own admin page.</p><p style="margin:14px 0 18px"><a class="pill" href="' . h(SSA_SITE . '/admin/') . '" target="_blank" rel="noopener">Studio settings →</a></p>';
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
  echo '<section class="q" style="border:2px solid #2563EB"><h3>Balances</h3><div class="lv-sts">'
    . ($falC === null ? $st('–', '#6b7280', 'fal.ai credits (add the Admin key in studio Settings)')
       : $st(h($cr($falC)), ($falC < $heldC || $falC < ($fbT['low'] ?? 20) * 100) ? '#b91c1c' : '#15803d', 'fal.ai balance (' . h(money($falC / 100)) . ')'))
    . $st(h($cr($heldC)), 'inherit', 'Credits people hold (' . h(money($heldC / 100)) . ')')
    . ($falC === null ? '' : $st(($falC - $heldC < 0 ? '−' : '+') . h($cr(abs($falC - $heldC))), $falC - $heldC < 0 ? '#b91c1c' : '#15803d',
        $falC - $heldC < 0 ? 'Short: add at least ' . h(money(($heldC - $falC) / 100)) . ' to fal.ai' : 'Spare at fal.ai (' . h(money(($falC - $heldC) / 100)) . ')'))
    . '</div><p class="hint">1 credit = 1¢, so fal.ai dollars are shown as credits too.</p></section>';
  // Money
  $tops = array_filter($led, fn($l) => strpos($l['why'] ?? '', 'top-up') === 0);
  $live = array_filter($tops, fn($l) => strpos($l['why'], '(live)') !== false);
  $packCents = [1000 => 1000, 2625 => 2500, 5500 => 5000, 11500 => 10000];   // credits → dollars paid (cents)
  $cash = fn($set, $from) => array_sum(array_map(fn($l) => ($packCents[(int)$l['delta']] ?? (int)$l['delta']) / 100, array_filter($set, fn($l) => strtotime($l['t']) >= $from)));
  $tz = new DateTimeZone('America/New_York'); $d0 = (new DateTime('today', $tz))->getTimestamp(); $m0 = (new DateTime('first day of this month 00:00', $tz))->getTimestamp();
  $real = array_filter($jobs, fn($j) => empty($j['demo']) && ($j['status'] ?? '') !== 'failed');
  $aiCost = array_sum(array_map(fn($j) => (int)($j['wholesale'] ?? 0), $real)) / 100;
  $used = array_sum(array_map(fn($j) => (int)($j['cost'] ?? 0), array_filter($jobs, fn($j) => ($j['status'] ?? '') === 'done'))) / 100;
  $held = array_sum(array_map(fn($u) => (int)($u['credits'] ?? 0), $users)) / 100;
  $spend = ssa_json('spend.json'); $today = (int)($spend[date('Y-m-d')] ?? 0) / 100;
  $box = fn($n, $l) => '<div class="lv-st"><b>' . $n . '</b><span>' . $l . '</span></div>';
  echo '<section class="q" id="sales"><h3>Money</h3><div class="lv-sts">' . $box(h(money($cash($live, $d0))), 'Top-ups today') . $box(h(money($cash($live, time() - 7 * 86400))), 'Last 7 days')
    . $box(h(money($cash($live, $m0))), 'This month') . $box(h(money($cash($live, 0))), 'All time') . $box(count($live), 'Live top-ups') . $box(count($tops) - count($live), 'Test top-ups')
    . $box(h(money($used)), 'Credits used') . $box(h(money($aiCost)), 'AI cost (est.)') . $box(h(money($held)) . '<br><small>' . number_format(round($held * 100)) . ' credits</small>', 'Credits people still hold')
    . (function () use ($box, $held) { $fb = ssa_json('fal-balance.json');
        if (!isset($fb['usd']) || $fb['usd'] === null) return $box('–', 'fal.ai balance (add the Admin key in studio Settings)');
        $warn = $fb['usd'] < ($fb['low'] ?? 20) || $fb['usd'] < $held;
        return $box('<span style="color:' . ($warn ? '#b91c1c' : '#15803d') . '">' . h(money($fb['usd'])) . '</span>' . '<br><small>' . number_format(round($fb['usd'] * 100)) . ' credits</small>', 'fal.ai balance, checked ' . h(ssa_et(date('c', (int)$fb['t'])))); })()
    . (function () use ($box, $held) { $fb = ssa_json('fal-balance.json');
        if (!isset($fb['usd']) || $fb['usd'] === null) return '';
        $spare = $fb['usd'] - $held;
        return $box('<span style="color:' . ($spare < 0 ? '#b91c1c' : '#15803d') . '">' . ($spare < 0 ? '−' : '') . h(money(abs($spare))) . '</span><br><small>' . ($spare < 0 ? '−' : '') . number_format(round(abs($spare) * 100)) . ' credits</small>',
          'fal.ai minus credits people hold (' . h(money($fb['usd'])) . ' − ' . h(money($held)) . ')' . ($spare < 0 ? ': add at least ' . h(money(-$spare)) . ' to fal.ai' : '')); })()
    . $box(h(money($today)), 'AI spend today (limit ' . h(money(((int)($cfg['daily_spend_cap_cents'] ?? 2000)) / 100)) . ')') . '</div>'
    . '<p class="hint">Top-up money is paid out by Stripe like your other sales. "Credits people still hold" is money already paid for creations not made yet: keep at least that much in fal.ai.</p></section>';
  // Activity
  $dd = gmdate('Y-m-d');
  echo '<section class="q lv-act"><h3>Activity</h3><div class="lv-sts">' . $box(count($users), 'Accounts') . $box(count(array_filter($users, fn($u) => strpos($u['created'] ?? '', $dd) === 0)), 'New today')
    . $box(count($jobs), 'Creations') . $box(count(array_filter($jobs, fn($j) => strpos($j['created'] ?? '', $dd) === 0)), 'Creations today')
    . $box(count(array_filter($jobs, fn($j) => !empty($j['free']))), 'Free tries') . $box(count(array_filter($jobs, fn($j) => ($j['status'] ?? '') === 'failed')), 'Failed (refunded)') . '</div></section>';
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
  echo '<style>.lv-sts{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:10px;margin:8px 0 14px}.lv-st{border:1px solid #e5e0d6;border-radius:12px;padding:12px;background:#fbf9f5}.lv-act h3,.lv-act .lv-st b,.lv-act .lv-st span{color:#15803d;font-weight:800}'
    . '.lv-st b{display:block;font-size:22px}.lv-st span{font-size:12.5px;color:#777}#sales .lv-st b,#sales .lv-st span{color:#15803d;font-weight:800}'
    . '.lv-t{width:100%;border-collapse:collapse;font-size:14px}.lv-t th,.lv-t td{text-align:left;padding:6px 4px;border-bottom:1px solid #eee;vertical-align:top}@media(max-width:600px){.lv-t{font-size:12px}}</style>';
}
