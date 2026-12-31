<?php
/* Spark Studios: Studio Pass (monthly credits) and referrals. Joseph, 2026-12-24 (plan: docs/spark-studio/STUDIO-PASS.md).
 *
 * Studio Pass: a Stripe subscription. The first month's credits are added when the person comes back from paying
 *   (st_settle_checkout), every renewal by the hourly watch (watch.php reads paid invoices). Each invoice is credited once
 *   (ledger ref stripe-inv:<id>). Cancelling is done on Stripe's own customer page (st_pass_portal): the pass runs to the
 *   end of the month already paid, and credits never expire. Stripe price and portal ids live on the server in
 *   studio-data/pass-stripe.json (made once by the owner's setup step), so test and live keys each have their own.
 *
 * Referrals: every account has a share link (?r=CODE). A new account that arrives through it gets ST_REF_FRIEND extra
 *   credits; the person who shared gets ST_REF_REWARD credits when that friend first pays $10 or more. No reward for the
 *   same network address or the same card, at most ST_REF_MONTH_MAX rewards a month, and the watch takes a reward back
 *   if the friend's payment is refunded or disputed. */
declare(strict_types=1);

// Prices lowered on 2026-12-31 (Joseph: "$1.99 2.99 and 3.99"; 220 / 350 / 480 credits). New Stripe prices in pass-stripe.json.
const ST_PASSES = [
  'starter'  => ['label' => 'Starter',  'cents' => 199,  'credits' => 220],
  'creator'  => ['label' => 'Creator',  'cents' => 299,  'credits' => 350],
  'business' => ['label' => 'Business', 'cents' => 399,  'credits' => 480],
];
const ST_PASS_KIT_OFF = 10;     // Business pass: % off the Business suite
const ST_REF_FRIEND = 100;      // extra welcome credits for a friend who signs up through a share link
const ST_REF_REWARD = 500;      // for the person who shared, after the friend's first payment of ST_REF_MIN_CENTS or more
const ST_REF_MIN_CENTS = 1000;
const ST_REF_MONTH_MAX = 20;

function st_pass_stripe(): array { return st_read(ST_DATA . '/pass-stripe.json', []); }
/** The active pass of an account, or []. Past-due counts as active while Stripe retries the card. */
function st_pass(array $u): array {
  $p = $u['pass'] ?? [];
  if (!$p || !isset(ST_PASSES[$p['plan'] ?? '']) || !in_array($p['status'] ?? '', ['active', 'past_due', 'trialing'], true)) return [];
  return $p + ST_PASSES[$p['plan']];
}
/** What the Business suite costs this account. */
function st_kit_price(array $u): int {
  return ($u && (st_pass($u)['plan'] ?? '') === 'business') ? intdiv(ST_KIT_PRICE * (100 - ST_PASS_KIT_OFF), 100) : ST_KIT_PRICE;
}
/** For the page: the pass, plus what it will do next. */
function st_pass_public(array $u): array {
  $p = st_pass($u);
  if (!$p) return [];
  return ['plan' => $p['plan'], 'label' => $p['label'], 'credits' => $p['credits'], 'cents' => $p['cents'],
    'ends' => !empty($p['cancel_at_end']), 'until' => (int)($p['period_end'] ?? 0), 'late' => ($p['status'] ?? '') === 'past_due'];
}

