<?php
// My orders (Joseph, 2026-12-03): buyers sign in with only their email (6-digit code) to see every order from the creator
// stores, get a fresh download link, and start a new personalized book. ?c=<creator> sets the look (default: Dog Lovers).
// Separate from the client portal: its own codes (cs_buyer_*) and $_SESSION['buyer'].
require_once __DIR__ . '/creator-store.php';
require_once __DIR__ . '/ratelimit.php';
start_session();
$cid = (string)($_GET['c'] ?? $_SESSION['buyer_c'] ?? 'doglovers'); if (!preg_match('/^[a-z]{2,12}$/', $cid) || !isset(CS_PAGES[$cid]) || !cs_creator($cid)) $cid = 'doglovers';
$_SESSION['buyer_c'] = $cid; $c = cs_creator($cid); $L = CS_PAGES[$cid];
$msg = ''; $bad = false; $step = 'email';
if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') {
  if (!csrf_ok()) { $msg = 'Please try again.'; $bad = true; }
  else switch ((string)($_POST['a'] ?? '')) {
    case 'send':
      form_rate_guard('buyer-code', 20);
      $e = norm_email((string)($_POST['email'] ?? ''));
      if ($e === '' || !filter_var($e, FILTER_VALIDATE_EMAIL)) { $msg = 'Please type your email address.'; $bad = true; break; }
      $err = cs_buyer_send_code($e, $cid);
      if ($err === '' || strpos($err, 'just sent') !== false) { $_SESSION['buyer_pending'] = $e; $step = 'code'; $msg = $err ?: 'We emailed a 6-digit code to ' . $e . '.'; }
      else { $msg = $err; $bad = true; }
      break;
    case 'code':
      $e = (string)($_SESSION['buyer_pending'] ?? '');
      if ($e !== '' && cs_buyer_check_code($e, (string)($_POST['code'] ?? ''))) { session_regenerate_id(true); $_SESSION['buyer'] = $e; unset($_SESSION['buyer_pending']); header('Location: my-orders.php?c=' . $cid, true, 303); exit; }
      $step = 'code'; $msg = 'That code didn\'t work. Check the newest email, or send a new code.'; $bad = true;
      break;
    case 'link':
      if (!empty($_SESSION['buyer'])) $msg = cs_buyer_resend(preg_replace('/[^A-Za-z0-9_]/', '', (string)($_POST['sid'] ?? '')), $_SESSION['buyer']);
      break;
    case 'out':
      unset($_SESSION['buyer'], $_SESSION['buyer_pending']); header('Location: my-orders.php?c=' . $cid, true, 303); exit;
  }
}
if (empty($_SESSION['buyer']) && !empty($_SESSION['buyer_pending']) && $step === 'email' && !isset($_GET['again'])) $step = 'code';
$me = (string)($_SESSION['buyer'] ?? '');
header('X-Robots-Tag: noindex');
st_head('My orders · ' . cs_owner(['id' => $cid] + $c) . 'Store', 'Sign in with your email to see your orders.', cs_orders_url($cid), $L['accent'], $L['bg'], '', cs_wall($cid));
echo '<style>.ord{display:grid;grid-template-columns:1fr auto;gap:10px 16px;align-items:center;padding:16px;border-radius:16px;background:#ffffff10;border:1px solid #ffffff22;margin:12px 0}.ord h3{margin:0 0 4px;font-size:17px}'
  . '.ord .st{display:inline-block;font-size:12px;font-weight:800;padding:3px 9px;border-radius:99px;margin-left:6px;vertical-align:2px}.st.mk{background:#F5C451;color:#1a1300}.st.ok{background:#31C971;color:#05210f}'
  . '.ord form{margin:0}.ord .btn{width:auto;padding:11px 16px;font-size:14px}@media(max-width:560px){.ord{grid-template-columns:1fr}}.box{max-width:460px;margin:20px auto}.acts{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin:18px 0}.acts .btn{width:auto;padding:13px 20px}</style>';
