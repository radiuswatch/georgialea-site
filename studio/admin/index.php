<?php
/* Spark Studios admin: appplanetusa.com/studio/admin/
 * Sign in with a 6-digit code sent to an owner email (config.json → admin_emails, kept on the server only).
 * Settings: the Stripe, fal.ai and Turnstile keys are pasted here by the owner and saved to the private config.
 * They are never shown again, only their last 4 characters. */
declare(strict_types=1);
require dirname(__DIR__) . '/lib.php';
st_session_start();
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex, nofollow');
$cfg = st_config();
$msg = ''; $err = '';
$admins = array_map('strtolower', (array)$cfg['admin_emails']);
if (empty($_SESSION['csrf'])) $_SESSION['csrf'] = bin2hex(random_bytes(16));
$csrf = $_SESSION['csrf'];
$h = fn($s) => htmlspecialchars((string)$s, ENT_QUOTES);

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
  if (!st_same_origin() || !hash_equals($csrf, (string)($_POST['csrf'] ?? ''))) { http_response_code(400); exit('Bad request'); }
  $do = (string)($_POST['do'] ?? '');
  if ($do === 'code') {
    $em = strtolower(trim((string)($_POST['email'] ?? '')));
    if (st_rate_ok('admin-code:' . st_ip(), 5) && in_array($em, $admins, true)) st_send_code($em);
    $_SESSION['admin_email'] = $em;
    $msg = 'If that email can sign in here, a code is on its way.';
  } elseif ($do === 'verify') {
    $em = (string)($_SESSION['admin_email'] ?? '');
    if (st_rate_ok('admin-verify:' . st_ip(), 10) && in_array($em, $admins, true) && st_check_code($em, (string)($_POST['code'] ?? ''))) {
      session_regenerate_id(true); $_SESSION['admin'] = $em; st_log('admin sign-in', ['who' => $em]);
    } else { $err = 'That code did not work. Ask for a new one.'; st_sec('admin_code_bad', 'Spark Studios admin'); }
  } elseif ($do === 'logout') { unset($_SESSION['admin']); }
  elseif (st_is_admin()) {
    if ($do === 'settings') {
      $c = st_config();
      foreach (['stripe_key', 'fal_key', 'fal_admin_key', 'turnstile_site', 'turnstile_secret', 'r2_account', 'r2_bucket', 'r2_key', 'r2_secret', 'r2_public', 'brevo_key'] as $k) {
        $v = trim((string)($_POST[$k] ?? ''));
        if ($v === '-') $c[$k] = '';             // a single dash removes a key
        elseif ($v !== '') $c[$k] = $v;          // empty = keep the saved one
      }
      if ($c['r2_public'] !== '' && !preg_match('~^https?://~', $c['r2_public'])) $c['r2_public'] = 'https://' . $c['r2_public'];   // the host's firewall blocks forms holding https:// (2026-12-23)
      if ($c['r2_public'] !== '' && !preg_match('~^https://[a-z0-9.-]+(/[A-Za-z0-9._-]*)*$~', $c['r2_public'])) { $err = 'The cloud storage public address should look like pub-1234.r2.dev'; }
      elseif ($c['stripe_key'] !== '' && !preg_match('/^(sk|rk)_(test|live)_[A-Za-z0-9]+$/', $c['stripe_key'])) { $err = 'That Stripe key does not look right. It starts with sk_test_, sk_live_, rk_test_ or rk_live_.'; }
      else {
        $c['signup_credits'] = max(0, min(500, (int)($_POST['signup_credits'] ?? 10)));
        $c['free_try'] = !empty($_POST['free_try']);
        $c['free_try_daily_cap'] = max(0, min(5000, (int)($_POST['free_try_daily_cap'] ?? 200)));
        $c['daily_spend_cap_cents'] = max(0, (int)round(100 * (float)($_POST['daily_spend_cap'] ?? 20)));
        $c['spend_alert_cents'] = max(0, (int)round(100 * (float)($_POST['spend_alert'] ?? 50)));
        $c['user_daily_cap'] = max(0, (int)($_POST['user_daily_cap'] ?? 20000));
        $c['open'] = !empty($_POST['open']);
        $c['fal_low_usd'] = max(0, (float)($_POST['fal_low_usd'] ?? 20));
        $list = array_values(array_unique(array_filter(array_map(fn($x) => strtolower(trim($x)), preg_split('/[\s,]+/', (string)($_POST['admin_emails'] ?? ''))), fn($x) => filter_var($x, FILTER_VALIDATE_EMAIL))));
        if ($list) $c['admin_emails'] = $list;
        st_save_config($c); $cfg = st_config();
        st_log('settings saved', ['who' => $_SESSION['admin']]);
        $msg = 'Saved.';
      }
    } elseif ($do === 'takedown' || $do === 'restore') {   // reported creations (Joseph's safety list, 2026-12-23)
      $l = trim((string)($_POST['link'] ?? ''));
      $id = preg_match('~[?&]id=([A-Za-z0-9_-]{8,40})~', $l, $m) || preg_match('~/m/([A-Za-z0-9_-]{8,40})[^/]*$~', $l, $m) ? $m[1] : (preg_match('/^[A-Za-z0-9_-]{8,40}$/', $l) ? $l : '');
      $j = $id !== '' ? st_job($id) : [];
      if (!$j) $err = 'No creation found for that link.';
      else {
        // The shared link is the public file in m/: move it out of reach (kept in studio-data/takedown), or back.
        $f = basename((string)($j['file'] ?? '')); $hold = st_dir('takedown');
        if ($f !== '' && $do === 'takedown') { st_has($f); if (is_file(ST_PUB . "/$f")) rename(ST_PUB . "/$f", "$hold/$f"); st_pub_unlink($f); }
        if ($f !== '' && $do === 'restore' && is_file("$hold/$f")) rename("$hold/$f", ST_PUB . "/$f");
        if ($do === 'takedown') $j['takedown'] = date('c'); else unset($j['takedown']);
        st_save_job($j); st_log('creation ' . $do, ['id' => $id, 'who' => $_SESSION['admin']]);
        $msg = $do === 'takedown' ? 'Taken down: the link now shows "Not found" (the file is kept in case you need it).' : 'Put back: the link works again.';
      }
    } elseif ($do === 'gift') {
      $em = strtolower(trim((string)($_POST['email'] ?? ''))); $n = (int)($_POST['credits'] ?? 0);
      $uid = st_email_index()[$em] ?? '';
      if ($uid === '' || $n === 0 || abs($n) > 100000) $err = 'Check the email (they must have signed in once) and the number of credits.';
      elseif (!st_credit($uid, $n, 'admin: ' . mb_substr(trim((string)($_POST['why'] ?? '')) ?: 'gift', 0, 80) . ' (' . $_SESSION['admin'] . ')', 'admin:' . st_id(6))) $err = 'That would take the balance below zero.';
      else $msg = ($n > 0 ? 'Added ' : 'Took off ') . abs($n) . " credits for $em.";
    }
  }
}