/** Opens Stripe's payment page for a pass. Returns [url] or [error, http code]. */
function st_pass_checkout(array $u, string $plan): array {
  $pl = ST_PASSES[$plan] ?? null; $mode = st_stripe_mode();
  if (!$pl) return ['error' => 'Pick a pass.', 'code' => 422];
  if ($mode === '') return ['error' => 'Payments are paused for a moment. Please try again shortly.', 'code' => 503];
  if (st_pass($u)) return ['error' => 'You already have a Studio Pass. Tap "Manage or cancel" to change it.', 'code' => 409];
  $ids = st_pass_stripe();
  $item = ['quantity' => 1];
  if (!empty($ids[$mode]['prices'][$plan])) $item['price'] = $ids[$mode]['prices'][$plan];
  elseif ($mode === 'test') $item['price_data'] = ['currency' => 'usd', 'unit_amount' => $pl['cents'], 'recurring' => ['interval' => 'month'],
    'product_data' => ['name' => 'Spark Studios ' . $pl['label'] . ' Pass (' . number_format($pl['credits']) . ' credits a month)', 'tax_code' => ST_TAX_CODE]];
  else return ['error' => 'Payments are paused for a moment. Please try again shortly.', 'code' => 503];
  $meta = ['uid' => $u['id'], 'pass' => $plan, 'site' => 'spark-studio'];
  $p = ['mode' => 'subscription', 'allow_promotion_codes' => 'true', 'success_url' => ST_SITE . '/paid.php?sid={CHECKOUT_SESSION_ID}', 'cancel_url' => ST_SITE . '/#pricing',   // promo code box (2026-12-24)
    'client_reference_id' => $u['id'], 'metadata' => $meta, 'subscription_data' => ['metadata' => $meta], 'line_items' => [$item]];
  if (!empty($u['stripe_customer'])) $p['customer'] = $u['stripe_customer']; else $p['customer_email'] = $u['email'];
  $s = st_stripe('POST', '/v1/checkout/sessions', $p);
  if (empty($s['url'])) { st_log('pass checkout failed', ['error' => $s['error']['message'] ?? '?']); return ['error' => 'We could not open the payment page. Please try again.', 'code' => 502]; }
  st_locked('credits', function () use ($u, $s) {
    $x = st_user($u['id']);
    $x['checkouts'] = array_slice(array_merge($x['checkouts'] ?? [], [['id' => $s['id'], 't' => time()]]), -20);
    st_save_user($x);
  });
  return ['url' => $s['url']];
}

/** Stripe's own page to cancel the pass or change the card. Returns [url] or [error, code]. */
function st_pass_portal(array $u): array {
  $cus = (string)($u['stripe_customer'] ?? ($u['pass']['customer'] ?? ''));
  if ($cus === '') return ['error' => 'We could not find your pass. Please use Contact us.', 'code' => 404];
  $p = ['customer' => $cus, 'return_url' => ST_SITE . '/#create'];
  $cfg = st_pass_stripe()[st_stripe_mode()]['portal'] ?? '';
  if ($cfg !== '') $p['configuration'] = $cfg;
  $s = st_stripe('POST', '/v1/billing_portal/sessions', $p);
  if (empty($s['url'])) { st_log('pass portal failed', ['error' => $s['error']['message'] ?? '?']); return ['error' => 'We could not open the page. Please try again, or use Contact us.', 'code' => 502]; }
  return ['url' => $s['url']];
}

/** A paid pass checkout: save the pass on the account and add the first month. */
function st_pass_settle_session(array $s, string $sid): bool {
  $uid = (string)($s['metadata']['uid'] ?? ''); $plan = (string)($s['metadata']['pass'] ?? '');
  if ($uid === '' || !isset(ST_PASSES[$plan]) || !st_user($uid)) { st_log('pass settle skipped', ['sid' => substr($sid, 0, 24), 'reason' => 'no metadata']); return false; }
  $sub = is_array($s['subscription'] ?? null) ? (string)$s['subscription']['id'] : (string)($s['subscription'] ?? '');
  $cus = is_array($s['customer'] ?? null) ? (string)$s['customer']['id'] : (string)($s['customer'] ?? '');
  $inv = is_array($s['invoice'] ?? null) ? (string)$s['invoice']['id'] : (string)($s['invoice'] ?? '');
  st_locked('credits', function () use ($uid, $plan, $sub, $cus, $sid) {
    $u = st_user($uid);
    if (($u['pass']['sub'] ?? '') !== $sub) $u['pass'] = ['plan' => $plan, 'sub' => $sub, 'customer' => $cus, 'status' => 'active', 'since' => date('c')];
    if ($cus !== '') $u['stripe_customer'] = $cus;
    $u['checkouts'] = array_values(array_filter($u['checkouts'] ?? [], fn($c) => $c['id'] !== $sid));
    st_save_user($u);
  });
  if ($sub !== '') st_pass_sync($uid);
  return $inv !== '' && st_pass_credit_invoice($inv);
}