echo '<header class="top"><h1>My orders</h1><p class="lead">' . ($me ? 'Signed in as <b>' . h($me) . '</b>' : 'Your orders are always here. Sign in with just your email: we\'ll send you a 6-digit code. No password needed.') . '</p>'
  . '<a class="ai" href="/' . h($cid) . '/store/" style="text-decoration:none">← ' . h(cs_owner(['id' => $cid] + $c)) . 'Store</a></header>';
if ($msg) echo '<p class="msg' . ($bad ? ' bad' : '') . '">' . h($msg) . '</p>';
if (!$me) {
  echo '<div class="box"><form class="f" method="post" action="my-orders.php?c=' . h($cid) . '">' . csrf_field();
  if ($step === 'code') echo '<input type="hidden" name="a" value="code"><label>6-digit code<input name="code" inputmode="numeric" autocomplete="one-time-code" maxlength="8" required autofocus></label><button class="btn" type="submit" style="margin-top:14px">Sign in</button>'
    . '<p class="small">Sent to ' . h((string)($_SESSION['buyer_pending'] ?? '')) . '. It works for 15 minutes. <a href="my-orders.php?c=' . h($cid) . '&amp;again=1">Use a different email or send a new code</a></p>';
  else echo '<input type="hidden" name="a" value="send"><label>Your email<input type="email" name="email" autocomplete="email" required autofocus placeholder="you@example.com"></label><button class="btn" type="submit" style="margin-top:14px">Email me a code</button>'
    . '<p class="small">Use the email you paid with, and you\'ll see every order. New here? Sign in anyway, then make your first book.</p>';
  echo '</form></div>';
} else {
  $sales = array_filter(cs_sales()['sales'], fn($x) => hash_equals((string)($x['email'] ?? ''), $me));
  uasort($sales, fn($a, $b) => strcmp($b['date'], $a['date']));
  $PO = cs_pers_orders();
  echo '<div class="acts">' . (!empty($L['pers']) ? '<a class="btn" href="/' . h($cid) . '/personalized/">🎁 Make a new personalized book</a>' : '') . '<a class="btn alt" href="/' . h($cid) . '/store/">Shop the store</a></div>';
  if (!$sales) echo '<p class="msg">No orders for ' . h($me) . ' yet. When you buy something with this email, it shows up here.</p>';
  foreach ($sales as $sid => $x) {
    $po = !empty($x['pers']) ? ($PO[$x['pers']] ?? null) : null; $making = !empty($x['pers']) && empty($x['pfile']);
    echo '<div class="ord"><div><h3>' . h($x['product']) . ($x['pers'] ?? '' ? ($making ? '<span class="st mk">Being made</span>' : '<span class="st ok">Ready</span>') : '') . '</h3>'
      . '<p class="small" style="margin:0">' . h(fmt_date($x['date'])) . ' · ' . h(money((float)$x['amount'])) . ' · Order ' . h($x['ref']) . ' · Downloadable PDF</p>'
      . ($po ? '<p class="small" style="margin:4px 0 0">' . h($po['occasion']) . ($po['banner'] ? ' · "' . h($po['banner']) . '"' : '') . ($po['from'] ? ' · ' . h($po['from']) : '') . ' · ' . count($po['photos']) . ' photos · designs from ' . h($po['book']) . '</p>' : '')
      . ($making ? '<p class="small" style="margin:4px 0 0">We email your PDF within ' . CS_PERS_HOURS . ' hours of your order.</p>' : '') . '</div>';
    if (!$making) echo '<form method="post" action="my-orders.php?c=' . h($cid) . '">' . csrf_field() . '<input type="hidden" name="a" value="link"><input type="hidden" name="sid" value="' . h($sid) . '"><button class="btn" type="submit">Email me a download link</button></form>';
    echo '</div>';
  }
  echo '<form method="post" action="my-orders.php?c=' . h($cid) . '" style="text-align:center;margin-top:24px">' . csrf_field() . '<input type="hidden" name="a" value="out"><button class="btn alt" type="submit" style="width:auto;padding:10px 18px">Sign out</button></form>';
}
st_foot();
