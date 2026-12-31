<?php
/**
 * ClipNow admin portal: https://clipnow.vip/admin/
 * Shows every Stripe subscription and sends late memberships a notice to update
 * their payment details (by hand, or automatically via admin/cron.php).
 */
declare(strict_types=1);
require __DIR__ . '/lib.php';

header('X-Frame-Options: DENY');
header('X-Content-Type-Options: nosniff');
header('Referrer-Policy: no-referrer');
header('Cache-Control: no-store');
header("Content-Security-Policy: default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src 'self' data:; form-action 'self'; frame-ancestors 'none'");

// Stay signed in until Sign out (Joseph, 2026-11-23): own session folder (the host deletes idle logins after ~24 min),
// 400-day cookie renewed on each visit, Lax so opening the admin from an email or a Home Screen icon keeps the login.
$cnKeep = 400 * 86400; $cnSd = CN_DATA . '/sessions';
if (!is_dir($cnSd)) @mkdir($cnSd, 0700, true);
if (is_dir($cnSd)) { ini_set('session.save_path', $cnSd); ini_set('session.gc_maxlifetime', (string)$cnKeep); ini_set('session.gc_probability', '1'); ini_set('session.gc_divisor', '500'); }
session_name('cn_admin');
$cnCp = ['lifetime' => $cnKeep, 'path' => '/admin/', 'secure' => !empty($_SERVER['HTTPS']), 'httponly' => true, 'samesite' => 'Lax'];
session_set_cookie_params($cnCp);
session_start();
setcookie(session_name(), session_id(), ['expires' => time() + $cnKeep] + array_diff_key($cnCp, ['lifetime' => 1]));

$cfg = cn_config();
$flash = $_SESSION['flash'] ?? null; unset($_SESSION['flash']);
function flash(string $msg, bool $ok = true): void { $_SESSION['flash'] = [$msg, $ok]; }
function back(string $view = ''): never { header('Location: ./' . ($view ? "?view=$view" : '')); exit; }
function e($s): string { return htmlspecialchars((string)$s, ENT_QUOTES, 'UTF-8'); }
function day(int $t): string { return $t ? date('M j, Y', $t) : '—'; }
if (empty($_SESSION['csrf'])) $_SESSION['csrf'] = bin2hex(random_bytes(16));
$csrf = $_SESSION['csrf'];

/* ---------- Login ---------- */

function too_many_attempts(): bool {
  $a = cn_read('login-attempts.json', []);
  $ip = $_SERVER['REMOTE_ADDR'] ?? '?';
  $recent = array_filter($a[$ip] ?? [], fn($t) => $t > time() - 900);
  return count($recent) >= 5;
}
function note_failed_attempt(): void {
  $a = cn_read('login-attempts.json', []);
  $ip = $_SERVER['REMOTE_ADDR'] ?? '?';
  $a[$ip] = array_values(array_filter($a[$ip] ?? [], fn($t) => $t > time() - 900));
  $a[$ip][] = time();
  cn_write('login-attempts.json', $a);
}

/* Sign-in by 6-digit emailed code (Joseph, 2026-11-21; replaced the password). Codes go to BOTH admin inboxes,
   last 15 minutes, 5 tries, and work once. */
// Admin emails: cn_admin_emails() in lib.php reads them from the private server config (Settings → Who can sign in).
function admin_code_hash(string $code): string { return hash_hmac('sha256', $code, 'cn-admin|' . (cn_config()['admin_hash'] ?? '') . '|' . __DIR__); }