/** Adds a paid pass invoice's credits, once. True when this invoice is (now) credited. */
function st_pass_credit_invoice(string $id, array $inv = []): bool {
  if (!preg_match('/^in_[A-Za-z0-9_]+$/', $id)) return false;
  if (!$inv) $inv = st_stripe('GET', '/v1/invoices/' . $id);
  $sd = $inv['parent']['subscription_details'] ?? $inv['subscription_details'] ?? [];
  $meta = $sd['metadata'] ?? []; $uid = (string)($meta['uid'] ?? ''); $pl = ST_PASSES[$meta['pass'] ?? ''] ?? null;
  if (($inv['status'] ?? '') !== 'paid' || ($meta['site'] ?? '') !== 'spark-studio' || $uid === '' || !$pl) return false;
  $u = st_user($uid);
  if (!$u) return false;
  if (in_array('stripe-inv:' . $id, $u['refs'] ?? [], true)) return true;
  // The price before tax must be the pass price (a changed price or a coupon is looked at by hand).
  if ((int)($inv['subtotal'] ?? -1) !== $pl['cents']) { st_log('pass invoice skipped', ['inv' => $id, 'reason' => 'amount', 'subtotal' => $inv['subtotal'] ?? null]); return false; }
  $pi = st_invoice_pi($inv);
  $mode = !empty($inv['livemode']) ? 'live' : 'test';
  if (!st_credit($uid, $pl['credits'], 'Studio Pass ' . $pl['label'] . ' (' . $mode . ')', 'stripe-inv:' . $id)) return false;
  // Kept so the watch can take the credits back if this payment is refunded or disputed.
  if ($pi !== '') st_locked('payments', function () use ($pi, $uid, $pl, $id) {
    $m = st_read(ST_DATA . '/pass-payments.json', []);
    $m[$pi] = ['uid' => $uid, 'credits' => $pl['credits'], 'cents' => $pl['cents'], 'inv' => $id, 't' => time()];
    st_write(ST_DATA . '/pass-payments.json', $m);
  });
  st_ref_paid($uid, $pl['cents'], $pi);
  return true;
}
/** The payment behind an invoice (Stripe's newer versions list it under invoice payments). */
function st_invoice_pi(array $inv): string {
  if (!empty($inv['payment_intent'])) return is_array($inv['payment_intent']) ? (string)$inv['payment_intent']['id'] : (string)$inv['payment_intent'];
  $r = st_stripe('GET', '/v1/invoice_payments?invoice=' . rawurlencode((string)($inv['id'] ?? '')) . '&limit=3');
  foreach ($r['data'] ?? [] as $p) if (($p['status'] ?? '') === 'paid' && !empty($p['payment']['payment_intent'])) return (string)$p['payment']['payment_intent'];
  return '';
}

/** Copies the subscription's state from Stripe onto the account (status, cancel at month end, paid-until date). */
function st_pass_sync(string $uid): void {
  $u = st_user($uid); $sub = (string)($u['pass']['sub'] ?? '');
  if ($sub === '') return;
  $s = st_stripe('GET', '/v1/subscriptions/' . rawurlencode($sub));
  if (empty($s['id'])) return;
  $end = (int)($s['items']['data'][0]['current_period_end'] ?? $s['current_period_end'] ?? 0);
  st_locked('credits', function () use ($uid, $sub, $s, $end) {
    $u = st_user($uid);
    if (($u['pass']['sub'] ?? '') !== $sub) return;
    $u['pass']['status'] = (string)$s['status'];
    $u['pass']['cancel_at_end'] = !empty($s['cancel_at_period_end']) || !empty($s['cancel_at']);
    if ($end) $u['pass']['period_end'] = $end;
    $u['pass']['synced'] = time();
    st_save_user($u);
  });
}