$keyshow = fn($k) => $cfg[$k] === '' ? '<span class="no">not saved</span>' : '<span class="yes">saved, ends in ' . $h(substr($cfg[$k], -4)) . '</span>';
?><!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>Spark Studios admin</title>
<link rel="icon" href="../img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="../img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="../img/apple-touch-icon.png">
<style>
:root{--ink:#0F172A;--mut:#64748B;--line:#E2E8F0;--acc:#2563EB;--soft:#F8FAFC;--bg:#fff}
body{margin:0;font:16px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:var(--ink);background:var(--soft)}
main{max-width:1100px;margin:0 auto;padding:20px 16px 60px}h1{font-size:26px;margin:0 0 4px}h2{font-size:19px;margin:0 0 12px}
.card{background:var(--bg);border:1px solid var(--line);border-radius:14px;padding:20px;margin-top:18px}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px}.stats div{background:var(--soft);border-radius:10px;padding:12px}.stats b{display:block;font-size:22px}
label{display:block;font-weight:600;margin:12px 0 4px}input,select{font:inherit;width:100%;box-sizing:border-box;min-height:44px;padding:0 12px;border:1px solid var(--line);border-radius:10px}
input[type=checkbox]{width:auto;min-height:0}.row{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:0 16px}
button{font:inherit;font-weight:700;min-height:44px;padding:0 20px;border:0;border-radius:10px;background:var(--acc);color:#fff;margin-top:14px;cursor:pointer}
button.sec{background:var(--line);color:var(--ink)}.msg{background:#DCFCE7;padding:10px 14px;border-radius:10px}.err{background:#FEE2E2;padding:10px 14px;border-radius:10px}
.yes{color:#15803D;font-weight:600}.no{color:#B91C1C;font-weight:600}.mut{color:var(--mut);font-size:14px}span.mut+span.mut{display:block}
.tbl{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px}td,th{text-align:left;padding:8px;border-bottom:1px solid var(--line);vertical-align:top}
.badge{display:inline-block;padding:2px 8px;border-radius:99px;font-size:12px;font-weight:700;background:var(--line)}.b-done{background:#DCFCE7}.b-failed{background:#FEE2E2}.b-running{background:#DBEAFE}
</style></head><body><main>
<h1>Spark Studios admin</h1>
<?php if ($msg) echo '<p class="msg">' . $h($msg) . '</p>'; if ($err) echo '<p class="err">' . $h($err) . '</p>'; ?>
<?php if (!st_is_admin()): ?>
<div class="card">
<?php if (!$admins): ?><p class="err">No owner email is set up on the server yet.</p><?php endif; ?>
<form method="post"><input type="hidden" name="csrf" value="<?= $csrf ?>"><input type="hidden" name="do" value="code">
<label for="em">Your email</label><input id="em" name="email" type="email" autocomplete="email" required value="<?= $h($_SESSION['admin_email'] ?? '') ?>"><button>Email me a code</button></form>
<form method="post"><input type="hidden" name="csrf" value="<?= $csrf ?>"><input type="hidden" name="do" value="verify">
<label for="cd">6-digit code</label><input id="cd" name="code" inputmode="numeric" autocomplete="one-time-code"><button>Sign in</button></form>
</div>
<?php else:
  $users = []; foreach (glob(st_dir('users') . '/*.json') ?: [] as $f) { $x = st_read($f, []); if (empty($x['deleted'])) $users[] = $x; }   // deleted accounts are left out
  usort($users, fn($a, $b) => strcmp($b['created'] ?? '', $a['created'] ?? ''));
  $jobs = []; foreach (glob(st_dir('jobs') . '/*.json') ?: [] as $f) $jobs[] = st_read($f, []);
  usort($jobs, fn($a, $b) => strcmp($b['created'] ?? '', $a['created'] ?? ''));
  $ledger = array_filter(array_map(fn($l) => json_decode($l, true), is_file(ST_DATA . '/ledger.jsonl') ? file(ST_DATA . '/ledger.jsonl', FILE_IGNORE_NEW_LINES) : []));
  $topups = array_filter($ledger, fn($l) => str_starts_with($l['why'], 'top-up'));
  $today = date('Y-m-d');
  $paidJobs = array_filter($jobs, fn($j) => !$j['free'] && $j['status'] === 'done');
  $rev = array_sum(array_map(fn($j) => $j['cost'], $paidJobs)); $whole = array_sum(array_map(fn($j) => $j['demo'] ? 0 : $j['wholesale'], array_filter($jobs, fn($j) => $j['status'] !== 'failed')));
?>
<p class="mut">Signed in as <?= $h($_SESSION['admin']) ?>. <form method="post" style="display:inline"><input type="hidden" name="csrf" value="<?= $csrf ?>"><input type="hidden" name="do" value="logout"><button class="sec" style="margin:0;min-height:32px;padding:0 12px">Sign out</button></form></p>

<div class="card"><h2>Status</h2>
<p>AI service (fal.ai): <?= st_demo() ? '<span class="no">no key: sample results only (demo)</span>' : '<span class="yes">connected</span>' ?> ·
Payments (Stripe): <?= ['' => '<span class="no">no key: top-ups closed</span>', 'test' => '<span class="yes">TEST mode, fake cards only</span>', 'live' => '<span class="yes">LIVE</span>'][st_stripe_mode()] ?> ·
Human check: <?= $cfg['turnstile_secret'] ? '<span class="yes">on</span>' : '<span class="no">off</span>' ?> ·
Studio: <?= $cfg['open'] ? '<span class="yes">open</span>' : '<span class="no">closed</span>' ?></p>
<div class="stats">
<div>Accounts<b><?= count($users) ?></b></div>
<div>Credits people hold<b><?= number_format(array_sum(array_map(fn($u) => $u['credits'] ?? 0, $users))) ?> credits</b><span class="mut">$<?= number_format(array_sum(array_map(fn($u) => $u['credits'] ?? 0, $users)) / 100, 2) ?></span></div>
<div>Top-ups<b><?= count($topups) ?></b><span class="mut"><?= number_format(array_sum(array_map(fn($l) => $l['delta'], $topups))) ?> credits</span></div>
<div>Creations today<b><?= count(array_filter($jobs, fn($j) => str_starts_with($j['created'], $today))) ?></b></div>
<div>Failed (refunded)<b><?= count(array_filter($jobs, fn($j) => $j['status'] === 'failed')) ?></b></div>
<?php $fb = st_fal_balance(120); $held = array_sum(array_map(fn($u) => $u['credits'] ?? 0, $users)) / 100; ?>
<div>fal.ai balance<b<?= ($fb['usd'] !== null && ($fb['usd'] < $cfg['fal_low_usd'] || $fb['usd'] < $held)) ? ' class="no"' : '' ?>><?= $fb['usd'] === null ? '–' : number_format(round($fb['usd'] * 100)) . ' credits' ?></b><?php if ($fb['usd'] !== null): ?><span class="mut">$<?= number_format($fb['usd'], 2) ?></span><?php endif; ?><span class="mut"><?= $fb['usd'] === null ? ($fb['err'] === 'no admin key' ? 'add an Admin key in Settings' : $h($fb['err'])) : 'checked ' . date('g:i a', $fb['t']) . ($fb['usd'] < $held ? ' · less than credits people hold ($' . number_format($held, 2) . ')' : '') ?></span></div>
<?php if ($fb['usd'] !== null): $spare = $fb['usd'] - $held; ?>
<div>fal.ai minus credits people hold<b class="<?= $spare < 0 ? 'no' : 'yes' ?>"><?= $spare < 0 ? '−' : '' ?><?= number_format(round(abs($spare) * 100)) ?> credits</b><span class="mut"><?= $spare < 0 ? '−' : '' ?>$<?= number_format(abs($spare), 2) ?></span><span class="mut">$<?= number_format($fb['usd'], 2) ?> at fal.ai − $<?= number_format($held, 2) ?> held<?= $spare < 0 ? ' · add at least $' . number_format(-$spare, 2) . ' to fal.ai' : ' · spare for new sales' ?></span></div>
<?php endif; ?>
<div>AI spend today<b>$<?= number_format(st_spent_today() / 100, 2) ?></b><span class="mut">limit $<?= number_format($cfg['daily_spend_cap_cents'] / 100, 2) ?></span></div>
<div>Credits used / AI cost<b>$<?= number_format($rev / 100, 2) ?> / $<?= number_format($whole / 100, 2) ?></b><span class="mut">estimated, all time</span></div>
</div></div>

<div class="card"><h2>Settings</h2>
<p class="mut">Paste a key to save it. Leave a box empty to keep the saved key. Type a single dash (-) to remove one. Saved keys are never shown again.</p>
<form method="post" autocomplete="off"><input type="hidden" name="csrf" value="<?= $csrf ?>"><input type="hidden" name="do" value="settings">
<div class="row">
<div><label>Stripe secret key <?= $keyshow('stripe_key') ?></label><input name="stripe_key" type="password" autocomplete="new-password" placeholder="sk_test_… for testing"></div>
<div><label>fal.ai API key <?= $keyshow('fal_key') ?></label><input name="fal_key" type="password" autocomplete="new-password" placeholder="key id:secret"></div>
<div><label>fal.ai Admin key, to show the balance <?= $keyshow('fal_admin_key') ?></label><input name="fal_admin_key" type="password" autocomplete="new-password" placeholder="key id:secret (ADMIN scope)"></div>
<div><label>Email me when fal.ai balance is under ($)</label><input name="fal_low_usd" type="number" min="0" step="1" value="<?= $h($cfg['fal_low_usd']) ?>"></div>
<div><label>Turnstile site key <?= $keyshow('turnstile_site') ?></label><input name="turnstile_site" type="password" autocomplete="new-password"></div>
<div><label>Turnstile secret key <?= $keyshow('turnstile_secret') ?></label><input name="turnstile_secret" type="password" autocomplete="new-password"></div>
<div><label>Cloud storage (Cloudflare R2) account ID <?= $keyshow('r2_account') ?></label><input name="r2_account" type="password" autocomplete="new-password"></div>
<div><label>Cloud storage bucket name <?= $keyshow('r2_bucket') ?></label><input name="r2_bucket" type="password" autocomplete="new-password" placeholder="spark-media"></div>
<div><label>Cloud storage Access Key ID <?= $keyshow('r2_key') ?></label><input name="r2_key" type="password" autocomplete="new-password"></div>
<div><label>Cloud storage Secret Access Key <?= $keyshow('r2_secret') ?></label><input name="r2_secret" type="password" autocomplete="new-password"></div>
<div><label>Cloud storage public address <?= $keyshow('r2_public') ?></label><input name="r2_public" type="password" autocomplete="new-password" placeholder="pub-….r2.dev (leave out https://)"></div>
<div><label>Email sending (Brevo) API key <?= $keyshow('brevo_key') ?></label><input name="brevo_key" type="password" autocomplete="new-password" placeholder="xkeysib-…"></div>
<div><label>Free credits for new accounts</label><input name="signup_credits" type="number" min="0" max="500" value="<?= (int)$cfg['signup_credits'] ?>"></div>
<div><label>Free tries per day, whole site</label><input name="free_try_daily_cap" type="number" min="0" value="<?= (int)$cfg['free_try_daily_cap'] ?>"></div>
<div><label>Most one account can spend per day (credits, 0 = no limit)</label><input name="user_daily_cap" type="number" min="0" step="100" value="<?= (int)($cfg['user_daily_cap'] ?? 20000) ?>"></div>
<div><label>Most to spend on AI per day ($)</label><input name="daily_spend_cap" type="number" min="0" step="1" value="<?= $h($cfg['daily_spend_cap_cents'] / 100) ?>"></div>
<div><label>Email me when AI cost today passes ($, 0 = off)</label><input name="spend_alert" type="number" min="0" step="1" value="<?= $h($cfg['spend_alert_cents'] / 100) ?>"></div>
<div><label>Owner emails (can sign in here)</label><input name="admin_emails" value="<?= $h(implode(', ', $admins)) ?>"></div>
</div>
<label><input type="checkbox" name="free_try" <?= $cfg['free_try'] ? 'checked' : '' ?>> One free picture for visitors</label>
<label><input type="checkbox" name="open" <?= $cfg['open'] ? 'checked' : '' ?>> Studio open (untick to pause all creations)</label>
<button>Save settings</button></form></div>

<?php $reps = array_slice(array_reverse(array_filter(array_map(fn($l) => json_decode($l, true), @file(ST_DATA . '/reports.jsonl') ?: []))), 0, 30); ?>
<div class="card"><h2>Reported creations (<?= count($reps) ?>)</h2><p class="mut">Reports from the "Report a creation" form. Paste a link below to take it down.</p>
<?php if ($reps): ?><div class="tbl"><table><tr><th>When</th><th>Reason</th><th>Creation</th><th>Note</th><th>Status</th></tr>
<?php foreach ($reps as $r): $rj = st_job((string)$r['id']); ?><tr><td><?= $h(substr($r['t'], 5, 11)) ?></td><td><?= $h($r['why']) ?></td><td><?php if ($rj && !empty($rj['file'])): ?><a href="<?= $h(ST_SITE . (empty($rj['takedown']) ? '/m/' . basename((string)$rj['file']) : '/media.php?id=' . $r['id'])) ?>" target="_blank" rel="noopener">open</a> <?php endif; ?><span class="mut"><?= $h($r['id']) ?></span></td><td><?= $h(mb_substr($r['msg'] ?? '', 0, 120)) ?></td><td><?= !$rj ? 'not found' : (!empty($rj['takedown']) ? 'taken down' : 'online') ?></td></tr><?php endforeach; ?>
</table></div><?php endif; ?>
<form method="post" style="margin-top:12px"><input type="hidden" name="csrf" value="<?= $csrf ?>"><div class="row"><div><label>Take down a creation (paste its link)</label><input name="link" required></div></div>
<button name="do" value="takedown">Take down</button> <button name="do" value="restore" class="ghost">Put back</button></form></div>

<?php $desk = st_desk_read(); $dopen = array_filter($desk, fn($e) => in_array($e['status'], ['open', 'fixing'], true));
  $dshow = array_slice(array_reverse($desk, true), 0, 40, true); ?>
<div class="card"><h2>Problem desk (<?= count($dopen) ?> open)</h2><p class="mut">Every finished talking video is checked automatically, and anything a customer reports with "Something's wrong?" lands here (you also get an email). The hourly check fixes the sound timing or remakes the video (up to 1,100 credits each) and puts the fixed one back on the customer's creation. Steps: docs/spark-studio/problem-desk/RUNBOOK.md.</p>
<?php if ($dshow): ?><div class="tbl"><table><tr><th>When</th><th>From</th><th>Problem</th><th>Creation</th><th>Status</th><th>Last step</th></tr>
<?php foreach ($dshow as $e): $dj = st_job((string)$e['id']); ?><tr><td><?= $h(substr((string)($e['reported'] ?? $e['created']), 5, 11)) ?></td><td><?= $h($e['by'] ?? 'auto') ?></td><td><?= $h(isset($e['why']) ? (ST_DESK_WHY[$e['why']] ?? $e['why']) . ($e['note'] ?? '' ? ': ' . $e['note'] : '') : 'automatic check') ?></td><td><?php if ($dj && !empty($dj['file'])): ?><a href="<?= $h(ST_SITE . '/m/' . basename((string)$dj['file'])) ?>" target="_blank"><?= $h(mb_substr((string)$e['label'], 0, 60)) ?></a><?php else: ?><?= $h(mb_substr((string)$e['label'], 0, 60)) ?><?php endif; ?></td><td><?= $h($e['status']) ?></td><td><?= $h(mb_substr((string)end($e['log']), 20, 140)) ?></td></tr>
<?php endforeach; ?></table></div><?php endif; ?></div>

<div class="card"><h2>Give or take credits</h2>
<form method="post"><input type="hidden" name="csrf" value="<?= $csrf ?>"><input type="hidden" name="do" value="gift"><div class="row">
<div><label>Their email</label><input name="email" type="email" required></div><div><label>Credits (use minus to take off)</label><input name="credits" type="number" required></div>
<div><label>Why</label><input name="why" placeholder="For example: sorry for the wait"></div></div><button>Save</button></form></div>

<div class="card"><h2>Creations (newest 100)</h2><div class="tbl"><table><tr><th>When</th><th>Who</th><th>Tool</th><th>Credits</th><th>Status</th><th>Prompt</th></tr>
<?php $emails = array_column($users, 'email', 'id'); foreach (array_slice($jobs, 0, 100) as $j): ?>
<tr><td><?= $h(substr($j['created'], 5, 11)) ?></td><td><?= $h($j['free'] ? 'free try' : ($emails[$j['uid']] ?? '?')) ?></td><td><?= $h($j['tool'] . ' · ' . (st_model($j['tool'], $j['model'])['name'] ?? $j['model'])) ?><?= $j['demo'] ? ' <span class="badge">sample</span>' : '' ?></td>
<td><?= (int)$j['cost'] ?></td><td><span class="badge b-<?= $h($j['status']) ?>"><?= $h($j['status']) ?></span><?= !empty($j['refunded']) ? ' refunded' : '' ?><?= !empty($j['error']) ? '<br><span class="mut">' . $h($j['error']) . '</span>' : '' ?></td>
<td><?= $j['status'] === 'done' ? '<a href="../media.php?id=' . $h($j['id']) . '" target="_blank" rel="noopener">' . $h(mb_substr($j['prompt'], 0, 80)) . '</a>' : $h(mb_substr($j['prompt'], 0, 80)) ?></td></tr>
<?php endforeach; ?></table></div></div>

<div class="card"><h2>Accounts</h2><div class="tbl"><table><tr><th>Email</th><th>Credits</th><th>Joined</th></tr>
<?php foreach (array_slice($users, 0, 200) as $u): ?><tr><td><?= $h($u['email']) ?></td><td><?= (int)$u['credits'] ?></td><td><?= $h(substr($u['created'], 0, 10)) ?><?= !empty($u['gift_skipped']) ? ' <span class="mut">(no gift: same network)</span>' : '' ?></td></tr><?php endforeach; ?>
</table></div></div>

<div class="card"><h2>Credit history (newest 100)</h2><div class="tbl"><table><tr><th>When</th><th>Who</th><th>Change</th><th>Balance</th><th>Why</th></tr>
<?php foreach (array_slice(array_reverse($ledger), 0, 100) as $l): ?><tr><td><?= $h(substr($l['t'], 5, 11)) ?></td><td><?= $h($l['email']) ?></td><td><?= ($l['delta'] > 0 ? '+' : '') . (int)$l['delta'] ?></td><td><?= (int)$l['balance'] ?></td><td><?= $h($l['why']) ?></td></tr><?php endforeach; ?>
</table></div></div>
<?php endif; ?>
</main></body></html>
