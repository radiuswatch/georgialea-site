<?php
// Affiliate program API (open to anyone with an email).
//
// GET  ?t=<token>          → sign-in link from the email: signs in and opens /affiliates
// GET  ?check=<code>      → {ok}: is it a working affiliate code? (the "Have a code?" step before checkout)
// GET  ?click=<code>       → count a visit through an affiliate link (the site calls this once)
// GET                      → the signed-in affiliate's dashboard
// POST action=join         → {email, name, agree}: creates the account if new, emails a sign-in link
// POST action=details      → {name, pay, handle}: name, payout method (Apple Pay or Zelle) and its phone or email
// POST action=add_store    → {agree}: add the App Planet USA Dog Lovers / Cat Lovers store program to the same account
// POST action=logout
declare(strict_types=1);
require __DIR__ . '/../admin/lib.php';
header('Cache-Control: no-store');

try {
  if ($_SERVER['REQUEST_METHOD'] === 'GET' && isset($_GET['t'])) {
    $id = cn_aff_use_link((string)$_GET['t']);
    if ($id) cn_aff_start_session($id);
    header('Location: ' . CN_SITE . '/affiliates' . ($id ? '?aff=ok' : '?aff=expired'), true, 303);
    exit;
  }
  // "Have a code?" step before checkout (Joseph, 2026-12-08): is this a working affiliate code? Says only yes or no.
  if ($_SERVER['REQUEST_METHOD'] === 'GET' && isset($_GET['check'])) {
    $code = strtolower(trim((string)$_GET['check'])); $ip = (string)($_SERVER['REMOTE_ADDR'] ?? ''); $ok = false;
    if (preg_match('/^[a-z0-9_-]{3,40}$/', $code) && cn_rate_ok('affcheck:' . $ip, 30)) {
      $affs = cn_affs(); $id = $affs['codes'][$code] ?? ''; $ok = $id !== '' && (($affs['by_id'][$id]['status'] ?? '') === 'active');
    }
    cn_json_out(['ok' => $ok, 'code' => $ok ? $code : '']);
  }
  if ($_SERVER['REQUEST_METHOD'] === 'GET' && isset($_GET['click'])) {
    $code = strtolower((string)$_GET['click']);
    $ip = (string)($_SERVER['REMOTE_ADDR'] ?? '');
    if (preg_match('/^[a-z0-9_-]{3,40}$/', $code) && cn_rate_ok('affclick:' . $code . ':' . $ip, 1)) {
      // Load (2026-12-01): one appended line per click; cn_aff_fold_clicks() adds them to the totals
      // (on each dashboard view and every 5 minutes), so visits never wait on the affiliates file lock.
      file_put_contents(CN_DATA . '/aff-clicks.jsonl', $code . "\n", FILE_APPEND | LOCK_EX);
    }
    cn_json_out(['ok' => true]);
  }
  if ($_SERVER['REQUEST_METHOD'] === 'GET') {
    try { cn_aff_fold_clicks(); } catch (Throwable $e) {}
    $a = cn_aff_current();
    if ($a) cn_aff_sync_if_stale();   // fresh sales when the dashboard opens (2026-12-08)
    if (!$a) cn_json_out(['ok' => false, 'signedIn' => false], 401);
    $s = cn_aff_summary($a);
    $list = array_map(fn($r) => ['date' => $r['created'], 'who' => $r['who'], 'plan' => $r['plan'], 'status' => $r['status'],
      'commission_cents' => $r['commission_cents'] + array_sum(array_map(fn($x) => $x['status'] === 'earned' ? $x['cents'] : 0, $r['renewals'] ?? [])),
      'monthly_payments' => count(array_filter($r['renewals'] ?? [], fn($x) => $x['status'] === 'earned')), 'payable_at' => $r['payable_at'], 'why' => $r['why'] ?? ''], $s['list']);   // every referral, not only the latest (2026-12-08)
    unset($s['list']);
    $disc = ['code' => '', 'used' => false]; try { $disc = cn_aff_own_promo($a); } catch (Throwable $e) {}
    $store = null; try { $store = cn_store_view($a['email']); } catch (Throwable $e) {}   // the same account on the stores (2026-12-08)
    cn_json_out(['ok' => true, 'store' => $store, 'me' => ['name' => $a['name'], 'email' => $a['email'], 'code' => $a['code'], 'handle' => $a['handle'],
      'link' => CN_SITE . '/?ref=' . $a['code'], 'clicks' => (int)($a['clicks'] ?? 0)], 'stats' => $s, 'referrals' => $list,
      'rate' => CN_AFF_RATE, 'hold_days' => CN_AFF_HOLD_DAYS, 'discount' => $disc,
      'bonus' => cn_aff_bonus_on(time()), 'bonus_until' => 'January 31, 2027',
      'influencer' => cn_aff_is_influencer($a), 'inf_rate' => CN_INF_RATE, 'inf_months' => 6]);
  }

  if ($_SERVER['REQUEST_METHOD'] !== 'POST' || !cn_same_origin()) cn_json_out(['ok' => false, 'error' => 'bad request'], 400);
  $in = json_decode((string)file_get_contents('php://input'), true) ?: [];
  $act = (string)($in['action'] ?? '');

  if ($act === 'join') {
    $email = strtolower(trim((string)($in['email'] ?? '')));
    $name = mb_substr(trim(preg_replace('/\s+/u', ' ', (string)($in['name'] ?? ''))), 0, 60);
    if (!filter_var($email, FILTER_VALIDATE_EMAIL)) cn_json_out(['ok' => false, 'error' => 'Enter a valid email address.'], 422);
    $exists = isset(cn_affs()['emails'][$email]);
    $st = cn_store_aff($email);   // one account on every site (2026-12-08): already a store affiliate counts as registered
    if (!$exists && !$st && empty($in['agree'])) cn_json_out(['ok' => false, 'error' => 'Please agree to the affiliate terms.'], 422);
    if (!$exists && $name === '') $name = (string)($st['name'] ?? '');
    if (!$exists && $name === '') cn_json_out(['ok' => false, 'error' => 'Add your name.'], 422);
    if (!cn_rate_ok('afflogin:' . $email, 5) || !cn_rate_ok('affloginip:' . ($_SERVER['REMOTE_ADDR'] ?? ''), 20)) cn_json_out(['ok' => false, 'error' => 'Too many tries. Wait 15 minutes.'], 429);
    $a = $exists ? cn_affs()['by_id'][cn_affs()['emails'][$email]] : cn_aff_join($email, $name, $st ? strtolower((string)$st['code']) : '');
    if ($a['status'] !== 'active') cn_json_out(['ok' => false, 'error' => 'This affiliate account is closed. Contact us if you think that’s a mistake.'], 403);
    $storeNew = false;
    if (!$st && !empty($in['agree'])) { try { $storeNew = cn_store_join($a) !== ''; } catch (Throwable $e) {} }   // the same sign-up enrolls them in the stores
    $sent = cn_aff_send_link($a);
    // new: brand new everywhere · added: was a store affiliate, ClipNow added to the same account · already: had a ClipNow account
    cn_json_out(['ok' => $sent, 'error' => $sent ? '' : 'We couldn’t send the email. Please try again.', 'new' => !$exists,
      'kind' => $exists ? 'already' : ($st ? 'added' : 'new'), 'store_new' => $storeNew]);
  }

  $a = cn_aff_current();
  if (!$a) cn_json_out(['ok' => false, 'error' => 'Please sign in again.'], 401);
  if ($act === 'details') {
    $name = mb_substr(trim(preg_replace('/\s+/u', ' ', (string)($in['name'] ?? ''))), 0, 60);
    $handle = mb_substr(trim(preg_replace('/\s+/u', ' ', (string)($in['handle'] ?? ''))), 0, 120);
    if ($name === '') cn_json_out(['ok' => false, 'error' => 'Add your name.'], 422);
    // Payouts by Apple Pay or Zelle only (Joseph, 2026-12-08): saved as "Apple Pay: <phone or email>" or "Zelle: <phone or email>".
    $pay = (string)($in['pay'] ?? '');
    if ($handle !== '' || $pay !== '') {
      if (!in_array($pay, ['Apple Pay', 'Zelle'], true)) cn_json_out(['ok' => false, 'error' => 'Choose Apple Pay or Zelle.'], 422);
      $dg = preg_replace('/\D/', '', $handle);
      if (!filter_var($handle, FILTER_VALIDATE_EMAIL) && strlen($dg) !== 10 && !(strlen($dg) === 11 && $dg[0] === '1'))
        cn_json_out(['ok' => false, 'error' => 'Enter the phone number or email you use for ' . $pay . '.'], 422);
      $handle = $pay . ': ' . $handle;
    }
    cn_locked('affiliates.json', function (&$d) use ($a, $name, $handle) { $d['by_id'][$a['id']]['name'] = $name; $d['by_id'][$a['id']]['handle'] = $handle; });
    try { cn_store_set_pay($a['email'], $handle); } catch (Throwable $e) {}   // the store side of the same account pays to the same place
    cn_json_out(['ok' => true]);
  }
  if ($act === 'add_store') {   // older ClipNow affiliates: add the Dog Lovers / Cat Lovers stores to the same account (2026-12-08)
    if (empty($in['agree'])) cn_json_out(['ok' => false, 'error' => 'Please agree to the store affiliate terms.'], 422);
    $c = ''; try { $c = cn_store_join($a); } catch (Throwable $e) {}
    cn_json_out(['ok' => $c !== '', 'error' => $c !== '' ? '' : 'Couldn’t add the stores right now. Please try again.']);
  }
  if ($act === 'logout') { cn_aff_end_session(); cn_json_out(['ok' => true]); }
  cn_json_out(['ok' => false, 'error' => 'Unknown action.'], 400);
} catch (Throwable $e) {
  cn_json_out(['ok' => false, 'error' => 'Something went wrong. Please try again.'], 500);
}