$authed = !empty($_SESSION['admin']) && ($_SESSION['seen'] ?? 0) > time() - 365 * 86400;
if ($authed) $_SESSION['seen'] = time();
// Roles (2026-12-08): checked on every request, so a change or removal applies at once. Sessions from before admin_email
// was saved can only be owners'.
$role = $authed ? (empty($_SESSION['admin_email']) ? 'owner' : cn_admin_role((string)$_SESSION['admin_email'])) : '';
if ($authed && $role === '') { $_SESSION = []; session_regenerate_id(true); $authed = false; }   // taken off the list
$viewer = $role === 'viewer';
/** Where a person's sign-in code is kept: owners share one (it goes to every owner inbox); everyone else has their own. */
function admin_code_file(string $em): string { return cn_admin_role($em) === 'owner' ? 'admin-code.json' : 'admin-code-' . substr(hash('sha256', 'cn|' . strtolower($em)), 0, 24) . '.json'; }

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
  if (!hash_equals($csrf, (string)($_POST['csrf'] ?? ''))) { flash('Your session expired. Please try again.', false); back(); }
  $do = $_POST['do'] ?? '';

  $resent = false;
  if ($do === 'resend_code' && !empty($_SESSION['code_email'])) { $_POST['email'] = $_SESSION['code_email']; $do = 'send_code'; $resent = true; }   // Joseph, 2026-12-26: one tap to send the code again
  if ($do === 'send_code') {
    $em = strtolower(trim((string)($_POST['email'] ?? '')));
    if (!filter_var($em, FILTER_VALIDATE_EMAIL)) { flash('Enter a valid email address.', false); back(); }
    $ip = $_SERVER['REMOTE_ADDR'] ?? '?';
    if (!cn_rate_ok('admin-code-ip:' . $ip, 6) || !cn_rate_ok('admin-code:' . $em, 5)) { flash('Too many code requests. Wait 15 minutes and try again.', false); back(); }
    if (($emRole = cn_admin_role($em)) !== '') {
      $code = str_pad((string)random_int(0, 999999), 6, '0', STR_PAD_LEFT);
      cn_write(admin_code_file($em), ['hash' => admin_code_hash($code), 'exp' => time() + 900, 'tries' => 0, 'email' => $em]);
      $spaced = substr($code, 0, 3) . ' ' . substr($code, 3);
      $body = "Your ClipNow admin sign-in code is:\n$spaced\n\nType it on the ClipNow Admin sign-in page. It works once and expires in 15 minutes.\n\n"
        . "If you didn't ask to sign in to ClipNow Admin, someone typed your email there. Nothing happens unless the code is entered.\n\nClipNow\n";
      foreach ($emRole === 'owner' ? cn_admin_emails() : [$em] as $to) cn_send_mail($to, 'ClipNow admin sign-in code: ' . $code, $body, 'Open ClipNow');   // only owners share codes
    }
    $_SESSION['code_email'] = $em;   // same screen either way, so this can't be used to find admin emails
    if ($resent) flash('A new code is on its way. Use the newest email: the earlier code no longer works.');
    back();
  }
  if ($do === 'reset_code') { unset($_SESSION['code_email']); back(); }
  if ($do === 'verify_code') {
    if (too_many_attempts()) { flash('Too many tries. Wait 15 minutes and try again.', false); back(); }
    $codeEm = (string)($_SESSION['code_email'] ?? ''); $codeRole = cn_admin_role($codeEm); $codeFile = admin_code_file($codeEm);
    $adminLock = cn_lock_open(CN_DATA . '/' . $codeFile);   // security (2026-11-23): one guess at a time; released when the request ends
    $c = cn_read($codeFile, []);
    $in = preg_replace('/\D/', '', (string)($_POST['code'] ?? ''));
    $ok = $c && $codeRole !== '' && ($codeRole === 'owner' || ($c['email'] ?? '') === $codeEm) && ($c['exp'] ?? 0) >= time() && ($c['tries'] ?? 9) < 5
      && strlen($in) === 6 && hash_equals((string)$c['hash'], admin_code_hash($in));
    if ($ok) {
      cn_write($codeFile, []);   // one use
      $adminEmail = $_SESSION['code_email'] ?? ''; session_regenerate_id(true); unset($_SESSION['code_email']); $_SESSION['admin_email'] = $adminEmail;
      $_SESSION['admin'] = true; $_SESSION['seen'] = time();
      back();
    }
    if ($c) { $c['tries'] = ($c['tries'] ?? 0) + 1; cn_write($codeFile, $c); }
    cn_sec('admin_code_bad', 'ClipNow admin');
    note_failed_attempt();
    flash('That code is not right or has expired. Check the newest email, or send a new code.', false); back();
  }

  if (!$authed) back();

  if ($do === 'logout') { $_SESSION = []; session_destroy(); header('Location: ./'); exit; }

  // View only (Partner): every change is refused here, whatever the form (2026-12-08).
  if ($viewer) { flash('This is a view-only account, so nothing was changed.', false); $rv = []; parse_str((string)parse_url((string)($_SERVER['HTTP_REFERER'] ?? ''), PHP_URL_QUERY), $rv); back(preg_replace('/[^a-z]/', '', (string)($rv['view'] ?? ''))); }

  if ($do === 'roles_save') {   // Admin users & roles (owners only)
    if ($role !== 'owner') { flash('Only the owners can change who has access.', false); back('settings'); }
    $me = strtolower((string)($_SESSION['admin_email'] ?? ''));
    $em = strtolower(trim((string)($_POST['email'] ?? ''))); $r = (string)($_POST['role'] ?? '');
    if (!filter_var($em, FILTER_VALIDATE_EMAIL)) { flash('Enter a valid email address.', false); back('settings'); }
    if (in_array($em, cn_admin_emails(), true)) { flash("$em is an owner (full access), so it isn't on this list.", false); back('settings'); }
    if ($r !== 'remove' && !isset(CN_ROLES[$r])) { flash('Pick a role.', false); back('settings'); }
    $m = cn_roles_update(function (&$u) use ($em, $r, $me) {
      if ($r === 'remove') { unset($u[$em]); return "$em can no longer sign in to either admin."; }
      $u[$em] = ['role' => $r, 'added' => $u[$em]['added'] ?? date('c'), 'by' => $me, 'changed' => date('c')];
      return "$em is now: " . CN_ROLES[$r] . ' (in ClipNow Admin and the App Planet USA admin).';
    });
    cn_log(['what' => 'admin role ' . $r, 'email' => $em, 'by' => $me]);
    flash($m, !str_starts_with($m, 'The server')); back('settings');
  }

  if ($do === 'r2_setup') {
    $err = cn_admin_r2_fields($cfg);
    if ($err !== '') { flash($err, false); back('settings'); }
    cn_save_config($cfg);
    [$ok, $lines] = cn_r2_setup();
    $cfg = cn_config(); $cfg['r2_ok'] = $ok; $cfg['r2_checked'] = time(); cn_save_config($cfg);
    flash(($ok ? 'Clip storage is ready. Members\' clips now sync across their devices. ' : 'Clip storage isn\'t working yet. ') . implode(' · ', $lines), $ok);
    back('settings');
  }
  if ($do === 'corporate_create') {
    try {
      $live = str_starts_with((string)$cfg['stripe_key'], 'sk_live') || str_starts_with((string)$cfg['stripe_key'], 'rk_live');
      // Reuse the Corporate product and $299.99 monthly price if an earlier try already made them.
      $prod = null; $price = null;
      foreach (cn_stripe('GET', '/v1/products', ['active' => 'true', 'limit' => 100])['data'] as $p) if (($p['metadata']['plan'] ?? '') === 'corporate') { $prod = $p; break; }
      if (!$prod) $prod = cn_stripe('POST', '/v1/products', ['name' => 'ClipNow Corporate', 'description' => 'Everything in Silver, Gold and Platinum, with unlimited campaigns.', 'metadata' => ['plan' => 'corporate'], 'tax_code' => 'txcd_10103000']);   // SaaS, personal use (Stripe Managed Payments requires a tax code)
      elseif (($prod['tax_code'] ?? '') !== 'txcd_10103000') $prod = cn_stripe('POST', '/v1/products/' . $prod['id'], ['tax_code' => 'txcd_10103000']);
      foreach (cn_stripe('GET', '/v1/prices', ['product' => $prod['id'], 'active' => 'true', 'limit' => 100])['data'] as $pr) if ((int)$pr['unit_amount'] === 29999 && ($pr['recurring']['interval'] ?? '') === 'month') { $price = $pr; break; }
      if (!$price) $price = cn_stripe('POST', '/v1/prices', ['product' => $prod['id'], 'unit_amount' => 29999, 'currency' => 'usd', 'recurring' => ['interval' => 'month'], 'nickname' => 'Corporate monthly', 'metadata' => ['plan' => 'corporate']]);
      $pl = cn_stripe('POST', '/v1/payment_links', ['line_items' => [['price' => $price['id'], 'quantity' => 1]], 'allow_promotion_codes' => 'true',
        'subscription_data' => ['metadata' => ['plan' => 'corporate']], 'metadata' => ['plan' => 'corporate'],
        'after_completion' => ['type' => 'redirect', 'redirect' => ['url' => CN_SITE . '/api/welcome.php?cs={CHECKOUT_SESSION_ID}']]], '2025-03-31.basil');   // Stripe Managed Payments needs this API version or newer
      $cfg['corporate_link'] = (string)$pl['url']; $cfg['corporate_price'] = $price['id']; $cfg['corporate_mode'] = $live ? 'live' : 'test';
      cn_save_config($cfg);
      flash('Corporate plan created in Stripe (' . ($live ? 'live' : 'test') . ' mode). The Corporate button on the pricing page now opens its checkout.');
    } catch (Throwable $ex) { flash('Stripe said: ' . $ex->getMessage(), false); }
    back('settings');
  }

  if (in_array($do, ['site_live', 'site_soon'], true)) {
    $ok = $do === 'site_live' ? @file_put_contents(cn_site_flag(), 'ClipNow is live since ' . date('c') . "\n") !== false : (!is_file(cn_site_flag()) || @unlink(cn_site_flag()));
    flash($ok ? ($do === 'site_live' ? 'ClipNow is live. Everyone sees the full site now.' : 'The coming-soon page is on. Visitors see it instead of the site.') : 'The server wouldn\'t let us change that file. Check the folder permissions.', $ok);
    back('site');
  }
  if ($do === 'kickstarter_save') {
    $u = trim((string)($_POST['kickstarter_url'] ?? ''));
    if ($u !== '' && !preg_match('#^https://(www\.)?kickstarter\.com/projects/[^\s"<>]+$#i', $u)) { flash('Paste the full Kickstarter link, starting with https://www.kickstarter.com/projects/', false); back('site'); }
    $cfg['kickstarter_url'] = $u; cn_save_config($cfg);
    flash($u === '' ? 'Kickstarter button removed from the coming-soon page.' : 'Saved. The coming-soon page now shows a "Follow us on Kickstarter" button.');
    back('site');
  }
  if ($do === 'preview_newlink') {
    $cfg['preview_key'] = bin2hex(random_bytes(12)); cn_save_config($cfg);
    flash('New tester link made. The old link no longer works for new people (anyone who already opened it keeps access on that browser).');
    back('site');
  }
  if (in_array($do, ['preview_on', 'preview_off'], true)) {
    $on = $do === 'preview_on';
    setcookie('cn_preview', $on ? '1' : '', ['expires' => $on ? time() + 365 * 86400 : time() - 3600, 'path' => '/', 'secure' => !empty($_SERVER['HTTPS']), 'httponly' => true, 'samesite' => 'Lax']);
    flash($on ? 'This browser now sees the full site, even while the coming-soon page is on.' : 'This browser now sees what visitors see.');
    back('site');
  }

  if ($do === 'aff_sync') {
    try { $r = cn_aff_sync(); flash("Checked Stripe: {$r['new']} new referrals, {$r['earned']} commissions earned, " . (int)($r['renewals'] ?? 0) . " influencer monthly payments, {$r['void']} voided."); }
    catch (Throwable $ex) { flash('Stripe said: ' . $ex->getMessage(), false); }
    back('affiliates');
  }
  if (in_array($do, ['aff_inf_on', 'aff_inf_off'], true)) {   // influencer partners: 6 months of revenue sharing (2026-11-29)
    $ok = cn_aff_set_influencer((string)($_POST['aff'] ?? ''), $do === 'aff_inf_on');
    flash($ok ? ($do === 'aff_inf_on' ? 'Influencer partner on: they now earn 100% of the first month, then ' . (int)(CN_INF_RATE * 100) . '% of every payment through month 6 of each customer they refer.' : 'Influencer partner off: new customers earn on the first payment only.') : 'That affiliate wasn\'t found.', $ok);
    back('affiliates');
  }
  if (in_array($do, ['aff_payout', 'aff_disable', 'aff_enable'], true)) {
    $aid = (string)($_POST['aff'] ?? '');
    $amt = (int)round((float)str_replace([',', '$'], '', (string)($_POST['amount'] ?? '0')) * 100);
    if ($do === 'aff_payout' && $amt < 1) { flash('Enter the amount you paid.', false); back('affiliates'); }
    $ok = cn_locked('affiliates.json', function (&$d) use ($aid, $do, $amt) {
      if (!isset($d['by_id'][$aid])) return false;
      if ($do === 'aff_payout') { $d['by_id'][$aid]['paid_cents'] = (int)($d['by_id'][$aid]['paid_cents'] ?? 0) + $amt; $d['by_id'][$aid]['payouts'][] = ['cents' => $amt, 'at' => time()]; }
      else $d['by_id'][$aid]['status'] = $do === 'aff_disable' ? 'disabled' : 'active';
      return true;
    });
    flash($ok ? ['aff_payout' => 'Payout recorded.', 'aff_disable' => 'Affiliate closed. Their link stops earning.', 'aff_enable' => 'Affiliate reopened.'][$do] : 'That affiliate wasn\'t found.', $ok);
    back('affiliates');
  }

  /* Results wall (2026-11-29): approve, hide or delete members' results; add ones collected elsewhere (with permission). */
  if ($do === 'wall_add') {
    [$row, $err] = cn_wall_row($_POST);
    if (!$row) { flash($err, false); back('wall'); }
    cn_wall_update(function (array &$l) use ($row) { $l[] = $row + ['id' => 'w' . bin2hex(random_bytes(6)), 'email' => '', 'source' => 'admin', 'status' => 'approved', 'created' => time(), 'approved_at' => time()]; });
    flash('Result added to the wall.'); back('wall');
  }
  if (in_array($do, ['wall_approve', 'wall_hide', 'wall_delete'], true)) {
    $wid = (string)($_POST['wid'] ?? '');
    $ok = cn_wall_update(function (array &$l) use ($wid, $do) {
      foreach ($l as $i => &$r) {
        if ($r['id'] !== $wid) continue;
        if ($do === 'wall_delete') { unset($l[$i]); return true; }
        $r['status'] = $do === 'wall_approve' ? 'approved' : 'hidden';
        if ($do === 'wall_approve') $r['approved_at'] = time();
        return true;
      }
      return false;
    });
    flash($ok ? ['wall_approve' => 'Approved: it shows on the wall.', 'wall_hide' => 'Hidden from the wall.', 'wall_delete' => 'Deleted.'][$do] : 'That result wasn\'t found.', $ok);
    back('wall');
  }

  if ($do === 'trending_run') {
    if ((string)($cfg['anthropic_key'] ?? '') === '') { flash('Add your Anthropic API key in Settings first.', false); back('settings'); }
    $t = cn_trending_run();
    flash($t['error'] !== '' ? 'The search didn\'t work: ' . $t['error'] : 'Found ' . count($t['items']) . ' campaigns (cost about $' . $t['cost_usd'] . ').', $t['error'] === '');
    back('campaigns');
  }

  if (in_array($do, ['camp_hide', 'camp_show', 'camp_delete', 'camp_clear_reports'], true)) {
    $cid = (string)($_POST['camp'] ?? '');
    $c = cn_camp_load($cid);
    if (!$c) { flash('That campaign no longer exists.', false); back('campaigns'); }
    if ($do === 'camp_delete') {
      foreach ($c['submissions'] as $sub) if (($sub['shot'] ?? '') !== '') @unlink(cn_dir('campaign-shots') . '/' . basename($sub['shot']));
      if (!empty($c['image'])) @unlink(cn_dir('campaign-images') . '/' . basename($c['image']));
      if (!empty($c['clip'])) @unlink(cn_dir('campaign-images') . '/' . basename($c['clip']));
      @unlink(cn_camp_file($cid));
      cn_camp_log(['event' => 'deleted by admin', 'id' => $cid, 'title' => $c['title'], 'email' => $c['owner']]);
      flash('Deleted "' . $c['title'] . '" and its screenshots.');
    } else {
      cn_camp_update($cid, function (&$c) use ($do) {
        if ($do === 'camp_hide') $c['hidden'] = true;
        if ($do === 'camp_show') $c['hidden'] = false;
        if ($do === 'camp_clear_reports') $c['reports'] = [];
      });
      cn_camp_log(['event' => $do, 'id' => $cid, 'title' => $c['title']]);
      flash(['camp_hide' => 'Hidden. Only its creator can still see it.', 'camp_show' => 'It\'s visible to Platinum members again.', 'camp_clear_reports' => 'Reports cleared.'][$do]);
    }
    back('campaigns');
  }

  if ($do === 'send') {
    try {
      $s = cn_stripe('GET', '/v1/subscriptions/' . rawurlencode((string)$_POST['sub']), ['expand' => ['customer', 'latest_invoice']]);
      $sub = cn_shape($s);
      if (!$sub['late']) { flash("That membership isn't late any more, so no notice was sent."); back(); }
      [$ok, $msg] = cn_send_notice($sub, 'manual');
      flash($msg, $ok);
    } catch (Throwable $ex) { flash($ex->getMessage(), false); }
    back();
  }

  if ($do === 'send_all') {
    try {
      $sent = 0; $failed = 0;
      foreach (cn_subscriptions() as $sub) if ($sub['late']) { [$ok] = cn_send_notice($sub, 'manual'); $ok ? $sent++ : $failed++; }
      flash("Sent $sent notice" . ($sent === 1 ? '' : 's') . ($failed ? ", $failed failed (see Notice log)" : '') . '.', !$failed);
    } catch (Throwable $ex) { flash($ex->getMessage(), false); }
    back();
  }

  if ($do === 'run_auto') {
    try {
      $r = cn_run_auto(cn_subscriptions(), true);
      flash("Checked {$r['checked']} late membership(s): {$r['sent']} notice(s) were due and sent"
        . ($r['failed'] ? ", {$r['failed']} failed" : '')
        . ($r['no_email'] ? ", {$r['no_email']} skipped because Stripe has no email for them" : '') . '.', !$r['failed']);
    } catch (Throwable $ex) { flash($ex->getMessage(), false); }
    back('log');
  }

  if ($do === 'make_code') {
    $note = trim((string)($_POST['note'] ?? ''));
    try {
      $p = cn_create_family_code($note, 0); // single use, never expires
      $_SESSION['new_code'] = ['code' => $p['code'], 'note' => $note, 'expires' => (int)($p['expires_at'] ?? 0)];
      flash("New code {$p['code']} is ready. It works once.");
    } catch (Throwable $ex) { flash($ex->getMessage(), false); }
    back('codes');
  }

  if ($do === 'make_promo') {
    $note = trim((string)($_POST['note'] ?? '')); $pct = (int)($_POST['pct'] ?? 0);
    try {
      $p = cn_create_promo_code($pct, $note);
      $_SESSION['new_promo'] = ['code' => $p['code'], 'note' => $note, 'pct' => $pct];
      flash("New $pct% code {$p['code']} is ready. It works once.");
    } catch (Throwable $ex) { flash($ex->getMessage(), false); }
    back('promo');
  }

  if (in_array($do, ['code_off', 'code_on', 'code_delete'], true)) {
    $codeView = ($_POST['from'] ?? '') === 'promo' ? 'promo' : 'codes';
    try {
      $id = (string)($_POST['promo'] ?? '');
      if (!preg_match('/^promo_\w+$/', $id)) throw new RuntimeException('Unknown code.');
      $p = cn_stripe('GET', '/v1/promotion_codes/' . $id);
      if (!in_array($p['metadata']['purpose'] ?? '', ['family', 'promo'], true)) throw new RuntimeException('That isn\'t a code made in this portal.');
      if ($do === 'code_on') {
        if ((int)$p['times_redeemed'] >= (int)($p['max_redemptions'] ?? PHP_INT_MAX)) throw new RuntimeException("{$p['code']} has already been used, so it can't be turned back on.");
        cn_stripe('POST', '/v1/promotion_codes/' . $id, ['active' => 'true']);
        flash("Code {$p['code']} is turned on again and can be used once.");
      } else {
        // Stripe never deletes promotion codes, so "delete" turns it off for good and hides it here.
        if (!empty($p['active'])) cn_stripe('POST', '/v1/promotion_codes/' . $id, ['active' => 'false']);
        if ($do === 'code_delete') {
          $hidden = cn_read('deleted-codes.json', []);
          $hidden[$id] = ['code' => $p['code'], 'at' => time()];
          cn_write('deleted-codes.json', $hidden);
          flash("Code {$p['code']} is deleted. It can't be used" . ((int)$p['times_redeemed'] ? '; whoever already used it keeps their membership.' : '.'));
        } else {
          flash("Code {$p['code']} is turned off and can't be used.");
        }
      }
    } catch (Throwable $ex) { flash($ex->getMessage(), false); }
    back($codeView);
  }

  if ($do === 'settings') {
    $key = trim((string)($_POST['stripe_key'] ?? ''));
    if ($key !== '') {
      if (!preg_match('/^(sk|rk)_(live|test)_[A-Za-z0-9]+$/', $key)) { flash('That doesn\'t look like a Stripe secret or restricted key (it starts with sk_ or rk_).', false); back('settings'); }
      $cfg['stripe_key'] = $key;
    }
    $up = trim((string)($_POST['uploadpost_key'] ?? ''));
    if ($up !== '') {
      if (strlen($up) < 20 || strlen($up) > 4096 || preg_match('/\s/', $up)) { flash('That doesn\'t look like an Upload-Post API key. Copy it again from Upload-Post → API Keys.', false); back('settings'); }
      $cfg['uploadpost_key'] = $up;
    }
    $ak = trim((string)($_POST['anthropic_key'] ?? ''));
    if ($ak !== '') {
      if (!str_starts_with($ak, 'sk-ant-') || strlen($ak) > 400 || preg_match('/\s/', $ak)) { flash('That doesn\'t look like an Anthropic API key. It starts with sk-ant-. Copy it again from the Anthropic Console → API Keys.', false); back('settings'); }
      $cfg['anthropic_key'] = $ak;
    }
    if (!empty($_POST['anthropic_key_remove'])) $cfg['anthropic_key'] = '';
    $rk = trim((string)($_POST['resend_key'] ?? ''));
    if ($rk !== '') {
      if (!str_starts_with($rk, 're_') || strlen($rk) > 200 || preg_match('/\s/', $rk)) { flash('That doesn\'t look like a Resend API key. It starts with re_. Copy it again from Resend → API Keys.', false); back('settings'); }
      $cfg['resend_key'] = $rk;
    }
    if (!empty($_POST['resend_key_remove'])) $cfg['resend_key'] = '';
    $err = cn_admin_r2_fields($cfg);
    if ($err !== '') { flash($err, false); back('settings'); }
    foreach (['from_email', 'reply_to'] as $f) {
      $v = trim((string)($_POST[$f] ?? ''));
      if ($v !== '' && !filter_var($v, FILTER_VALIDATE_EMAIL)) { flash("“$v” isn't a valid email address.", false); back('settings'); }
      $cfg[$f] = $v;
    }
    if ($cfg['from_email'] === '') { flash('The From address is required.', false); back('settings'); }
    $cfg['from_name'] = trim((string)($_POST['from_name'] ?? '')) ?: CN_BRAND;
    $cfg['auto_notices'] = !empty($_POST['auto_notices']);
    $days = array_values(array_unique(array_map('intval', array_filter(array_map('trim', explode(',', (string)($_POST['schedule'] ?? ''))), 'is_numeric'))));
    sort($days);
    if (!$days || min($days) < 0 || max($days) > 60 || count($days) > 10) { flash('Schedule: enter up to 10 day numbers between 0 and 60, like 0, 3, 7.', false); back('settings'); }
    $cfg['schedule'] = $days;
    $ems = array_values(array_unique(array_filter(array_map(fn($x) => strtolower(trim($x)), preg_split('/[\s,;]+/', (string)($_POST['admin_emails'] ?? ''))), fn($x) => filter_var($x, FILTER_VALIDATE_EMAIL))));
    if (!$ems) { flash('Keep at least one admin email, or nobody could sign in.', false); back('settings'); }
    if ($role === 'owner' && !in_array($_SESSION['admin_email'] ?? '', $ems, true) && !empty($_SESSION['admin_email'])) { flash('Your own email (' . $_SESSION['admin_email'] . ') has to stay on the admin list.', false); back('settings'); }
    $cfg['admin_emails'] = $ems;
    cn_save_config($cfg);
    flash('Settings saved.'); back('settings');
  }

  if ($do === 'test_email') {
    $to = trim((string)($_POST['to'] ?? ''));
    if (!filter_var($to, FILTER_VALIDATE_EMAIL)) { flash('Enter a valid email address for the test.', false); back('settings'); }
    $sample = ['id' => 'sub_TEST', 'customer_id' => 'cus_TEST', 'name' => 'Sample Customer', 'email' => $to, 'plan' => 'Gold', 'due_cents' => 1999, 'cents' => 1999, 'currency' => 'USD'];
    [$subject, $body] = cn_notice_email($sample);
    $ok = cn_send_mail($to, '[Test] ' . $subject, "This is a test of the late-payment notice. The link below won't work for a real account.\n\n" . $body);
    flash($ok ? "Test notice sent to $to. Check the inbox and the spam folder." : "The server couldn't send to $to.", $ok);
    back('settings');
  }
  back();
}