/* ---------- referrals ---------- */
/** The account's share code, made the first time it is asked for. */
function st_ref_code(array $u): string {
  if (!empty($u['ref_code'])) return (string)$u['ref_code'];
  return (string)st_locked('credits', function () use ($u) {
    $x = st_user($u['id']);
    if (!empty($x['ref_code'])) return $x['ref_code'];
    $idx = st_read(ST_DATA . '/refs.json', []);
    do { $code = strtolower(substr(preg_replace('/[^A-Za-z0-9]/', '', st_id(9)), 0, 7)); } while (isset($idx[$code]) || strlen($code) < 7);
    $idx[$code] = $x['id']; st_write(ST_DATA . '/refs.json', $idx);
    $x['ref_code'] = $code; st_save_user($x);
    return $code;
  });
}
function st_ref_owner(string $code): string {
  $code = strtolower(preg_replace('/[^a-z0-9]/i', '', $code));
  return $code === '' ? '' : (string)(st_read(ST_DATA . '/refs.json', [])[$code] ?? '');
}
function st_ref_public(array $u): array {
  return ['link' => ST_SITE . '/?r=' . st_ref_code($u), 'joined' => (int)($u['ref_joined'] ?? 0), 'earned' => (int)($u['ref_earned'] ?? 0),
    'friend' => ST_REF_FRIEND, 'reward' => ST_REF_REWARD, 'by' => !empty($u['ref_by'])];
}
/** Called inside st_user_for_email (already under the credits lock) for a brand-new account. */
function st_ref_join(array &$u, string $code): void {
  $rid = st_ref_owner($code);
  if ($rid === '' || $rid === $u['id']) return;
  $r = st_user($rid);
  if (!$r || !empty($r['suspended'])) return;
  // Same network address as the person who shared, or this network/email already had a sign-up gift: no bonus.
  if (($r['ip'] ?? '') === st_ip() || (($r['net'] ?? '') !== '' && $r['net'] === st_net()) || !empty($u['gift_skipped'])) { $u['ref_blocked'] = 'same network'; st_log('referral skipped', ['why' => 'same network']); return; }
  $u['ref_by'] = $rid;
  $u['credits'] += ST_REF_FRIEND; st_ledger($u, ST_REF_FRIEND, 'friend bonus (invited by a friend)', 'ref-join');
  $r['ref_joined'] = (int)($r['ref_joined'] ?? 0) + 1; st_save_user($r);
}
/** A payment by $uid: remember the card, and reward the friend who invited them (first payment of $10 or more). */
function st_ref_paid(string $uid, int $cents, string $pi): void {
  $fp = st_card_fingerprint($pi);
  $u = st_user($uid);
  if (!$u) return;
  $rid = (string)($u['ref_by'] ?? '');
  $want = $rid !== '' && empty($u['ref_paid']) && $cents >= ST_REF_MIN_CENTS;
  $mail = '';
  st_locked('credits', function () use ($uid, $rid, $want, $fp, $pi, &$mail) {
    $u = st_user($uid);
    if ($fp !== '' && !in_array($fp, $u['cards'] ?? [], true)) $u['cards'] = array_slice(array_merge($u['cards'] ?? [], [$fp]), -10);
    if (!$want || !empty($u['ref_paid'])) { st_save_user($u); return; }
    $r = st_user($rid); $mo = date('Y-m');
    $n = ($r['ref_month'] ?? '') === $mo ? (int)($r['ref_month_n'] ?? 0) : 0;
    $why = !$r ? 'gone' : (!empty($r['suspended']) ? 'paused' : (($fp !== '' && in_array($fp, $r['cards'] ?? [], true)) ? 'same card' : ($n >= ST_REF_MONTH_MAX ? 'monthly limit' : '')));
    $u['ref_paid'] = ['to' => $rid, 'pi' => $pi, 't' => time()] + ($why !== '' ? ['skipped' => $why] : []);
    st_save_user($u);
    if ($why !== '') { st_log('referral reward skipped', ['why' => $why]); return; }
    $ref = 'ref:' . $uid;
    if (!in_array($ref, $r['refs'] ?? [], true)) {
      $r['credits'] += ST_REF_REWARD; $r['refs'][] = $ref; st_ledger($r, ST_REF_REWARD, 'referral reward (a friend you invited paid)', $ref);
      $r['ref_earned'] = (int)($r['ref_earned'] ?? 0) + 1; $r['ref_month'] = $mo; $r['ref_month_n'] = $n + 1;
      st_save_user($r); $mail = (string)$r['email'];
    }
  });
  if ($mail !== '') st_mail($mail, 'You earned $5 in Spark Studios credits',
    "Good news: a friend you invited to Spark Studios just completed their first purchase, so we added " . ST_REF_REWARD . " credits (\$5) to your account.\n\n"
    . "Keep sharing your link (tap \"Share & earn\" in the studio). Thank you for telling people about us!\n\n" . ST_SITE . "/#create");
}
function st_card_fingerprint(string $pi): string {
  if ($pi === '') return '';
  $p = st_stripe('GET', '/v1/payment_intents/' . rawurlencode($pi) . '?expand[]=payment_method');
  return (string)($p['payment_method']['card']['fingerprint'] ?? '');
}
/** Refund or chargeback on a payment by $uid: take back the reward their inviter got for it. Returns credits taken. */
function st_ref_reverse(string $uid, string $pi, string $why, bool $dry): int {
  $u = st_user($uid); $rp = $u['ref_paid'] ?? [];
  if (!$rp || ($rp['pi'] ?? '') !== $pi || !empty($rp['skipped']) || !empty($rp['reversed'])) return 0;
  $r = st_user((string)$rp['to']);
  if (!$r) return 0;
  $take = min(ST_REF_REWARD, (int)$r['credits']);
  if ($dry) return $take;
  if ($take > 0) st_credit($r['id'], -$take, 'referral reward taken back (' . $why . ')', 'ref-back:' . $uid);
  st_locked('credits', function () use ($uid) { $u = st_user($uid); $u['ref_paid']['reversed'] = time(); st_save_user($u); });
  return $take;
}