$view = $_GET['view'] ?? 'subs';
if ($viewer && $view === 'settings') $view = 'subs';   // keys and sign-in settings: not for view-only accounts
if ($authed && $view === 'site' && isset($_GET['export'])) {
  header('Content-Type: text/csv; charset=utf-8');
  header('Content-Disposition: attachment; filename="clipnow-launch-list-' . date('Y-m-d') . '.csv"');
  echo "email,joined\n";
  foreach (cn_waitlist() as $em => $t) echo '"' . str_replace('"', '""', (string)$em) . '",' . date('Y-m-d H:i', (int)$t) . "\n";
  exit;
}
?><!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>ClipNow Admin</title>
<style>
  :root{--bg:#0B0D0B;--card:#141714;--card-2:#181C18;--line:#242923;--text:#E9EDE9;--muted:#96A096;--faint:#6B756B;--green:#31C971;--green-deep:#0F3B23;--warn:#E8B04A;--warn-deep:#3A2C10;--red:#F0706A;--red-deep:#3D1714;--blue:#7DB4F0;--blue-deep:#13283F;
    --sans:-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;--mono:Consolas,'SF Mono',Menlo,monospace;--serif:Georgia,'Times New Roman',serif}
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--text);font:15px/1.55 var(--sans);-webkit-font-smoothing:antialiased}
  a{color:var(--green)}
  .wrap{max-width:1240px;margin:0 auto;padding:24px 16px 60px}
  header{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin-bottom:22px}
  .mark{width:30px;height:30px;border-radius:8px;background:var(--green);color:#06230F;display:grid;place-items:center;font:700 13px var(--mono)}
  header h1{font:400 22px var(--serif);margin:0;flex:1}
  nav{display:flex;gap:4px;flex-wrap:wrap}
  nav a,.btn{display:inline-block;border:1px solid var(--line);background:var(--card);color:var(--text);border-radius:9px;padding:7px 13px;text-decoration:none;font:inherit;font-size:14px;cursor:pointer}
  nav a.on{border-color:var(--green);color:var(--green)}
  .btn.go{background:var(--green);border-color:var(--green);color:#06230F;font-weight:600}
  .btn.warn{border-color:var(--warn);color:var(--warn);background:transparent}
  .btn:disabled{opacity:.5;cursor:default}
  form.inline{display:inline}
  .flash{border-radius:10px;padding:11px 14px;margin-bottom:18px;border:1px solid var(--green);background:var(--green-deep)}
  .flash.bad{border-color:var(--red);background:var(--red-deep)}
  .stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-bottom:20px}
  .stat{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
  .stat b{display:block;font:500 26px var(--mono);font-variant-numeric:tabular-nums}
  .stat span{color:var(--muted);font-size:13px}
  .stat.late{border-color:var(--warn)} .stat.late b{color:var(--warn)}
  .bar{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:12px}
  .bar input[type=search]{flex:1;min-width:200px}
  input,select{background:var(--card-2);border:1px solid var(--line);color:var(--text);border-radius:9px;padding:8px 11px;font:inherit;font-size:14px;width:100%}
  .chips{display:flex;gap:6px;flex-wrap:wrap}
  .chips button{background:transparent;border:1px solid var(--line);color:var(--muted);border-radius:999px;padding:5px 12px;font:12.5px var(--mono);cursor:pointer}
  .chips button.on{border-color:var(--green);color:var(--green)}
  .card{background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden}
  .scroll{overflow-x:auto}
  table{width:100%;border-collapse:collapse;font-size:14px}
  th{text-align:left;font:500 11.5px var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--faint);padding:11px 12px;border-bottom:1px solid var(--line);white-space:nowrap}
  td{padding:11px 12px;border-bottom:1px solid var(--line);vertical-align:top}
  tr:last-child td{border-bottom:0}
  td.num{font-family:var(--mono);font-variant-numeric:tabular-nums;white-space:nowrap}
  .who b{display:block;font-weight:600}
  .who span,.sub{color:var(--muted);font-size:12.5px}
  .badge{display:inline-block;font:12px var(--mono);border-radius:999px;padding:2px 9px;white-space:nowrap}
  .s-active{background:var(--green-deep);color:var(--green)}
  .s-trialing{background:var(--blue-deep);color:var(--blue)}
  .s-past_due,.s-unpaid{background:var(--warn-deep);color:var(--warn)}
  .s-canceled,.s-incomplete_expired{background:#222;color:var(--faint)}
  .s-incomplete,.s-paused{background:#2a2a2a;color:var(--muted)}
  .empty{padding:40px 20px;text-align:center;color:var(--muted)}
  .panel{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:22px;margin-bottom:18px}
  .panel h2{font:400 19px var(--serif);margin:0 0 4px}
  .panel p{color:var(--muted);margin:0 0 14px}
  .grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}
  label{display:block;font-size:13px;color:var(--muted);margin-bottom:5px}
  .check{display:flex;gap:10px;align-items:center;color:var(--text);font-size:15px}
  .check input{width:auto}
  pre{white-space:pre-wrap;background:var(--card-2);border:1px solid var(--line);border-radius:10px;padding:14px;font:13px/1.55 var(--mono);color:var(--muted);margin:0}
  .login{max-width:360px;margin:12vh auto}
  @media (max-width:720px){
    th.hide-sm,td.hide-sm{display:none}
    table.members thead{display:none}
    table.members,table.members tbody,table.members tr,table.members td{display:block}
    table.members tr{display:grid;grid-template-columns:1fr auto;gap:4px 12px;padding:14px;border-bottom:1px solid var(--line)}
    table.members tr[hidden]{display:none}
    table.members td{padding:0;border:0}
    table.members td.hide-sm{display:none}
    table.members td.who{grid-column:1/-1}
    table.members td.acts{grid-column:1/-1;margin-top:8px}
    table.members td.ncol::before{content:"Notices ";color:var(--faint);font-size:12px}
  }
  /* Sales by month chart (colors checked for colorblind readers against this dark card) */
  .sc{padding:16px 18px 14px;margin-bottom:20px;overflow:visible;--sc1:#00a888;--sc2:#d28e05;--sc3:#338ced;--sc4:#e24d8b;--sc0:#8a8f8a}
  .sc-head{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}.sc-head h2{margin:0;font-size:17px}
  .sc-legend{display:flex;flex-wrap:wrap;gap:6px 16px;margin:10px 0 4px;font-size:13px;color:var(--muted)}
  .sc-legend span{display:inline-flex;align-items:center;gap:7px}.sc-legend i{width:11px;height:11px;border-radius:3px;display:inline-block}
  .sc-wrap{position:relative}.sc-svg{width:100%;height:auto;display:block;overflow:visible}
  .sc-grid{stroke:var(--line);stroke-width:1}.sc-base{stroke:var(--faint)}
  .sc-ax{fill:var(--muted);font-size:12px}.sc-now{fill:var(--text);font-weight:700}
  .sc-tot{fill:var(--text);font-size:12px;font-weight:600}.sc-peak{font-weight:800}
  .sc-s1{fill:var(--sc1);background:var(--sc1)}.sc-s2{fill:var(--sc2);background:var(--sc2)}.sc-s3{fill:var(--sc3);background:var(--sc3)}.sc-s4{fill:var(--sc4);background:var(--sc4)}.sc-s0{fill:var(--sc0);background:var(--sc0)}
  .sc-hit{fill:transparent;outline:none}.sc-hit:hover,.sc-hit:focus{fill:var(--text);fill-opacity:.06}
  .sc-tip{position:absolute;z-index:5;pointer-events:none;min-width:170px;padding:9px 12px;border-radius:10px;background:#0b0d0b;border:1px solid var(--green-deep);color:var(--text);font-size:13px;line-height:1.5;box-shadow:0 8px 24px rgba(0,0,0,.45)}
  .sc-tip b{display:block;margin-bottom:2px}.sc-tip div{display:flex;justify-content:space-between;gap:14px}.sc-tip i{width:9px;height:9px;border-radius:2px;display:inline-block;margin-right:6px}.sc-tip .t{border-top:1px solid var(--line);margin-top:4px;padding-top:4px;font-weight:700}
  .sc-empty{position:absolute;inset:0 0 26px 58px;display:flex;align-items:center;justify-content:center;margin:0;color:var(--muted);font-size:14px;text-align:center}
  .sc-table{margin-top:8px}.sc-table summary{cursor:pointer;font-size:13px;color:var(--muted)}.sc-table table{margin-top:8px}
  @media (max-width:560px){.sc-ax,.sc-tot{font-size:21px}.sc-tot{font-size:20px}.sc-empty{inset:0 0 14% 12%;font-size:13px}}
  @media (forced-colors:active){.sc-svg rect,.sc-svg path{stroke:CanvasText}}
</style>
</head>
<body>
<div class="wrap">
<?php if (!$authed): ?>
  <div class="login panel">
    <div style="display:flex;gap:10px;align-items:center;margin-bottom:16px"><div class="mark">CN</div><h1 style="font:400 22px var(--serif);margin:0">ClipNow Admin</h1></div>
    <?php if ($flash): ?><div class="flash <?= $flash[1] ? '' : 'bad' ?>"><?= e($flash[0]) ?></div><?php endif; ?>
    <?php if (empty($_SESSION['code_email'])): ?>
    <form method="post">
      <input type="hidden" name="csrf" value="<?= e($csrf) ?>"><input type="hidden" name="do" value="send_code">
      <label for="em">Admin email</label>
      <p style="margin:0 0 8px;font-size:13px">We'll email you a 6-digit sign-in code. No password needed.</p>
      <input id="em" type="email" name="email" autocomplete="email" required autofocus>
      <p style="margin:14px 0 0"><button class="btn go" style="width:100%">Email Me a Code</button></p>
    </form>
    <?php else: ?>
    <div class="flash codemsg"><b>Check your email.</b> If <?= e($_SESSION['code_email']) ?> has ClipNow admin access, a 6-digit code is on its way from helpdesk@clipnow.vip. Type it here to sign in on this device.
      <small style="display:block;margin-top:6px;opacity:.85">Owner codes go to both owner inboxes.</small></div>
    <form method="post">
      <input type="hidden" name="csrf" value="<?= e($csrf) ?>"><input type="hidden" name="do" value="verify_code">
      <label for="cd">Enter your code</label>
      <input id="cd" type="text" name="code" inputmode="numeric" autocomplete="one-time-code" pattern="[0-9 ]{6,7}" maxlength="7" required autofocus>
      <p style="margin:14px 0 0"><button class="btn go" style="width:100%">Sign In</button></p>
    </form>
    <form method="post" style="margin-top:10px"><input type="hidden" name="csrf" value="<?= e($csrf) ?>"><input type="hidden" name="do" value="resend_code">
      <button class="btn" style="width:100%">Didn't get it? Send the code again</button></form>
    <form method="post" style="margin-top:8px"><input type="hidden" name="csrf" value="<?= e($csrf) ?>"><input type="hidden" name="do" value="reset_code">
      <button class="btn" style="width:100%;background:none">Use a different email</button></form>
    <p style="margin:10px 0 0;font-size:12px;opacity:.8">Codes can take a minute. Check your spam or junk folder too.</p>
    <?php endif; ?>
  </div>
<?php else: ?>
  <header>
    <div class="mark">CN</div><h1>ClipNow Admin</h1>
    <a class="btn go" href="sso.php?go=appplanet" title="Open the App Planet USA admin, already signed in">Switch to App Planet ↗</a>
    <nav style="flex-basis:100%">
      <a href="./" class="<?= $view === 'subs' ? 'on' : '' ?>">Subscriptions</a>
      <a href="?view=codes" class="<?= $view === 'codes' ? 'on' : '' ?>">Family codes</a>
      <a href="?view=promo" class="<?= $view === 'promo' ? 'on' : '' ?>">Promo codes</a>
      <a href="?view=campaigns" class="<?= $view === 'campaigns' ? 'on' : '' ?>">Campaigns</a>
      <a href="?view=affiliates" class="<?= $view === 'affiliates' ? 'on' : '' ?>">Affiliates</a>
      <a href="?view=wall" class="<?= $view === 'wall' ? 'on' : '' ?>">Results wall<?php $wp = count(array_filter(cn_wall_all(), fn($r) => ($r['status'] ?? '') === 'pending')); echo $wp ? ' (' . $wp . ')' : ''; ?></a>
      <a href="?view=traffic" class="<?= $view === 'traffic' ? 'on' : '' ?>">Traffic</a>
      <a href="?view=site" class="<?= $view === 'site' ? 'on' : '' ?>">Site status</a>
      <a href="?view=log" class="<?= $view === 'log' ? 'on' : '' ?>">Notice log</a>
      <a href="/studio" target="_blank" rel="noopener" title="Open the ClipNow Studio in a new tab">ClipNow Studio ↗</a>
      <?php if (!$viewer): ?><a href="?view=settings" class="<?= $view === 'settings' ? 'on' : '' ?>">Settings</a><?php endif; ?>
      <form method="post" class="inline keep"><input type="hidden" name="csrf" value="<?= e($csrf) ?>"><button class="btn" name="do" value="logout">Sign out</button></form>
    </nav>
  </header>
  <?php if ($flash): ?><div class="flash <?= $flash[1] ? '' : 'bad' ?>"><?= e($flash[0]) ?></div><?php endif; ?>
  <?php if ($viewer): ?><div class="flash viewonly"><b>View only.</b> You can look at everything here, but you can't save, change or delete anything.</div>
  <style>.wrap form[method="post"]:not(.keep){display:none!important}</style><?php endif; ?>
  <?php if (!cn_site_live() && $view !== 'site'): ?><div class="flash bad">The site is in coming-soon mode: visitors see the coming-soon page. <a href="?view=site">Site status</a></div><?php endif; ?>

<?php if ($view === 'subs'):
  $subs = []; $error = '';
  try { $subs = cn_subscriptions(); } catch (Throwable $ex) { $error = $ex->getMessage(); }
  $notices = cn_read('notices.json', []);
  $count = fn($st) => count(array_filter($subs, fn($s) => $s['status'] === $st));
  $late = array_values(array_filter($subs, fn($s) => $s['late']));
  $mrr = 0; foreach ($subs as $s) if ($s['status'] === 'active') $mrr += $s['interval'] === 'year' ? intdiv($s['cents'], 12) : $s['cents'];
  $test = $cfg['stripe_key'] !== '' && str_contains($cfg['stripe_key'], '_test_');
?>
  <?php if ($error): ?>
    <div class="flash bad"><?= e($error) ?><?php if ($cfg['stripe_key'] === ''): ?> <a href="?view=settings">Open Settings</a><?php endif; ?></div>
  <?php else: ?>
  <div class="stats">
    <div class="stat"><b><?= $count('active') ?></b><span>Active</span></div>
    <div class="stat"><b><?= $count('trialing') ?></b><span>On free trial</span></div>
    <div class="stat late"><b><?= count($late) ?></b><span>Late payments</span></div>
    <div class="stat"><b><?= $count('canceled') ?></b><span>Canceled</span></div>
    <div class="stat"><b><?= cn_money($mrr) ?></b><span>Monthly revenue (active)</span></div>
  </div>
  <?php if ($test): ?><p class="sub" style="margin:-8px 0 14px">Showing Stripe <b>test mode</b> data.</p><?php endif; ?>
  <?php try { echo cn_sales_chart(cn_sales_rows(isset($_GET['fresh']))); } catch (Throwable $ex) {
    if (str_contains($ex->getMessage(), 'invoice_read')) echo '<div class="card sc"><div class="sc-head"><h2>Sales by month</h2></div><p class="sub" style="font-size:14px;line-height:1.6;margin:10px 0 0">To show your sales chart, your Stripe key needs permission to read invoices. In Stripe, open <b>Developers → API keys</b>, click <b>⋯ → Edit</b> on your restricted key, set <b>Invoices</b> to <b>Read</b>, and save. Then reload this page (the chart appears right away; the key itself doesn’t change).</p></div>';
    else echo '<div class="flash bad">Couldn’t load the sales chart: ' . e($ex->getMessage()) . '</div>';
  } ?>
  <script>(function(){var w=document.querySelector(".sc-wrap");if(!w)return;var tip=w.querySelector(".sc-tip"),C={"Silver":1,"Gold":2,"Platinum":3,"Corporate":4};
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;"}[c]})}
  function show(el){var p=el.getAttribute("data-tip").split("|"),h="<b>"+esc(p[0])+"</b>";for(var i=1;i<p.length;i++){var k=p[i].split(":"),n=k[0],v="$"+k.slice(1).join(":");h+=(n==="Total"?"<div class=\"t\">":"<div>")+"<span>"+(n==="Total"?"":"<i class=\"sc-s"+(C[n]||0)+"\"></i>")+esc(n)+"</span><span>"+esc(v)+"</span></div>"}
  tip.innerHTML=h;tip.hidden=false;var r=el.getBoundingClientRect(),o=w.getBoundingClientRect(),x=r.right-o.left+6;if(x+tip.offsetWidth>o.width)x=r.left-o.left-tip.offsetWidth-6;tip.style.left=Math.max(0,x)+"px";tip.style.top="0px"}
  w.querySelectorAll(".sc-hit").forEach(function(el){el.addEventListener("mouseenter",function(){show(el)});el.addEventListener("focus",function(){show(el)});el.addEventListener("mouseleave",function(){tip.hidden=true});el.addEventListener("blur",function(){tip.hidden=true})});})();</script>

  <div class="bar">
    <input type="search" id="q" placeholder="Search name, email or plan">
    <div class="chips" id="chips">
      <button data-f="all" class="on">All <?= count($subs) ?></button>
      <button data-f="active">Active</button><button data-f="trialing">Trial</button>
      <button data-f="late">Late <?= count($late) ?></button><button data-f="canceled">Canceled</button>
    </div>
    <?php if ($late): ?>
    <form method="post" class="inline" onsubmit="return confirm('Email all <?= count($late) ?> late member(s) now?')">
      <input type="hidden" name="csrf" value="<?= e($csrf) ?>"><button class="btn warn" name="do" value="send_all">Notify all late (<?= count($late) ?>)</button>
    </form>
    <?php endif; ?>
  </div>

  <div class="card"><div class="scroll">
  <?php if (!$subs): ?>
    <div class="empty">No subscriptions in Stripe yet. They'll show up here as soon as someone signs up through a Stripe Payment Link.</div>
  <?php else: ?>
  <table class="members">
    <thead><tr><th>Member</th><th>Plan</th><th>Status</th><th class="hide-sm">Started</th><th class="hide-sm">Next bill</th><th>Notices</th><th></th></tr></thead>
    <tbody id="rows">
    <?php foreach ($subs as $s):
      $n = $notices[$s['id']]['sent'] ?? [];
      $label = ['active' => 'Active', 'trialing' => 'Trial', 'past_due' => 'Past due', 'unpaid' => 'Unpaid', 'canceled' => 'Canceled', 'incomplete' => 'Incomplete', 'incomplete_expired' => 'Expired', 'paused' => 'Paused'][$s['status']] ?? $s['status'];
      $dash = 'https://dashboard.stripe.com/' . ($s['livemode'] ? '' : 'test/') . 'subscriptions/' . rawurlencode($s['id']);
      $filter = $s['late'] ? 'late' : $s['status'];
    ?>
      <tr data-f="<?= e($filter) ?>" data-q="<?= e(strtolower($s['name'] . ' ' . $s['email'] . ' ' . $s['plan'])) ?>">
        <td class="who"><b><?= e($s['name'] ?: '(no name)') ?></b><span><?= e($s['email'] ?: 'no email') ?></span></td>
        <td><?= e($s['plan']) ?><div class="sub num"><?= $s['cents'] === 0 && $s['coupon'] ? 'Free' : cn_money($s['cents'], $s['currency']) . '/' . ($s['interval'] === 'year' ? 'yr' : 'mo') ?></div>
          <?php if ($s['coupon']): ?><div class="sub"><?= e($s['coupon']) ?></div><?php endif; ?></td>
        <td><span class="badge s-<?= e($s['status']) ?>"><?= e($label) ?></span>
          <?php if ($s['late']): ?><div class="sub">Owes <?= cn_money($s['due_cents'], $s['currency']) ?><?= $s['late_since'] ? ' since ' . day($s['late_since']) : '' ?></div><?php endif; ?>
          <?php if ($s['cancel_at_end'] && $s['status'] !== 'canceled'): ?><div class="sub">Cancels <?= day($s['period_end']) ?></div><?php endif; ?>
          <?php if ($s['status'] === 'trialing'): ?><div class="sub">Trial ends <?= day($s['trial_end']) ?></div><?php endif; ?>
        </td>
        <td class="hide-sm num"><?= day($s['created']) ?></td>
        <td class="hide-sm num"><?= $s['status'] === 'canceled' ? 'Ended ' . day($s['canceled_at']) : day($s['period_end']) ?></td>
        <td class="num ncol"><?= count($n) ?><?php if ($n): ?><div class="sub">last <?= day(end($n)) ?></div><?php endif; ?></td>
        <td class="acts" style="white-space:nowrap">
          <?php if ($s['late']): ?>
          <form method="post" class="inline"><input type="hidden" name="csrf" value="<?= e($csrf) ?>"><input type="hidden" name="sub" value="<?= e($s['id']) ?>"><button class="btn warn" name="do" value="send" <?= $s['email'] ? '' : 'disabled title="No email on file"' ?>>Send notice</button></form>
          <?php endif; ?>
          <a class="btn" href="<?= e($dash) ?>" target="_blank" rel="noopener">Stripe</a>
        </td>
      </tr>
    <?php endforeach; ?>
    </tbody>
  </table>
  <div class="empty" id="none" hidden>No memberships match.</div>
  <?php endif; ?>
  </div></div>
  <?php endif; ?>
  <script>
  (function(){
    var q=document.getElementById('q'), chips=document.getElementById('chips'), f='all';
    if(!q) return;
    function apply(){ var t=q.value.trim().toLowerCase(), shown=0;
      document.querySelectorAll('#rows tr').forEach(function(r){ var ok=(f==='all'||r.dataset.f===f)&&(!t||r.dataset.q.indexOf(t)>-1); r.hidden=!ok; if(ok) shown++; });
      var n=document.getElementById('none'); if(n) n.hidden=shown>0; }
    q.addEventListener('input',apply);
    chips.addEventListener('click',function(e){ var b=e.target.closest('button'); if(!b) return; f=b.dataset.f;
      chips.querySelectorAll('button').forEach(function(x){x.classList.toggle('on',x===b);}); apply(); });
  })();
  </script>

<?php elseif ($view === 'codes'):
  $codes = []; $link = ''; $error = '';
  try { $link = cn_family_link(); $codes = cn_family_codes(cn_subscriptions()); } catch (Throwable $ex) { $error = $ex->getMessage(); }
  $hidden = cn_read('deleted-codes.json', []);
  $codes = array_values(array_filter($codes, fn($c) => !isset($hidden[$c['id']])));
  $new = $_SESSION['new_code'] ?? null; unset($_SESSION['new_code']);
  $signup = $link ?: CN_SITE . '/#pricing';
  $unused = count(array_filter($codes, fn($c) => $c['status'] === 'unused'));
  $usedN = count(array_filter($codes, fn($c) => $c['status'] === 'used'));
?>
  <?php if ($error): ?><div class="flash bad"><?= e($error) ?></div><?php endif; ?>
  <?php if ($new):
    $msg = "Here's free ClipNow Platinum for you. Sign up here: $signup and tap \"Add promotion code\", then enter {$new['code']}. It works once"
      . ($new['expires'] ? ' and expires ' . date('M j, Y', $new['expires']) : '') . '. No card needed.'; ?>
  <div class="panel" style="border-color:var(--green)">
    <h2>Your new code</h2>
    <p><?= $new['note'] !== '' ? 'For ' . e($new['note']) . '. ' : '' ?>Free Platinum, no monthly charge. Works one time<?= $new['expires'] ? ', until ' . e(date('M j, Y', $new['expires'])) : '' ?>.</p>
    <div class="bar" style="margin:0 0 14px">
      <code id="newCode" style="font:600 30px var(--mono);letter-spacing:.06em;color:var(--green);background:var(--card-2);border:1px solid var(--line);border-radius:10px;padding:8px 16px"><?= e($new['code']) ?></code>
      <button class="btn" type="button" data-copy="newCode">Copy code</button>
    </div>
    <label for="shareMsg">Message to send</label>
    <textarea id="shareMsg" rows="3" readonly style="width:100%;background:var(--card-2);border:1px solid var(--line);color:var(--text);border-radius:9px;padding:10px 12px;font:inherit;resize:vertical"><?= e($msg) ?></textarea>
    <p style="margin:10px 0 0"><button class="btn" type="button" data-copy="shareMsg">Copy message</button></p>
  </div>
  <?php endif; ?>

  <div class="panel">
    <h2>Make a family code</h2>
    <p>Every code works one time only and never expires. It gives one person free Platinum forever. They sign up with the family link<?= $link ? '' : ' (not set up in Stripe yet, so they\'d use the Platinum button on the site, which asks for a card)' ?>, enter the code, and pay $0.</p>
    <form method="post" class="grid2" style="align-items:end">
      <input type="hidden" name="csrf" value="<?= e($csrf) ?>"><input type="hidden" name="do" value="make_code">
      <div><label for="note">Who is it for? (only you see this)</label><input id="note" name="note" maxlength="200" placeholder="e.g. Mom, cousin Dee"></div>
      <div><button class="btn go" <?= $error ? 'disabled' : '' ?>>Generate one-time code</button></div>
    </form>
    <?php if ($link): ?><p style="margin:14px 0 0">Family sign-up link (no card needed): <a href="<?= e($link) ?>" target="_blank" rel="noopener" style="overflow-wrap:anywhere"><?= e($link) ?></a></p><?php endif; ?>
  </div>

  <div class="stats">
    <div class="stat"><b><?= $unused ?></b><span>Unused codes</span></div>
    <div class="stat"><b><?= $usedN ?></b><span>Used</span></div>
    <div class="stat"><b><?= count($codes) ?></b><span>All codes</span></div>
  </div>
  <div class="card"><div class="scroll">
  <?php if (!$codes): ?><div class="empty">No family codes yet.</div><?php else: ?>
  <table class="members"><thead><tr><th>Code</th><th>For</th><th>Status</th><th class="hide-sm">Made</th><th></th></tr></thead><tbody>
  <?php foreach ($codes as $c):
    $badge = ['unused' => ['s-trialing', 'Unused'], 'used' => ['s-active', 'Used'], 'expired' => ['s-canceled', 'Expired'], 'off' => ['s-canceled', 'Turned off']][$c['status']]; ?>
    <tr>
      <td class="who"><b class="num" style="font-family:var(--mono)"><?= e($c['code']) ?></b><?php if ((int)$c['max'] !== 1): ?><span><?= (int)$c['used'] ?> of <?= $c['max'] ? (int)$c['max'] : '∞' ?> uses</span><?php endif; ?></td>
      <td><?= e($c['note'] ?: '—') ?></td>
      <td><span class="badge <?= $badge[0] ?>"><?= $badge[1] ?></span><?php if ($c['by']): ?><div class="sub">by <?= e($c['by']) ?><?= $c['by_status'] && $c['by_status'] !== 'active' ? ' (' . e($c['by_status']) . ')' : '' ?></div><?php endif; ?></td>
      <td class="hide-sm num"><?= day($c['created']) ?></td>
      <td class="acts" style="white-space:nowrap">
        <form method="post" class="inline"><input type="hidden" name="csrf" value="<?= e($csrf) ?>"><input type="hidden" name="promo" value="<?= e($c['id']) ?>">
          <?php if ($c['status'] === 'unused'): ?><button class="btn" name="do" value="code_off" onclick="return confirm('Turn off <?= e($c['code']) ?>? It will stop working until you turn it back on.')">Turn off</button><?php endif; ?>
          <?php if ($c['status'] === 'off'): ?><button class="btn" name="do" value="code_on">Turn on</button><?php endif; ?>
          <button class="btn warn" name="do" value="code_delete" onclick="return confirm('Delete <?= e($c['code']) ?>? It will stop working for good and disappear from this list.<?= $c['status'] === 'used' ? ' The person who used it keeps their membership.' : '' ?>')">Delete</button>
        </form>
      </td>
    </tr>
  <?php endforeach; ?>
  </tbody></table>
  <?php endif; ?>
  </div></div>
  <p class="sub" style="margin-top:12px"><b>Turn off</b> pauses an unused code (you can turn it back on). <b>Delete</b> stops a code for good and removes it from this list. Neither one takes away a membership someone already started with a code; to end that, cancel their subscription from the Subscriptions page (Stripe button).</p>
  <script>
  document.querySelectorAll('[data-copy]').forEach(function(b){ b.addEventListener('click', function(){
    var el=document.getElementById(b.dataset.copy), t=el.value!==undefined?el.value:el.textContent;
    (navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){ b.textContent='Copied'; }, function(){ if(el.select){el.select();} document.execCommand('copy'); b.textContent='Copied'; });
    setTimeout(function(){ b.textContent=b.dataset.copy==='newCode'?'Copy code':'Copy message'; },1500); }); });
  </script>

<?php elseif ($view === 'promo'):
  $codes = []; $error = '';
  try { $codes = cn_promo_codes(cn_subscriptions()); } catch (Throwable $ex) { $error = $ex->getMessage(); }
  $hidden = cn_read('deleted-codes.json', []);
  $codes = array_values(array_filter($codes, fn($c) => !isset($hidden[$c['id']])));
  $new = $_SESSION['new_promo'] ?? null; unset($_SESSION['new_promo']);
  $unused = count(array_filter($codes, fn($c) => $c['status'] === 'unused'));
  $usedN = count(array_filter($codes, fn($c) => $c['status'] === 'used'));
  $perm = $error !== '' && str_contains($error, 'Permission denied');
?>
  <?php if ($perm): ?>
    <div class="flash bad">Your Stripe key needs permission to make codes. In Stripe, open <b>Developers → API keys</b>, click <b>⋯ → Edit</b> on your restricted key, set <b>Coupons</b> and <b>Promotion codes</b> to <b>Write</b> (and <b>Products</b> to <b>Read</b>), and save. Then reload this page.</div>
  <?php elseif ($error): ?><div class="flash bad"><?= e($error) ?></div><?php endif; ?>
  <?php if ($new):
    $msg = "Here's {$new['pct']}% off your first ClipNow payment. Pick a plan at " . CN_SITE . "/#pricing, tap \"Add promotion code\" at checkout, and enter {$new['code']}. It works one time."; ?>
  <div class="panel" style="border-color:var(--green)">
    <h2>Your new <?= (int)$new['pct'] ?>% code</h2>
    <p><?= $new['note'] !== '' ? 'For ' . e($new['note']) . '. ' : '' ?><?= (int)$new['pct'] ?>% off the first payment of any ClipNow plan. Works one time.</p>
    <div class="bar" style="margin:0 0 14px">
      <code id="newCode" style="font:600 30px var(--mono);letter-spacing:.06em;color:var(--green);background:var(--card-2);border:1px solid var(--line);border-radius:10px;padding:8px 16px"><?= e($new['code']) ?></code>
      <button class="btn" type="button" data-copy="newCode">Copy code</button>
    </div>
    <label for="shareMsg">Message to send</label>
    <textarea id="shareMsg" rows="3" readonly style="width:100%;background:var(--card-2);border:1px solid var(--line);color:var(--text);border-radius:9px;padding:10px 12px;font:inherit;resize:vertical"><?= e($msg) ?></textarea>
    <p style="margin:10px 0 0"><button class="btn" type="button" data-copy="shareMsg">Copy message</button></p>
  </div>
  <?php endif; ?>

  <div class="panel">
    <h2>Make a promo code</h2>
    <p>Each code works <b>one time only</b> and never expires. It takes the discount off the <b>first payment</b> of any ClipNow plan (Silver, Gold, Platinum or Corporate, monthly or yearly). After a free trial, the discount applies to the first real charge. Customers enter it under "Add promotion code" at checkout.</p>
    <form method="post" class="grid2" style="align-items:end">
      <input type="hidden" name="csrf" value="<?= e($csrf) ?>"><input type="hidden" name="do" value="make_promo">
      <div><label for="pct">Discount</label><select id="pct" name="pct"><option value="25">25% off first payment</option><option value="50">50% off first payment</option></select></div>
      <div><label for="note">Who is it for? (only you see this)</label><input id="note" name="note" maxlength="200" placeholder="e.g. Instagram giveaway winner"></div>
      <div><button class="btn go" <?= $perm ? 'disabled' : '' ?>>Generate one-time code</button></div>
    </form>
  </div>

  <div class="stats">
    <div class="stat"><b><?= $unused ?></b><span>Unused codes</span></div>
    <div class="stat"><b><?= $usedN ?></b><span>Used</span></div>
    <div class="stat"><b><?= count($codes) ?></b><span>All codes</span></div>
  </div>
  <div class="card"><div class="scroll">
  <?php if (!$codes): ?><div class="empty">No promo codes yet.</div><?php else: ?>
  <table class="members"><thead><tr><th>Code</th><th>Discount</th><th>For</th><th>Status</th><th class="hide-sm">Made</th><th></th></tr></thead><tbody>
  <?php foreach ($codes as $c):
    $badge = ['unused' => ['s-trialing', 'Unused'], 'used' => ['s-active', 'Used'], 'off' => ['s-canceled', 'Turned off']][$c['status']]; ?>
    <tr>
      <td class="who"><b class="num" style="font-family:var(--mono)"><?= e($c['code']) ?></b></td>
      <td class="num"><?= (int)$c['pct'] ?>% off</td>
      <td><?= e($c['note'] ?: '—') ?></td>
      <td><span class="badge <?= $badge[0] ?>"><?= $badge[1] ?></span><?php if ($c['by']): ?><div class="sub">by <?= e($c['by']) ?><?= $c['by_plan'] ? ' · ' . e($c['by_plan']) : '' ?></div><?php endif; ?></td>
      <td class="hide-sm num"><?= day($c['created']) ?></td>
      <td class="acts" style="white-space:nowrap">
        <form method="post" class="inline"><input type="hidden" name="csrf" value="<?= e($csrf) ?>"><input type="hidden" name="promo" value="<?= e($c['id']) ?>"><input type="hidden" name="from" value="promo">
          <?php if ($c['status'] === 'unused'): ?><button class="btn" name="do" value="code_off" onclick="return confirm('Turn off <?= e($c['code']) ?>? It will stop working until you turn it back on.')">Turn off</button><?php endif; ?>
          <?php if ($c['status'] === 'off'): ?><button class="btn" name="do" value="code_on">Turn on</button><?php endif; ?>
          <button class="btn warn" name="do" value="code_delete" onclick="return confirm('Delete <?= e($c['code']) ?>? It will stop working for good and disappear from this list.')">Delete</button>
        </form>
      </td>
    </tr>
  <?php endforeach; ?>
  </tbody></table>
  <?php endif; ?>
  </div></div>
  <p class="sub" style="margin-top:12px"><b>Turn off</b> pauses an unused code (you can turn it back on). <b>Delete</b> stops a code for good and removes it from this list. A discount someone already got stays on their first payment.</p>
  <script>
  document.querySelectorAll('[data-copy]').forEach(function(b){ b.addEventListener('click', function(){
    var el=document.getElementById(b.dataset.copy), t=el.value!==undefined?el.value:el.textContent;
    (navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){ b.textContent='Copied'; }, function(){ if(el.select){el.select();} document.execCommand('copy'); b.textContent='Copied'; });
    setTimeout(function(){ b.textContent=b.dataset.copy==='newCode'?'Copy code':'Copy message'; },1500); }); });
  </script>

<?php elseif ($view === 'traffic'):
  require_once __DIR__ . '/traffic.php';   // same file as App Planet USA's portal/traffic.php; the dropdown shows both businesses
?>
  <?= tr_css() ?>
  <div class="panel">
    <h2>Website traffic</h2>
    <?= tr_admin_view(CN_HOME, 'cn', '?view=traffic&') ?>
    <p style="margin:16px 0 0"><button type="button" class="btn" id="troff"></button></p>
    <p class="sub" style="margin:6px 0 0">Visitors are counted without cookies or names. Turn off counting on the devices you use yourself so your own visits don't inflate the numbers.</p>
  </div>
  <script>(function(){var b=document.getElementById("troff");function s(){var off=false;try{off=localStorage.getItem("tr-off")==="1"}catch(e){}b.textContent=off?"Count my visits again":"Don't count my visits on this device";b.dataset.off=off?"1":"";}b.onclick=function(){try{if(b.dataset.off)localStorage.removeItem("tr-off");else localStorage.setItem("tr-off","1")}catch(e){}s();};s();})();</script>

<?php elseif ($view === 'site'):
  $live = cn_site_live(); $wl = cn_waitlist(); $preview = ($_COOKIE['cn_preview'] ?? '') === '1';
  if (empty($cfg['preview_key'])) { $cfg['preview_key'] = bin2hex(random_bytes(12)); cn_save_config($cfg); }
  $tlink = CN_SITE . '/api/preview.php?k=' . $cfg['preview_key'];
?>
  <div class="panel">
    <h2>Site status: <?= $live ? '<span style="color:var(--green)">Live</span>' : '<span style="color:var(--warn)">Coming soon</span>' ?></h2>
    <p><?= $live ? 'Everyone sees the full ClipNow site.' : 'Visitors to clipnow.vip, /studio, /campaigns, /stats and /affiliates see the <a href="../coming-soon.html" target="_blank" rel="noopener">coming-soon page</a>, where they can join the launch list. This admin portal, sign-in links, Stripe checkout and the Terms, Privacy and Refunds pages keep working.' ?></p>
    <form method="post" class="inline"><input type="hidden" name="csrf" value="<?= e($csrf) ?>">
      <?php if ($live): ?><button class="btn warn" name="do" value="site_soon" onclick="return confirm('Show the coming-soon page to visitors instead of the site?')">Switch to coming soon</button>
      <?php else: ?><button class="btn go" name="do" value="site_live" onclick="return confirm('Open ClipNow to everyone now?')">Go live now</button><?php endif; ?>
    </form>
  </div>
  <div class="panel">
    <h2>Preview the real site</h2>
    <p>While the coming-soon page is on, you can still use the full site on this browser to test it. <?= $preview ? '<b>This browser is previewing the full site.</b>' : 'This browser sees what visitors see.' ?></p>
    <form method="post" class="inline"><input type="hidden" name="csrf" value="<?= e($csrf) ?>">
      <?php if ($preview): ?><button class="btn" name="do" value="preview_off">Stop previewing</button> <a class="btn" href="/" target="_blank" rel="noopener">Open the site</a>
      <?php else: ?><button class="btn go" name="do" value="preview_on">Preview the full site on this browser</button><?php endif; ?>
    </form>
  </div>
  <div class="panel">
    <h2>Kickstarter button</h2>
    <p>Paste your Kickstarter link (the pre-launch page works too) to show a <b>Follow us on Kickstarter</b> button on the coming-soon page. Leave it empty to hide the button.</p>
    <form method="post" style="display:flex;gap:8px;flex-wrap:wrap;align-items:center"><input type="hidden" name="csrf" value="<?= e($csrf) ?>">
      <input name="kickstarter_url" value="<?= e($cfg['kickstarter_url'] ?? '') ?>" placeholder="https://www.kickstarter.com/projects/…" style="flex:1;min-width:260px" spellcheck="false">
      <button class="btn go" name="do" value="kickstarter_save">Save</button>
    </form>
  </div>
  <div class="panel">
    <h2>Tester link (for family and testers)</h2>
    <p>Send this link to anyone who should keep testing the full site while visitors see the coming-soon page. Opening it once unlocks the full site on that phone or computer for 6 months. Keep it private: anyone with the link gets in.</p>
    <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
      <input id="tlink" readonly value="<?= e($tlink) ?>" style="flex:1;min-width:260px" onclick="this.select()">
      <button class="btn go" type="button" onclick="var i=document.getElementById('tlink');i.select();(navigator.clipboard?navigator.clipboard.writeText(i.value):Promise.reject()).then(()=>{this.textContent='Copied!'},()=>{document.execCommand('copy');this.textContent='Copied!'})">Copy link</button>
    </div>
    <p class="sub" style="margin-top:10px">To go back to what visitors see on a device, open <a href="<?= e(CN_SITE . '/api/preview.php?off=1') ?>"><?= e(CN_SITE . '/api/preview.php?off=1') ?></a>. Shared the link with the wrong person? Make a new one (the old link stops unlocking new devices).</p>
    <form method="post" class="inline"><input type="hidden" name="csrf" value="<?= e($csrf) ?>"><button class="btn" name="do" value="preview_newlink" onclick="return confirm('Make a new tester link? The current link will stop working for new devices.')">Make a new link</button></form>
  </div>
  <div class="panel">
    <h2>Launch list (<?= count($wl) ?>)</h2>
    <p>People who asked to be emailed when ClipNow opens. Download the list to email them on launch day.</p>
    <?php if ($wl): ?>
      <p><a class="btn" href="?view=site&amp;export=1">Download as a spreadsheet (CSV)</a></p>
      <table class="members"><thead><tr><th>Email</th><th>Joined</th></tr></thead><tbody>
      <?php foreach (array_slice($wl, 0, 200, true) as $em => $t): ?><tr><td><?= e($em) ?></td><td class="num"><?= e(date('M j, Y g:i a', (int)$t)) ?></td></tr><?php endforeach; ?>
      </tbody></table>
      <?php if (count($wl) > 200): ?><p class="sub">Showing the newest 200. The download has everyone.</p><?php endif; ?>
    <?php else: ?><div class="empty">No one yet.</div><?php endif; ?>
  </div>

<?php elseif ($view === 'affiliates'):
  $affs = cn_affs()['by_id']; $refs = cn_refs(); $sync = cn_read('aff-sync.json', ['last' => 0]);
  $money = fn($c) => '$' . number_format($c / 100, 2);
  $rows = []; $tot = ['earned' => 0, 'balance' => 0, 'paid' => 0, 'sales' => 0];
  foreach ($affs as $a) { $s = cn_aff_summary($a, $refs); $rows[] = [$a, $s]; $tot['earned'] += $s['earned_cents']; $tot['balance'] += $s['balance_cents']; $tot['paid'] += $s['paid_cents']; $tot['sales'] += $s['sales']; }
  usort($rows, fn($x, $y) => $y[1]['balance_cents'] <=> $x[1]['balance_cents'] ?: $y[1]['earned_cents'] <=> $x[1]['earned_cents']);
?>
  <div class="panel">
    <h2>Affiliates</h2>
    <p>Anyone can join at clipnow.vip/affiliates. They earn <?= (int)(CN_AFF_RATE * 100) ?>% of each new customer's first payment (after any trial, before tax), one time per sale<?= cn_aff_bonus_on(time()) ? '; <b>launch bonus:</b> 100% of the first month for customers who sign up through ' . e((new DateTime('@' . (CN_AFF_BONUS_UNTIL - 1)))->setTimezone(new DateTimeZone('America/New_York'))->format('F j, Y')) . ' (yearly plans: the bigger of one month or 50%)' : '' ?>. <b>Influencer partners</b> (turn it on per affiliate below) earn 100% of the first month, then <?= (int)(CN_INF_RATE * 100) ?>% of every payment through month 6 of each customer they refer (Corporate: $150, then <?= (int)(CN_INF_RATE_CORP * 100) ?>%). A commission becomes payable <?= CN_AFF_HOLD_DAYS ?> days after the payment if it wasn't refunded. You pay affiliates yourself, then record it here.
      Stripe is checked for new sales every 10 minutes<?= $sync['last'] ? '; last check ' . e(date('M j, Y g:i a', (int)$sync['last'])) : '' ?>.</p>
    <form method="post" class="inline"><input type="hidden" name="csrf" value="<?= e($csrf) ?>"><button class="btn" name="do" value="aff_sync" <?= $cfg['stripe_key'] === '' ? 'disabled' : '' ?>>Check Stripe for new referrals now</button></form>
  </div>
  <div class="stats">
    <div class="stat"><b><?= count($affs) ?></b><span>Affiliates</span></div>
    <div class="stat"><b><?= $tot['sales'] ?></b><span>Sales referred</span></div>
    <div class="stat"><b><?= $money($tot['earned']) ?></b><span>Commissions earned</span></div>
    <div class="stat"><b><?= $money($tot['balance']) ?></b><span>Ready to pay now</span></div>
    <div class="stat"><b><?= $money($tot['paid']) ?></b><span>Paid out</span></div>
  </div>
  <div class="card"><div class="scroll">
  <?php if (!$rows): ?><div class="empty">No affiliates yet. Share clipnow.vip/affiliates.</div><?php else: ?>
  <table class="members"><thead><tr><th>Affiliate</th><th>Pay to</th><th>Clicks · sign-ups · sales</th><th>Earned · waiting</th><th>Ready to pay</th><th></th></tr></thead><tbody>
  <?php foreach ($rows as [$a, $s]): ?>
    <tr>
      <td class="who"><b><?= e($a['name'] ?: $a['email']) ?></b><span><?= e($a['email']) ?> · code <?= e($a['code']) ?><?= $a['status'] !== 'active' ? ' · <b style="color:var(--warn)">closed</b>' : '' ?><?= cn_aff_is_influencer($a) ? ' · <b style="color:var(--green)">Influencer partner (6 months)</b>' : '' ?></span></td>
      <td><?= e($a['handle'] ?: 'Not set yet') ?><?= $a['handle'] !== '' && !preg_match('/^(Apple Pay|Zelle): /', $a['handle']) ? '<div class="sub" style="color:var(--warn)">Needs Apple Pay or Zelle</div>' : '' ?></td>
      <td class="num"><?= (int)($a['clicks'] ?? 0) ?> · <?= $s['signups'] ?> · <?= $s['sales'] ?></td>
      <td class="num"><?= $money($s['earned_cents']) ?><div class="sub"><?= $money($s['pending_cents']) ?> in the <?= CN_AFF_HOLD_DAYS ?>-day hold · <?= $money($s['paid_cents']) ?> paid</div></td>
      <td class="num"><b><?= $money($s['balance_cents']) ?></b></td>
      <td class="acts" style="white-space:nowrap">
        <form method="post" class="inline"><input type="hidden" name="csrf" value="<?= e($csrf) ?>"><input type="hidden" name="aff" value="<?= e($a['id']) ?>">
          <input name="amount" inputmode="decimal" placeholder="Amount" value="<?= $s['balance_cents'] ? number_format($s['balance_cents'] / 100, 2, '.', '') : '' ?>" style="width:90px">
          <button class="btn go" name="do" value="aff_payout">Record payout</button>
          <?php if (cn_aff_is_influencer($a)): ?><button class="btn" name="do" value="aff_inf_off" onclick="return confirm('Turn off influencer revenue sharing? Customers already covered keep their 6 months; new ones earn on the first payment only.')">Influencer off</button><?php else: ?><button class="btn" name="do" value="aff_inf_on" title="100% of the first month, then 50% of every payment through month 6">Make influencer</button><?php endif; ?>
          <?php if ($a['status'] === 'active'): ?><button class="btn warn" name="do" value="aff_disable" onclick="return confirm('Close this affiliate? Their link stops earning; what they already earned stays.')">Close</button><?php else: ?><button class="btn" name="do" value="aff_enable">Reopen</button><?php endif; ?>
        </form>
      </td>
    </tr>
    <?php if ($s['signups']): ?><tr><td colspan="6" style="padding-top:0"><?= cn_aff_admin_sales($s) ?></td></tr><?php endif; ?>
  <?php endforeach; ?>
  </tbody></table>
  <?php endif; ?>
  </div></div>
  <?php if ($refs): uasort($refs, fn($x, $y) => $y['created'] <=> $x['created']); ?>
  <div class="panel" style="margin-top:18px"><h2>Latest referrals</h2>
    <table class="members"><thead><tr><th>Date</th><th>Affiliate</th><th>Customer</th><th>Status</th><th>Commission</th></tr></thead><tbody>
    <?php foreach (array_slice($refs, 0, 50) as $r): $a = $affs[$r['aff']] ?? ['name' => '?', 'email' => '']; ?>
      <tr><td class="num"><?= e(date('M j, Y', (int)$r['created'])) ?></td><td><?= e($a['name'] ?: $a['email']) ?></td><td><?= e($r['email'] ?: $r['who']) ?><div class="sub"><?= e($r['plan']) ?></div></td>
        <td><?= ['signed_up' => 'Signed up, no payment yet', 'earned' => ($r['payable_at'] <= time() ? 'Earned, payable' : 'Earned, payable ' . date('M j', (int)$r['payable_at'])), 'void' => 'Void: ' . e($r['why'] ?? '')][$r['status']] ?? e($r['status']) ?></td>
        <td class="num"><?= $r['status'] === 'earned' ? $money($r['commission_cents']) : '—' ?><?php $rn = array_filter($r['renewals'] ?? [], fn($x) => $x['status'] === 'earned'); if ($rn): ?><div class="sub">+ <?= $money(array_sum(array_column($rn, 'cents'))) ?> from <?= count($rn) ?> monthly payment<?= count($rn) > 1 ? 's' : '' ?></div><?php elseif (!empty($r['inf'])): ?><div class="sub">influencer · 6 months</div><?php endif; ?></td></tr>
    <?php endforeach; ?>
    </tbody></table></div>
  <?php endif; ?>

<?php elseif ($view === 'wall'):
  $wall = cn_wall_all(); usort($wall, fn($a, $b) => ['pending' => 0, 'approved' => 1, 'hidden' => 2][$a['status']] <=> ['pending' => 0, 'approved' => 1, 'hidden' => 2][$b['status']] ?: $b['created'] <=> $a['created']);
  $nApp = count(array_filter($wall, fn($r) => $r['status'] === 'approved'));
?>
  <div class="panel">
    <h2>Results wall</h2>
    <p>Real results from members, shown on the home page above Pricing. <b><?= $nApp ?> approved</b>: <?= $nApp >= CN_WALL_MIN ? '<span style="color:var(--green)">the wall is showing.</span>' : 'the wall appears once ' . CN_WALL_MIN . ' are approved (' . (CN_WALL_MIN - $nApp) . ' more).' ?>
      Members send theirs from <b>My stats → Share your result</b>, with a tick saying ClipNow may show it. Only approve real results; never edit what someone said into a bigger claim.</p>
  </div>
  <div class="card"><div class="scroll">
  <?php if (!$wall): ?><div class="empty">No results yet. Ask your first clippers for one, or add one you collected below.</div><?php else: ?>
  <table class="members"><thead><tr><th>Who</th><th>What they said</th><th>Numbers</th><th>Status</th><th></th></tr></thead><tbody>
  <?php foreach ($wall as $r): ?>
    <tr>
      <td class="who"><b><?= e($r['name']) ?></b><span><?= e($r['handle']) ?> · <?= e(CN_WALL_PLATFORMS[$r['platform']] ?? 'Other') ?><?= $r['email'] ? ' · ' . e($r['email']) : ' · added by admin' ?></span></td>
      <td style="max-width:420px">“<?= e($r['quote']) ?>”<?php if ($r['link']): ?><div class="sub"><a href="<?= e($r['link']) ?>" target="_blank" rel="noopener noreferrer">Open the post</a></div><?php endif; ?></td>
      <td class="num"><?= $r['views'] ? number_format((int)$r['views']) . ' views' : '—' ?><?= $r['earned_cents'] !== null ? '<div class="sub">$' . number_format($r['earned_cents'] / 100, 2) . ' earned</div>' : '' ?></td>
      <td><?= ['pending' => '<b style="color:var(--warn)">Waiting</b>', 'approved' => '<b style="color:var(--green)">On the wall</b>', 'hidden' => 'Hidden'][$r['status']] ?? e($r['status']) ?><div class="sub"><?= e(date('M j, Y', (int)$r['created'])) ?></div></td>
      <td class="acts" style="white-space:nowrap"><form method="post" class="inline"><input type="hidden" name="csrf" value="<?= e($csrf) ?>"><input type="hidden" name="wid" value="<?= e($r['id']) ?>">
        <?php if ($r['status'] !== 'approved'): ?><button class="btn go" name="do" value="wall_approve">Approve</button><?php endif; ?>
        <?php if ($r['status'] !== 'hidden'): ?><button class="btn" name="do" value="wall_hide">Hide</button><?php endif; ?>
        <button class="btn warn" name="do" value="wall_delete" onclick="return confirm('Delete this result for good?')">Delete</button></form></td>
    </tr>
  <?php endforeach; ?>
  </tbody></table>
  <?php endif; ?>
  </div></div>
  <div class="panel" style="margin-top:18px">
    <h2>Add a result you collected</h2>
    <p>From a DM, email or comment. Ask the person first and only add it once they say yes.</p>
    <form method="post" class="fields" style="display:grid;gap:10px;max-width:640px"><input type="hidden" name="csrf" value="<?= e($csrf) ?>">
      <label>Name to show <input name="name" maxlength="40" required placeholder="e.g. Marcus"></label>
      <label>Handle (optional) <input name="handle" maxlength="40" placeholder="@handle"></label>
      <label>Platform <select name="platform"><?php foreach (CN_WALL_PLATFORMS as $k => $v): ?><option value="<?= e($k) ?>"><?= e($v) ?></option><?php endforeach; ?></select></label>
      <label>What they said <textarea name="quote" maxlength="400" rows="3" required placeholder="Their words, as they said them"></textarea></label>
      <label>Views (optional) <input name="views" inputmode="numeric" placeholder="e.g. 250000"></label>
      <label>Earned in dollars (optional) <input name="earned" inputmode="decimal" placeholder="e.g. 180"></label>
      <label>Link to the post (optional) <input name="link" type="url" placeholder="https://"></label>
      <label style="display:flex;gap:8px;align-items:center"><input type="checkbox" name="consent" value="1" required style="width:auto"> They said ClipNow may show this on its website</label>
      <div><button class="btn go" name="do" value="wall_add">Add to the wall</button></div>
    </form>
  </div>

<?php elseif ($view === 'campaigns'):
  $camps = cn_camp_all();
  $reported = count(array_filter($camps, fn($c) => !empty($c['reports'])));
  $hiddenN = count(array_filter($camps, fn($c) => !empty($c['hidden'])));
  $money = fn($c) => '$' . number_format($c / 100, 2);
?>
  <div class="panel">
    <h2>Campaigns</h2>
    <p>Platinum members create these and other Platinum members join them. Creators pay clippers directly; ClipNow only keeps track. <b>Hide</b> takes a campaign out of everyone's list except its creator's (you can show it again). <b>Delete</b> removes it and its screenshots for good.</p>
  </div>
  <?php $tr = cn_trending(); $hasKey = (string)($cfg['anthropic_key'] ?? '') !== ''; ?>
  <div class="panel">
    <h2>AI: Top 10 trending campaigns</h2>
    <p>Gold and Platinum members see this list on the Campaigns page. It refreshes about once a day through the daily cron job<?= $hasKey ? '' : '. <b>No Anthropic API key yet:</b> add one in <a href="?view=settings">Settings</a>' ?>.
      <?php if ($tr['updated']): ?>Last updated <b><?= e(date('M j, Y g:i a', (int)$tr['updated'])) ?></b>: <?= count($tr['items']) ?> campaigns, <?= (int)($tr['searches'] ?? 0) ?> web searches, about $<?= e(number_format((float)($tr['cost_usd'] ?? 0), 2)) ?>.<?php else: ?>It hasn't run yet.<?php endif; ?></p>
    <?php if (($tr['error'] ?? '') !== ''): ?><div class="flash bad">Last try (<?= e(date('M j g:i a', (int)$tr['last_try'])) ?>): <?= e($tr['error']) ?></div><?php endif; ?>
    <form method="post" class="inline" onsubmit="this.querySelector('button').disabled=true;this.querySelector('button').textContent='Searching… (up to 3 minutes)'"><input type="hidden" name="csrf" value="<?= e($csrf) ?>"><input type="hidden" name="do" value="trending_run"><button class="btn go" id="trRun" <?= $hasKey ? '' : 'disabled' ?>>Run search now</button></form>
    <?php if ($tr['items']): ?><ol style="margin:14px 0 0;padding-left:20px">
      <?php foreach ($tr['items'] as $it): ?><li style="margin-bottom:6px"><a href="<?= e($it['url']) ?>" target="_blank" rel="noopener noreferrer"><?= e($it['title']) ?></a> · <?= e($it['creator']) ?> · <?= e($it['pay']) ?> <span class="sub">(<?= e($it['confidence']) ?> confidence)</span></li><?php endforeach; ?>
    </ol><?php endif; ?>
  </div>
  <div class="stats">
    <div class="stat"><b><?= count($camps) ?></b><span>Campaigns</span></div>
    <div class="stat"><b><?= $reported ?></b><span>With reports</span></div>
    <div class="stat"><b><?= $hiddenN ?></b><span>Hidden</span></div>
  </div>
  <div class="card"><div class="scroll">
  <?php if (!$camps): ?><div class="empty">No campaigns yet.</div><?php else: ?>
  <table class="members"><thead><tr><th>Campaign</th><th>Creator</th><th>Rate · budget</th><th>Clippers · posts</th><th>Status</th><th></th></tr></thead><tbody>
  <?php foreach ($camps as $c):
    $owed = cn_camp_owed($c); $pend = count(array_filter($c['submissions'], fn($x) => $x['status'] === 'pending'));
    $st = !empty($c['hidden']) ? ['s-canceled', 'Hidden'] : ($c['status'] === 'closed' ? ['s-canceled', 'Closed'] : (($c['ends'] && $c['ends'] < time()) ? ['s-canceled', 'Ended'] : ['s-active', 'Open'])); ?>
    <tr>
      <td class="who"><b><?= e($c['title']) ?></b><span><?= e($c['creator']) ?> · started <?= day((int)$c['created']) ?></span>
        <?php foreach ($c['reports'] ?? [] as $r): ?><div class="sub" style="color:var(--warn)">Report from <?= e($r['email']) ?> (<?= e(day((int)$r['at'])) ?>): <?= e($r['reason']) ?></div><?php endforeach; ?></td>
      <td><?= e($c['owner']) ?></td>
      <td class="num"><?= $money($c['rate_cents']) ?>/1K views<div class="sub"><?= $c['budget_cents'] ? $money($owed) . ' of ' . $money($c['budget_cents']) . ' used' : 'No budget cap · ' . $money($owed) . ' earned' ?></div></td>
      <td class="num"><?= count($c['clippers']) ?> · <?= count($c['submissions']) ?><?= $pend ? '<div class="sub">' . $pend . ' waiting for review</div>' : '' ?></td>
      <td><span class="badge <?= $st[0] ?>"><?= $st[1] ?></span><?= !empty($c['reports']) ? ' <span class="badge s-past_due">' . count($c['reports']) . ' report' . (count($c['reports']) > 1 ? 's' : '') . '</span>' : '' ?></td>
      <td class="acts" style="white-space:nowrap">
        <form method="post" class="inline"><input type="hidden" name="csrf" value="<?= e($csrf) ?>"><input type="hidden" name="camp" value="<?= e($c['id']) ?>">
          <?php if (empty($c['hidden'])): ?><button class="btn" name="do" value="camp_hide">Hide</button><?php else: ?><button class="btn" name="do" value="camp_show">Show</button><?php endif; ?>
          <?php if (!empty($c['reports'])): ?><button class="btn" name="do" value="camp_clear_reports">Clear reports</button><?php endif; ?>
          <button class="btn warn" name="do" value="camp_delete" onclick="return confirm('Delete this campaign, its clippers\' posts and screenshots for good?')">Delete</button>
        </form>
      </td>
    </tr>
  <?php endforeach; ?>
  </tbody></table>
  <?php endif; ?>
  </div></div>

<?php elseif ($view === 'log'): $log = cn_recent_log(200); ?>
  <div class="panel">
    <h2>Automatic notices</h2>
    <p><?= $cfg['auto_notices'] ? 'On.' : '<b>Off.</b>' ?> Late members get a notice <?= e(implode(', ', array_map(fn($d) => $d === 0 ? 'the day they go late' : "after $d day" . ($d === 1 ? '' : 's'), $cfg['schedule']))) ?>. The check runs once a day<?= !empty($cfg['last_auto_run']) ? '; last run ' . e(date('M j, Y g:i a', (int)$cfg['last_auto_run'])) : '' ?>.</p>
    <form method="post" class="inline"><input type="hidden" name="csrf" value="<?= e($csrf) ?>"><button class="btn" name="do" value="run_auto">Run the check now</button></form>
  </div>
  <div class="card"><div class="scroll">
  <?php if (!$log): ?><div class="empty">No notices sent yet.</div><?php else: ?>
  <table><thead><tr><th>When</th><th>Member</th><th>Plan</th><th>How</th><th>Result</th></tr></thead><tbody>
  <?php foreach ($log as $l): ?>
    <tr><td class="num"><?= e(date('M j, Y g:i a', (int)$l['at'])) ?></td><td><?= e($l['email'] ?: '(no email)') ?><div class="sub num"><?= e($l['sub']) ?></div></td><td><?= e($l['plan'] ?? '') ?></td>
      <td><?= $l['how'] === 'auto' ? 'Automatic' : 'Sent by you' ?></td>
      <td><?= $l['ok'] ? '<span class="badge s-active">Sent</span>' : '<span class="badge s-past_due">Failed</span><div class="sub">' . e($l['error'] ?? '') . '</div>' ?></td></tr>
  <?php endforeach; ?>
  </tbody></table>
  <?php endif; ?>
  </div></div>

<?php elseif ($view === 'settings'):
  $k = $cfg['stripe_key'];
  $masked = $k === '' ? 'Not set' : substr($k, 0, 8) . '…' . substr($k, -4);
  [$sampleSubject, $sampleBody] = cn_notice_email(['id' => 'sub_x', 'customer_id' => 'cus_x', 'name' => 'Sam Rivera', 'email' => '', 'plan' => 'Gold', 'due_cents' => 1999, 'cents' => 1999, 'currency' => 'USD']);
?>
  <form method="post">
    <input type="hidden" name="csrf" value="<?= e($csrf) ?>"><input type="hidden" name="do" value="settings">
    <div class="panel">
      <h2>Stripe</h2>
      <p>Paste a secret key (starts with <code>sk_live_</code>) or a restricted key (<code>rk_live_</code>) with read access to Customers, Subscriptions, Invoices, Products and Payment Links, and write access to Customer portal, Coupons and Promotion codes. In Stripe: Developers → API keys. Current key: <b><?= e($masked) ?></b></p>
      <label for="sk">New key (leave blank to keep the current one)</label>
      <input id="sk" name="stripe_key" autocomplete="off" spellcheck="false" placeholder="sk_live_…">
    </div>
    <div class="panel">
      <h2>Upload-Post (auto-posting)</h2>
      <?php $u = (string)($cfg['uploadpost_key'] ?? ''); ?>
      <p>Lets members connect TikTok, YouTube, Instagram, Facebook and X and post clips straight from ClipNow. Paste your API key from Upload-Post → API Keys. Current key: <b><?= e($u === '' ? 'Not set' : substr($u, 0, 6) . '…' . substr($u, -4)) ?></b></p>
      <label for="upk">New key (leave blank to keep the current one)</label>
      <input id="upk" name="uploadpost_key" type="password" autocomplete="off" spellcheck="false" placeholder="Paste your Upload-Post API key">
    </div>
    <div class="panel">
      <h2>Corporate plan ($299.99/month)</h2>
      <?php $cl = (string)($cfg['corporate_link'] ?? ''); $keyMode = str_contains((string)$cfg['stripe_key'], '_live_') ? 'live' : 'test'; ?>
      <p><?php if ($cl === ''): ?>Not created in Stripe yet. The button below makes the product, the $299.99 monthly price (no free trial) and its checkout link using your Stripe key.<?php else: ?>Created in Stripe (<?= e($cfg['corporate_mode'] ?? '') ?> mode). Checkout link: <a href="<?= e($cl) ?>" target="_blank" rel="noopener" style="overflow-wrap:anywhere"><?= e($cl) ?></a><?php if (($cfg['corporate_mode'] ?? '') !== $keyMode): ?><br><b>Your Stripe key is now in <?= e($keyMode) ?> mode:</b> create it again so live customers can buy it.<?php endif; ?><?php endif; ?></p>
      <button class="btn<?= $cl === '' ? ' go' : '' ?>" type="submit" name="do" value="corporate_create" formnovalidate onclick="return confirm('Create the Corporate plan in Stripe now?')"><?= $cl === '' ? 'Create Corporate plan in Stripe' : 'Create it again' ?></button>
    </div>
    <div class="panel">
      <h2>Anthropic (AI trending campaigns)</h2>
      <?php $ak = (string)($cfg['anthropic_key'] ?? ''); ?>
      <p>Powers the daily "Top 10 trending campaigns" list for Gold and Platinum members. Create a key in the Anthropic Console → API Keys and make sure the account has credits. Current key: <b><?= e($ak === '' ? 'Not set' : substr($ak, 0, 10) . '…' . substr($ak, -4)) ?></b></p>
      <label for="ank">New key (leave blank to keep the current one)</label>
      <input id="ank" name="anthropic_key" type="password" autocomplete="off" spellcheck="false" placeholder="sk-ant-…">
      <?php if ($ak !== ''): ?><label style="display:flex;gap:8px;align-items:center;margin-top:10px"><input type="checkbox" name="anthropic_key_remove" value="1" style="width:auto"> Remove the key (stops the daily search)</label><?php endif; ?>
    </div>
    <div class="panel">
      <h2>Fast email delivery</h2>
      <?php $rk = (string)($cfg['resend_key'] ?? ''); ?>
      <p>Sign-in links and notices arrive in seconds when they're sent through Resend (free for up to 3,000 emails a month). Without it they go through the web host's mail queue, which can take several minutes. In Resend: add and verify the domain <b>clipnow.vip</b>, then create an API key with "Sending access". Status: <b style="color:<?= $rk === '' ? '#F5C451' : 'var(--green, #31C971)' ?>"><?= e($rk === '' ? 'Not set: using the web host\'s mail queue' : 'On (' . substr($rk, 0, 6) . '…' . substr($rk, -4) . ')') ?></b></p>
      <label for="rsk">Resend API key (leave blank to keep the current one)</label>
      <input id="rsk" name="resend_key" type="password" autocomplete="off" spellcheck="false" placeholder="re_…">
      <?php if ($rk !== ''): ?><label style="display:flex;gap:8px;align-items:center;margin-top:10px"><input type="checkbox" name="resend_key_remove" value="1" style="width:auto"> Remove the key (go back to the web host's mail queue)</label><?php endif; ?>
    </div>
    <div class="panel">
      <h2>Clip storage (Cloudflare R2)</h2>
      <?php $r2on = cn_r2() !== null; ?>
      <p>Lets members see the same clips on their phone and computer. Clips upload straight from their device to your Cloudflare R2 bucket and are deleted after 7 days (Silver), 14 days (Gold) or 30 days (Platinum and Corporate). In Cloudflare: <b>R2 → Create bucket</b> (for example <code>clipnow-clips</code>), then <b>R2 → Manage API tokens → Create API token</b> with <b>Admin Read &amp; Write</b> (it lets ClipNow set the bucket up for you), and copy the Access Key ID, Secret Access Key and your Account ID below. Status:
        <b style="color:<?= $r2on && !empty($cfg['r2_ok']) ? 'var(--green, #31C971)' : '#F5C451' ?>"><?= e(!$r2on ? 'Not set up: clips stay on each device' : (!empty($cfg['r2_ok']) ? 'On (bucket ' . $cfg['r2_bucket'] . ')' : 'Keys saved, but the last test failed. Tap Set up and test.')) ?></b></p>
      <div class="grid2">
        <div><label for="r2a">Account ID (only the 32 letters and numbers, not the https:// link: the web host blocks links in forms)</label><input id="r2a" name="r2_account" value="<?= e((string)($cfg['r2_account'] ?? '')) ?>" autocomplete="off" spellcheck="false" placeholder="32 letters and numbers"></div>
        <div><label for="r2b">Bucket name</label><input id="r2b" name="r2_bucket" value="<?= e((string)($cfg['r2_bucket'] ?? '')) ?>" autocomplete="off" spellcheck="false" placeholder="clipnow-clips"></div>
        <div><label for="r2k">Access Key ID</label><input id="r2k" name="r2_key" value="<?= e((string)($cfg['r2_key'] ?? '')) ?>" autocomplete="off" spellcheck="false"></div>
        <div><label for="r2s">Secret Access Key (leave blank to keep the current one)</label><input id="r2s" name="r2_secret" type="password" autocomplete="off" spellcheck="false" placeholder="<?= e(($cfg['r2_secret'] ?? '') !== '' ? 'Saved' : '') ?>"></div>
      </div>
      <p style="margin-top:14px"><button class="btn go" type="submit" name="do" value="r2_setup" formnovalidate>Set up and test</button></p>
      <?php if ($r2on): ?><label style="display:flex;gap:8px;align-items:center;margin-top:10px"><input type="checkbox" name="r2_remove" value="1" style="width:auto"> Turn clip sync off (forget these keys; clips already stored stay in your bucket until it deletes them)</label><?php endif; ?>
    </div>
    <div class="panel">
      <h2>Late-payment notices</h2>
      <p>A membership is late when Stripe can't charge the card (status Past due or Unpaid). Each notice links to a secure page where the member updates their card.</p>
      <div class="grid2">
        <div><label class="check"><input type="checkbox" name="auto_notices" value="1" <?= $cfg['auto_notices'] ? 'checked' : '' ?>> Send notices automatically</label></div>
        <div><label for="sch">Days after going late to send each notice</label><input id="sch" name="schedule" value="<?= e(implode(', ', $cfg['schedule'])) ?>"></div>
        <div><label for="fn">From name</label><input id="fn" name="from_name" value="<?= e($cfg['from_name']) ?>"></div>
        <div><label for="fe">From address</label><input id="fe" name="from_email" type="email" value="<?= e($cfg['from_email']) ?>" required></div>
        <div><label for="rt">Replies go to</label><input id="rt" name="reply_to" type="email" value="<?= e($cfg['reply_to']) ?>"></div>
      </div>
    </div>
    <div class="panel">
      <h2>Who can sign in: owners</h2>
      <p>Owners have full access and manage the Admin users list below. Their 6-digit sign-in code is emailed from <?= e($cfg['from_email']) ?> to every owner address at once. No password is used.</p>
      <label for="aem">Owner emails (one per line)</label>
      <textarea id="aem" name="admin_emails" rows="3" style="width:100%;background:var(--card-2);border:1px solid var(--line);color:var(--text);border-radius:9px;padding:10px 12px;font:inherit"><?= e(implode("\n", cn_admin_emails())) ?></textarea>
    </div>
    <p><button class="btn go">Save settings</button></p>
  </form>
  <?php $roles = cn_roles(); ksort($roles); ?>
  <div class="panel" id="roles">
    <h2>Admin users &amp; roles</h2>
    <p>One list for both ClipNow Admin and the App Planet USA admin. <b style="color:var(--text)">View only (Partner)</b> sees every page except Settings and can't save, change or delete anything, keys included.
      <b style="color:var(--text)">Full admin</b> can do everything. Each person signs in with their own email; their code goes only to them. A change applies right away.</p>
    <?php if ($roles): ?><div class="card scroll" style="margin-bottom:14px"><table>
      <tr><th>Email</th><th>Role</th><th class="hide-sm">Since</th></tr>
      <?php foreach ($roles as $rem => $rr): ?><tr><td><?= e($rem) ?></td><td>
        <?php if ($role === 'owner'): ?><form method="post" class="inline" style="display:flex;gap:6px;flex-wrap:wrap"><input type="hidden" name="csrf" value="<?= e($csrf) ?>"><input type="hidden" name="do" value="roles_save"><input type="hidden" name="email" value="<?= e($rem) ?>">
          <select name="role" aria-label="Role for <?= e($rem) ?>" style="width:auto"><?php foreach (CN_ROLES as $rk => $rl): ?><option value="<?= e($rk) ?>"<?= $rr['role'] === $rk ? ' selected' : '' ?>><?= e($rl) ?></option><?php endforeach; ?><option value="remove">Remove access</option></select>
          <button class="btn">Save</button></form>
        <?php else: ?><?= e(CN_ROLES[$rr['role']]) ?><?php endif; ?></td>
        <td class="hide-sm sub"><?= e(day((int)strtotime((string)($rr['added'] ?? '')))) ?></td></tr><?php endforeach; ?>
    </table></div><?php else: ?><p>Nobody else has access yet.</p><?php endif; ?>
    <?php if ($role === 'owner'): ?>
    <form method="post" class="grid2" style="align-items:end"><input type="hidden" name="csrf" value="<?= e($csrf) ?>"><input type="hidden" name="do" value="roles_save">
      <div><label for="rem">Add a person (their email)</label><input id="rem" type="email" name="email" required autocomplete="off"></div>
      <div><label for="rrole">Role</label><select id="rrole" name="role"><?php foreach (CN_ROLES as $rk => $rl): ?><option value="<?= e($rk) ?>"><?= e($rl) ?></option><?php endforeach; ?></select></div>
      <div><button class="btn go">Add</button></div>
    </form>
    <p style="margin:12px 0 0">They sign in at clipnow.vip/admin or appplanetusa.com/portal (Admin login) with that email.</p>
    <?php else: ?><p>Only the owners can change this list.</p><?php endif; ?>
  </div>
  <div class="panel">
    <h2>What members receive</h2>
    <p>Subject: <b style="color:var(--text)"><?= e($sampleSubject) ?></b></p>
    <pre><?= e($sampleBody) ?></pre>
    <form method="post" class="bar" style="margin:14px 0 0">
      <input type="hidden" name="csrf" value="<?= e($csrf) ?>"><input type="hidden" name="do" value="test_email">
      <input name="to" type="email" placeholder="you@example.com" style="max-width:300px" required>
      <button class="btn">Send me a test</button>
    </form>
  </div>
  <div class="panel">
    <h2>Posts ClipNow turned down</h2>
    <?php
      $rf = cn_dir('posts') . '/refused.jsonl';
      $refused = is_file($rf) ? array_reverse(array_values(array_filter(array_map(fn($l) => json_decode($l, true), array_slice(file($rf, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES), -25))))) : [];
    ?>
    <?php if (!$refused): ?><p>None yet. When a member's post is stopped before it's sent (not connected, daily limit, a file problem, an error from the posting service), it shows here with the reason the member saw.</p><?php else: ?>
    <p>The last <?= count($refused) ?> posts that were stopped before reaching the posting service, with the exact message the member saw.</p>
    <table class="members"><thead><tr><th>When</th><th>Member</th><th>Platforms</th><th>Message shown</th></tr></thead><tbody>
    <?php foreach ($refused as $r): ?>
      <tr><td><?= e(date('M j, g:i:s a', (int)$r['at'])) ?></td><td><?= e($r['email'] ?: '(not signed in)') ?></td><td><?= e(implode(', ', $r['platforms'] ?? []) . (($r['mode'] ?? '') === 'draft' ? ' (draft)' : '') . (($r['schedule'] ?? '') ? ' · scheduled' : '')) ?></td><td><?= e($r['error'] ?? '') ?></td></tr>
    <?php endforeach; ?>
    </tbody></table>
    <?php endif; ?>
  </div>
  <div class="panel">
    <h2>Questions asked in the Ask ClipNow chat</h2>
    <?php
      $cf = CN_DATA . '/chat-log.jsonl';
      $chats = is_file($cf) ? array_reverse(array_values(array_filter(array_map(fn($l) => json_decode($l, true), array_slice(file($cf, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES), -30))))) : [];
    ?>
    <?php if (!$chats): ?><p>None yet. Questions visitors ask the chat on the home and coming-soon pages show here, with the answer they got. Use them to spot gaps in the FAQ.</p><?php else: ?>
    <p>The last <?= count($chats) ?> questions, newest first. Visitors' IP addresses aren't stored.</p>
    <table class="members"><thead><tr><th>When</th><th>Question</th><th>Answer</th></tr></thead><tbody>
    <?php foreach ($chats as $c): ?>
      <tr><td><?= e(date('M j, g:i a', (int)$c['at'])) ?></td><td><?= e($c['q'] ?? '') ?></td><td><?= e(($c['a'] ?? '') !== '' ? $c['a'] : 'No answer: ' . ($c['note'] ?? '')) ?></td></tr>
    <?php endforeach; ?>
    </tbody></table>
    <?php endif; ?>
  </div>
  <div class="panel">
    <h2>Recent emails</h2>
    <?php $ml = cn_mail_recent(15); ?>
    <?php if (!$ml): ?><p>No emails sent yet.</p><?php else: ?>
    <p>"Sent" means the email left ClipNow. Through Resend it reaches the inbox within seconds; through the web host's queue it can take minutes. "Delivery" is what Resend reports back from the inbox provider: <b>Delivered</b> means it reached the inbox (or the spam folder), <b>Still on its way</b> or <b>Delayed</b> means the inbox provider hasn't accepted it yet, <b>Bounced</b> means the address refused it, and <b>Marked as spam</b> means the reader reported it.</p>
    <table class="members"><thead><tr><th>When</th><th>To</th><th>Email</th><th>Sent by</th><th>Time</th><th>Result</th><th>Delivery</th></tr></thead><tbody>
    <?php foreach ($ml as $m): ?>
      <tr><td><?= e(date('M j, g:i:s a', (int)$m['at'])) ?></td><td><?= e($m['to']) ?></td><td><?= e($m['subject']) ?></td><td><?= e($m['via'] === 'resend' ? 'Resend' : 'Web host queue') ?></td><td><?= e(number_format($m['ms'] / 1000, 1)) ?>s</td><td><?= $m['ok'] ? 'Sent' : e('Failed: ' . ($m['error'] ?? '')) ?></td><td><?php
        $ds = !empty($m['rid']) ? cn_resend_status((string)$m['rid']) : '';
        $dl = ['delivered' => 'Delivered', 'sent' => 'Still on its way', 'queued' => 'Still on its way', 'scheduled' => 'Still on its way', 'delivery_delayed' => 'Delayed', 'bounced' => 'Bounced', 'complained' => 'Marked as spam', 'failed' => 'Failed', 'opened' => 'Delivered (opened)', 'clicked' => 'Delivered (link tapped)', 'canceled' => 'Canceled'];
        echo e($ds === '' ? (empty($m['rid']) ? '–' : 'Unknown') : ($dl[$ds] ?? $ds));
      ?></td></tr>
    <?php endforeach; ?>
    </tbody></table>
    <?php endif; ?>
  </div>
<?php endif; ?>
<?php endif; ?>
</div>
</body>
</html>
