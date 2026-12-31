<?php
/** Emma & Bailey Coloring Club (Joseph, 2026-12-17: "Write up the coloring club plan" → "Yes" to the plan with the recommended choices).
 *  Page: appplanetusa.com/doglovers/club/ (doglovers/club/index.php → club_page()). Members' own page: /doglovers/club/?t=<token> ("My Club").
 *  Plans: Monthly $4.99 (1 child), Family $7.99 (up to 3 children), Yearly $49 (1 child). Launch offer: first month $1 on Monthly and
 *  Family until CLUB_OFFER_UNTIL. Public links (store banner) appear from CLUB_OPENS; the page itself works before that for testing.
 *  Checkout: Stripe subscription, client_reference_id CLB-<id>, metadata kind coloring_club (stripe-events.php sends those events here).
 *  Data: portal-data/coloring-club.json {members}; packs in portal-data/club/: <YYYY-MM>.pdf (the pack) + <YYYY-MM>.json
 *  ({"title":"Snow Pups","video":"https://…"}; the pack counts as ready once both files are there), optional art for the name page and
 *  certificate: <YYYY-MM>-name.jpg / <YYYY-MM>-cert.jpg (else default-name.jpg / default-cert.jpg, else a plain page); font.ttf sets the names.
 *  Monthly: club_tick() (from cs_sweep) emails every active member once the month's pack is ready; a new member gets the current pack at once.
 *  Privacy: only the parent's email and the children's first names are kept. Never printed in reports, never in the repo. */
if (basename($_SERVER['SCRIPT_FILENAME'] ?? '') === 'coloring-club.php') { http_response_code(404); exit; }
require_once __DIR__ . '/creator-store.php';

const CLUB_CID = 'doglovers';
const CLUB_NAME = 'Emma & Bailey Coloring Club';
const CLUB_URL = CS_SITE . '/doglovers/club/';
const CLUB_PLANS = [
  'monthly' => ['label' => 'Monthly', 'cents' => 499, 'every' => 'month', 'kids' => 1, 'offer' => 100],
  'family'  => ['label' => 'Family', 'cents' => 799, 'every' => 'month', 'kids' => 3, 'offer' => 100],
  'yearly'  => ['label' => 'Yearly', 'cents' => 4900, 'every' => 'year', 'kids' => 1, 'offer' => 0],
];
const CLUB_OPENS = '2027-01-02 00:00:00 America/New_York';
const CLUB_OFFER_UNTIL = '2027-02-01 23:59:59 America/New_York';

function club_dir(): string { $d = pd_dir() . '/club'; if (!is_dir($d)) @mkdir($d, 0750, true); return $d; }
function club_data(): array { return store_read('coloring-club') + ['members' => []]; }
function club_open(): bool { return time() >= strtotime(CLUB_OPENS); }
function club_offer(string $plan): int { return time() <= strtotime(CLUB_OFFER_UNTIL) ? (int)(CLUB_PLANS[$plan]['offer'] ?? 0) : 0; }
function club_month(int $t = 0): string { return date('Y-m', $t ?: time()); }
function club_month_name(string $m): string { return date('F Y', strtotime($m . '-01')); }
function club_link(array $x): string { return CLUB_URL . '?t=' . $x['token']; }
function club_price_text(string $plan): string { $p = CLUB_PLANS[$plan]; return st_money($p['cents']) . ' a ' . $p['every']; }
function club_live(array $x): bool { return in_array($x['status'] ?? '', ['active'], true); }
function club_by_token(string $t): ?array {
  if (!preg_match('/^[a-f0-9]{32}$/', $t)) return null;
  foreach (club_data()['members'] as $x) if (hash_equals((string)($x['token'] ?? ''), $t)) return $x;
  return null;
}
function club_log(string $id, string $what, array $set = []): ?array {
  return store_update('coloring-club', function (&$d) use ($id, $what, $set) {
    if (!isset($d['members'][$id])) return null;
    $d['members'][$id] = array_merge($d['members'][$id], $set); $d['members'][$id]['log'][] = ['at' => date('c'), 'what' => $what];
    $d['members'][$id]['log'] = array_slice($d['members'][$id]['log'], -40);
    return $d['members'][$id];
  });
}
/** A month's pack, or null until both its PDF and its .json are uploaded. */
function club_pack(string $m): ?array {
  if (!preg_match('/^\d{4}-\d{2}$/', $m)) return null;
  $j = club_dir() . "/$m.json"; $f = club_dir() . "/$m.pdf";
  if (!is_file($j) || !is_file($f) || filesize($f) < 2000) return null;
  $x = json_decode((string)file_get_contents($j), true);
  return is_array($x) ? $x + ['month' => $m, 'title' => club_month_name($m)] : null;
}
function club_kids_clean(array $in, int $max): array {
  $o = [];
  foreach ($in as $k) { $k = trim(preg_replace('/\s+/u', ' ', strip_tags((string)$k))); if ($k === '') continue;
    if (!preg_match("/^[\p{L}][\p{L} .'-]{0,19}$/u", $k)) return ['bad'];
    $o[] = mb_convert_case($k, MB_CASE_TITLE, 'UTF-8'); if (count($o) >= $max) break; }
  return $o;
}

/** Join form → a pending member + the Stripe checkout URL. Returns [url, error]. */
function club_join(array $p): array {
  if (trim((string)($p['website'] ?? '')) !== '') return ['', 'Please try again.'];   // honeypot
  $plan = (string)($p['plan'] ?? ''); if (!isset(CLUB_PLANS[$plan])) return ['', 'Please pick a plan.'];
  $email = norm_email((string)($p['email'] ?? '')); if (!filter_var($email, FILTER_VALIDATE_EMAIL)) return ['', 'Please enter a valid email address.'];
  if (empty($p['adult'])) return ['', 'The club is for parents and guardians. Please confirm you are a parent, guardian or adult (18+).'];
  $kids = club_kids_clean((array)($p['kid'] ?? []), CLUB_PLANS[$plan]['kids']);
  if ($kids === ['bad']) return ['', 'Please use only letters in the names (first names only).'];
  if (!$kids) return ['', 'Please enter your child\'s first name for the name page.'];
  $src = substr(preg_replace('/[^a-z0-9_-]/', '', strtolower((string)($p['src'] ?? ''))), 0, 20);
  $id = bin2hex(random_bytes(5));
  $x = store_update('coloring-club', function (&$d) use ($id, $email, $plan, $kids, $src) {
    $d['members'] = $d['members'] ?? [];
    $d['members'][$id] = ['id' => $id, 'token' => bin2hex(random_bytes(16)), 'email' => $email, 'plan' => $plan, 'kids' => $kids, 'src' => $src,
      'status' => 'pending', 'created' => date('c'), 'sub' => '', 'cus' => '', 'period_end' => '', 'ends' => '', 'got' => [], 'payments' => [], 'log' => [['at' => date('c'), 'what' => 'started checkout']]];
    return $d['members'][$id];
  });
  try { $u = club_checkout($x); } catch (Throwable $e) { $u = ''; error_log('club checkout: ' . $e->getMessage()); }
  return $u !== '' && str_starts_with($u, 'https://') ? [$u, ''] : ['', 'The payment page is busy right now. Please try again in a minute.'];
}
/** Stripe Checkout for a club plan (subscription; first month $1 during the launch offer). */
function club_checkout(array $x): string {
  $plan = $x['plan']; $p = CLUB_PLANS[$plan]; $md = ['kind' => 'coloring_club', 'member' => $x['id'], 'plan' => $plan];
  $q = ['mode' => 'subscription', 'client_reference_id' => 'CLB-' . $x['id'], 'customer_email' => $x['email'], 'metadata' => $md,
    'subscription_data' => ['metadata' => $md, 'description' => CLUB_NAME . ' (' . $p['label'] . ')'],
    'line_items' => [['quantity' => 1, 'price_data' => ['currency' => 'usd', 'unit_amount' => $p['cents'], 'recurring' => ['interval' => $p['every']],
      'product_data' => ['name' => CLUB_NAME . ': ' . $p['label'], 'description' => 'A new printable Emma & Bailey coloring pack every month (PDF), with a name page for ' . ($p['kids'] > 1 ? 'up to ' . $p['kids'] . ' children' : 'your child') . '. Cancel anytime.',
        'tax_code' => 'txcd_10302000']]]],
    'success_url' => CLUB_URL . '?done={CHECKOUT_SESSION_ID}', 'cancel_url' => CLUB_URL . '?canceled=1#join'];
  $off = club_offer($plan);
  // The $1 first month is once per email: anyone who was a member before (or is now) pays the plan price (security review 2026-12-31).
  $em = strtolower(trim((string)$x['email']));
  foreach (club_data()['members'] as $m) if ($m['id'] !== $x['id'] && strtolower(trim((string)$m['email'])) === $em && ($m['status'] ?? '') !== 'pending') { $off = 0; break; }
  if ($off <= 0) return (string)(cs_stripe('POST', '/v1/checkout/sessions', $q + ['allow_promotion_codes' => 'true'])['url'] ?? '');   // promo code box (2026-12-24)
  $cp = 'CLUB1-' . strtoupper($plan);
  $q['discounts'] = [['coupon' => $cp]];
  try { return (string)(cs_stripe('POST', '/v1/checkout/sessions', $q)['url'] ?? ''); }
  catch (Throwable $e) {
    if (stripos($e->getMessage(), 'coupon') === false) throw $e;   // first use: make the coupon once, then try again
    cs_stripe('POST', '/v1/coupons', ['id' => $cp, 'amount_off' => $p['cents'] - $off, 'currency' => 'usd', 'duration' => 'once', 'name' => 'First month ' . st_money($off)]);
    return (string)(cs_stripe('POST', '/v1/checkout/sessions', $q)['url'] ?? '');
  }
}
/** A finished club checkout (success page, webhook or sweep). Idempotent. */
function club_paid(array $s): ?array {
  if (!preg_match('/^CLB-([a-f0-9]{10})$/', (string)($s['client_reference_id'] ?? ''), $m) || ($s['status'] ?? '') !== 'complete') return null;
  $x = club_data()['members'][$m[1]] ?? null; if (!$x) return null;
  if (($x['status'] ?? '') !== 'pending') return $x;
  $x = club_log($x['id'], 'paid, now a member', ['status' => 'active', 'since' => date('c'), 'sub' => (string)($s['subscription'] ?? ''), 'cus' => (string)($s['customer'] ?? ''),
    'payments' => [['at' => date('c'), 'amount' => round((float)($s['amount_total'] ?? 0) / 100, 2), 'what' => 'first payment']]]);
  try { if (!empty($x['sub'])) club_sub(cs_stripe('GET', '/v1/subscriptions/' . rawurlencode($x['sub']))); $x = club_data()['members'][$x['id']]; } catch (Throwable $e) {}   // renewal date
  $pk = club_pack(club_month());
  $kids = club_kid_words($x['kids']);
  cs_mail($x['email'], 'Welcome to the ' . CLUB_NAME . '!', "Hi there,\n\nWelcome to the " . CLUB_NAME . "! Emma and Bailey are so happy $kids joined.\n\n"
    . ($pk ? "Your first pack, \"" . $pk['title'] . "\", is ready now, with a name page and a certificate for $kids:\n" : "Your first pack is being finished and we'll email you the moment it's ready. Your club page:\n")
    . club_link($x) . "\n\nEvery month a new pack arrives on the 1st. Keep this email: the link above is your club page, with every pack you've received.\n\n"
    . 'Your plan: ' . CLUB_PLANS[$x['plan']]['label'] . ' (' . club_price_text($x['plan']) . (($x['payments'][0]['amount'] ?? 0) * 100 < CLUB_PLANS[$x['plan']]['cents'] ? ', after your ' . money($x['payments'][0]['amount']) . ' first month' : '') . ')' . (!empty($x['period_end']) ? ', next payment on ' . fmt_date($x['period_end']) : '') . ".\n"
    . "Cancel anytime from your club page; your pack keeps coming until the end of the time you paid for.\n\nThe Emma & Bailey team\nApp Planet USA\n", '', 'Emma & Bailey', CLUB_CID);
  if ($pk) club_give($x['id'], $pk['month']);
  @send_mail_text(PORTAL_NOTIFY, 'New Coloring Club member (' . CLUB_PLANS[$x['plan']]['label'] . ')', 'A parent joined the ' . CLUB_NAME . ' on the ' . CLUB_PLANS[$x['plan']]['label'] . ' plan (' . count($x['kids']) . " child name page(s)).\n\nAdmin → Creators → Coloring Club:\nhttps://appplanetusa.com/portal/admin.php?tab=creators&v=club\n");
  return club_data()['members'][$x['id']];
}
function club_kid_words(array $kids): string { $n = count($kids); return $n === 0 ? 'your child' : ($n === 1 ? $kids[0] : implode(', ', array_slice($kids, 0, -1)) . ' and ' . end($kids)); }
/** Subscription changed (webhook or sweep): member while active; ended otherwise. */
function club_sub(array $sub): string {
  $id = (string)($sub['metadata']['member'] ?? ''); $x = club_data()['members'][$id] ?? null;
  if (!$x || !in_array($x['status'], ['active', 'ended'], true)) return 'club: no change';
  $st = (string)($sub['status'] ?? '');
  if (in_array($st, ['active', 'trialing', 'past_due'], true)) {   // past_due: Stripe is still retrying the card
    $pe = st_period_end($sub) ?: time();
    $set = ['sub' => (string)$sub['id'], 'period_end' => date('c', $pe), 'ends' => !empty($sub['cancel_at_period_end']) ? date('c', $pe) : '', 'checked' => time()];
    if ($x['status'] !== 'active') { club_log($id, 'subscription active again', $set + ['status' => 'active']); return 'club member active again'; }
    store_update('coloring-club', function (&$d) use ($id, $set) { $d['members'][$id] = array_merge($d['members'][$id], $set); });
    return 'club member still active';
  }
  if ($x['status'] === 'active') {
    $x = club_log($id, 'subscription ' . $st . ', membership ended', ['status' => 'ended', 'ended_at' => date('c'), 'end_why' => $st]);
    $why = in_array($st, ['unpaid', 'incomplete_expired'], true) ? 'the payment didn\'t go through' : 'it was cancelled';
    cs_mail($x['email'], 'Your Coloring Club membership has ended', "Hi there,\n\nYour " . CLUB_NAME . " membership has ended because $why. You can still download every pack you received from your club page:\n" . club_link($x)
      . "\n\nWe'd love to have " . club_kid_words($x['kids']) . " back any time:\n" . CLUB_URL . "\n\nThe Emma & Bailey team\nApp Planet USA\n", '', 'Emma & Bailey', CLUB_CID);
    @send_mail_text(PORTAL_NOTIFY, 'Coloring Club member ended (' . $st . ')', 'A ' . CLUB_PLANS[$x['plan']]['label'] . " member's subscription ended (Stripe: $st).\n");
    return 'club member ended (' . $st . ')';
  }
  return 'club: no change';
}
/** Stripe invoice.paid for a renewal: add it to the member's payments. */
function club_renewed(array $inv): string {
  $md = $inv['parent']['subscription_details']['metadata'] ?? $inv['subscription_details']['metadata'] ?? [];
  $id = (string)($md['member'] ?? ''); if (!isset(club_data()['members'][$id]) || (int)($inv['amount_paid'] ?? 0) <= 0) return 'club: no change';
  club_log($id, 'renewal paid', ['payments' => array_slice(array_merge((array)(club_data()['members'][$id]['payments'] ?? []), [['at' => date('c', (int)($inv['created'] ?? time())), 'amount' => round((int)$inv['amount_paid'] / 100, 2), 'what' => 'renewal']]), -36)]);
  return 'club renewal recorded';
}
/** Add a month's pack to the member's club page (and email them unless it's their welcome pack). */
function club_give(string $id, string $m, bool $email = false): bool {
  $x = club_data()['members'][$id] ?? null; $pk = club_pack($m);
  if (!$x || !$pk || in_array($m, (array)($x['got'] ?? []), true)) return false;
  if ($email) {
    $ok = cs_mail($x['email'], 'Your ' . date('F', strtotime($m . '-01')) . ' coloring pack is here: ' . $pk['title'], "Hi there,\n\nThis month's " . CLUB_NAME . " pack, \"" . $pk['title'] . "\", is ready for " . club_kid_words($x['kids']) . "!\n\n"
      . "Download the pages, the name page" . (count($x['kids']) > 1 ? 's' : '') . " and this month's certificate" . (count($x['kids']) > 1 ? 's' : '') . " here:\n" . club_link($x) . "\n\n"
      . (!empty($pk['video']) ? "Color along with Emma (club members see it first):\n" . $pk['video'] . "\n\n" : '')
      . "To change or cancel your membership, use the same link.\n\nThe Emma & Bailey team\nApp Planet USA\n", '', 'Emma & Bailey', CLUB_CID);
    if (!$ok) return false;
  }
  club_log($id, 'got the ' . $m . ' pack' . ($email ? ' (emailed)' : ' (welcome)'), ['got' => array_values(array_unique(array_merge((array)($x['got'] ?? []), [$m])))]);
  return true;
}
/** From cs_sweep: confirm checkouts closed early, re-check subscriptions daily, send this month's pack. */
function club_tick(): string {
  $D = club_data(); if (time() - (int)($D['ticked'] ?? 0) < 600) return 'club: checked recently';
  store_update('coloring-club', function (&$d) { $d['ticked'] = time(); });
  $paid = 0; $sent = 0; $chk = 0;
  if (cs_stripe_key() !== '') {
    $pend = array_filter($D['members'], fn($x) => $x['status'] === 'pending' && strtotime($x['created']) > time() - 3 * 86400);
    if ($pend) { try { $page = cs_stripe('GET', '/v1/checkout/sessions', ['limit' => 50, 'created' => ['gte' => time() - 3 * 86400], 'status' => 'complete']);
      foreach (($page['data'] ?? []) as $s) if (str_starts_with((string)($s['client_reference_id'] ?? ''), 'CLB-') && ($r = club_paid($s)) && isset($pend[$r['id']])) $paid++; } catch (Throwable $e) { error_log('club tick: ' . $e->getMessage()); } }
    foreach (club_data()['members'] as $x) if ($x['status'] === 'active' && !empty($x['sub']) && time() - (int)($x['checked'] ?? 0) > 86400 && $chk < 25) {
      try { club_sub(cs_stripe('GET', '/v1/subscriptions/' . rawurlencode($x['sub']))); $chk++; } catch (Throwable $e) { error_log('club tick sub: ' . $e->getMessage()); } }
  }
  $m = club_month();
  if (club_pack($m)) foreach (club_data()['members'] as $x) if ($x['status'] === 'active' && !in_array($m, (array)($x['got'] ?? []), true) && $sent < 40 && club_give($x['id'], $m, true)) $sent++;
  return 'club: ' . ($paid ? "$paid joined, " : '') . "$sent pack email(s)" . ($chk ? ", $chk checked" : '');
}
function club_cancel(array $x, bool $keep): string {
  if (empty($x['sub'])) return 'We couldn\'t find your payment plan. Please email info@georgialea.com and we\'ll help.';
  try { $sub = cs_stripe('POST', '/v1/subscriptions/' . rawurlencode($x['sub']), ['cancel_at_period_end' => $keep ? 'false' : 'true']); }
  catch (Throwable $e) { return 'We couldn\'t reach the payment system. Please try again in a minute.'; }
  club_sub($sub); club_log($x['id'], $keep ? 'parent kept the membership (cancel undone)' : 'parent cancelled (ends at period end)');
  @send_mail_text(PORTAL_NOTIFY, 'Coloring Club ' . ($keep ? 'cancel undone' : 'cancellation'), 'A ' . CLUB_PLANS[$x['plan']]['label'] . ' member ' . ($keep ? 'undid their cancel.' : 'cancelled; it ends at the end of their paid period.') . "\n");
  $x = club_data()['members'][$x['id']];
  return $keep ? 'Done! Your membership continues and renews as normal.' : 'Your membership is cancelled. Packs keep coming until ' . fmt_date($x['period_end'] ?: date('c')) . ', and everything you received stays on this page.';
}

// ---- Name pages and certificates: a letter-size page picture with the child's name set on it, sent as a one-page PDF ----
function club_font(): string { foreach ([club_dir() . '/font.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'] as $f) if (is_file($f)) return $f; return ''; }
function club_page_jpg(string $m, string $kind, string $name): string {
  $W = 1275; $H = 1650; $pk = club_pack($m) ?? ['title' => club_month_name($m)];
  $im = imagecreatetruecolor($W, $H); imagefill($im, 0, 0, imagecolorallocate($im, 255, 255, 255));
  foreach (["$m-$kind.jpg", "default-$kind.jpg"] as $t) { $f = club_dir() . "/$t"; if (is_file($f) && ($src = @imagecreatefromjpeg($f))) {
    $sw = imagesx($src); $sh = imagesy($src); $sc = max($W / $sw, $H / $sh);
    imagecopyresampled($im, $src, (int)(($W - $sw * $sc) / 2), (int)(($H - $sh * $sc) / 2), 0, 0, (int)($sw * $sc), (int)($sh * $sc), $sw, $sh); imagedestroy($src); $art = true; break; } }
  $ink = imagecolorallocate($im, 25, 25, 25); $font = club_font();
  $cfg = (array)($pk[$kind] ?? []);
  $lines = $kind === 'cert'
    ? [[(string)($cfg['line1'] ?? 'Junior Colorist'), (float)($cfg['y1'] ?? 0.30), 0.060], [$name, (float)($cfg['y'] ?? 0.47), 0.095], [date('F Y', strtotime($m . '-01')) . ' · ' . $pk['title'], (float)($cfg['y2'] ?? 0.60), 0.034], ['Emma & Bailey Coloring Club', (float)($cfg['y3'] ?? 0.88), 0.030]]
    : [[str_replace('{name}', $name, (string)($cfg['text'] ?? "{name}'s Coloring Pages")), (float)($cfg['y'] ?? 0.10), (float)($cfg['size'] ?? 0.065)], [empty($art) ? $pk['title'] : '', 0.17, 0.034]];
  if (empty($art)) { imagesetthickness($im, 8); imagerectangle($im, 60, 60, $W - 61, $H - 61, $ink); }
  $mw = min(0.84, max(0.3, (float)($cfg['w'] ?? 0.84)));
  foreach ($lines as [$txt, $y, $sz]) { if ($txt === '' || $font === '') continue; $size = $sz * $H * 0.75;
    do { $b = imagettfbbox($size, 0, $font, $txt); $tw = $b[2] - $b[0]; if ($tw <= $W * $mw) break; $size *= 0.92; } while ($size > 12);
    imagettftext($im, $size, 0, (int)(($W - $tw) / 2), (int)($y * $H + $size / 2), $ink, $font, $txt); }
  ob_start(); imagejpeg($im, null, 88); imagedestroy($im); return (string)ob_get_clean();
}
function club_jpg_pdf(string $jpg, int $w = 1275, int $h = 1650): string {
  $c = 'q 612 0 0 792 0 0 cm /Im0 Do Q';
  $objs = ['<< /Type /Catalog /Pages 2 0 R >>', '<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
    '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /XObject << /Im0 4 0 R >> >> /Contents 5 0 R >>',
    "<< /Type /XObject /Subtype /Image /Width $w /Height $h /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length " . strlen($jpg) . " >>\nstream\n" . $jpg . "\nendstream",
    '<< /Length ' . strlen($c) . " >>\nstream\n$c\nendstream"];
  $out = "%PDF-1.4\n%\xE2\xE3\xCF\xD3\n"; $off = [];
  foreach ($objs as $i => $o) { $off[] = strlen($out); $out .= ($i + 1) . " 0 obj\n$o\nendobj\n"; }
  $x = strlen($out); $out .= "xref\n0 " . (count($objs) + 1) . "\n0000000000 65535 f \n";
  foreach ($off as $o) $out .= sprintf("%010d 00000 n \n", $o);
  return $out . "trailer\n<< /Size " . (count($objs) + 1) . " /Root 1 0 R >>\nstartxref\n$x\n%%EOF\n";
}
/** Member download: ?t=&f=YYYY-MM&k=pack|name|cert&n=<child index>. Only months the member received. */
function club_download(array $x): void {
  $m = (string)($_GET['f'] ?? ''); $k = (string)($_GET['k'] ?? ''); $n = (int)($_GET['n'] ?? 0);
  if (!in_array($m, (array)($x['got'] ?? []), true) || !($pk = club_pack($m))) { http_response_code(404); exit('Not found'); }
  $slug = fn($s) => trim(preg_replace('/[^A-Za-z0-9]+/', '-', $s), '-');
  header('Cache-Control: private, no-store'); header('X-Robots-Tag: noindex');
  if ($k === 'pack') { $f = club_dir() . "/$m.pdf"; header('Content-Type: application/pdf'); header('Content-Length: ' . filesize($f));
    header('Content-Disposition: attachment; filename="' . $slug('Emma-Bailey-Club-' . $m . '-' . $pk['title']) . '.pdf"'); readfile($f);
    club_log($x['id'], "downloaded the $m pack"); exit; }
  if (in_array($k, ['name', 'cert'], true) && isset($x['kids'][$n])) { $pdf = club_jpg_pdf(club_page_jpg($m, $k, $x['kids'][$n]));
    header('Content-Type: application/pdf'); header('Content-Length: ' . strlen($pdf));
    header('Content-Disposition: attachment; filename="' . $slug($x['kids'][$n] . '-' . ($k === 'name' ? 'name-page' : 'certificate') . '-' . $m) . '.pdf"'); echo $pdf; exit; }
  http_response_code(404); exit('Not found');
}

// ---- Pages ----
function club_banner(): string {
  if (!club_open() && empty($_GET['club'])) return '';
  return '<a class="persban" href="/doglovers/club/?src=store" style="margin-top:12px"><span class="pi" aria-hidden="true">🖍️</span><span class="pt"><b>NEW: The Emma &amp; Bailey Coloring Club</b><small>A new coloring pack every month, with your child\'s name page. '
    . (club_offer('monthly') ? 'First month $1!' : 'From ' . st_money(CLUB_PLANS['monthly']['cents']) . ' a month.') . '</small></span><span class="pg">Join ›</span></a>';
}
function club_page(): void {
  $cid = CLUB_CID; $c = cs_creator($cid); $L = CS_PAGES[$cid] ?? null; if (!$c || !$L) { http_response_code(404); echo 'Not found'; return; }
  require_once __DIR__ . '/ratelimit.php';
  // My Club (member page)
  if (isset($_GET['t']) || isset($_POST['t'])) {
    form_rate_guard('club-member', 40);
    $x = club_by_token((string)($_POST['t'] ?? $_GET['t'] ?? ''));
    if (!$x || $x['status'] === 'pending') { http_response_code(404); club_note('Link not found', '<p class="lead">This club link isn\'t valid. Please use the link in your Coloring Club email, or email info@georgialea.com and we\'ll help.</p>'); return; }
    if (isset($_GET['f'])) { club_download($x); return; }
    $msg = '';
    if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST' && $x['status'] === 'active') { $do = (string)($_POST['do'] ?? '');
      if ($do === 'cancel' && empty($x['ends'])) $msg = club_cancel($x, false); elseif ($do === 'keep' && !empty($x['ends'])) $msg = club_cancel($x, true);
      $x = club_data()['members'][$x['id']]; }
    club_member_page($x, $msg); return;
  }
  // Back from Stripe
  if (!empty($_GET['done'])) {
    $x = null; $sid = (string)$_GET['done'];
    if (preg_match('/^cs_[A-Za-z0-9_]{10,200}$/', $sid)) { try { $x = club_paid(cs_stripe('GET', '/v1/checkout/sessions/' . rawurlencode($sid))); } catch (Throwable $e) { error_log('club done: ' . $e->getMessage()); } }
    if ($x && $x['status'] === 'active') { header('Location: ' . club_link($x) . '&welcome=1', true, 303); return; }
    club_note('Almost there', '<p class="lead">Thank you! We\'re confirming your payment. Your welcome email with your club page link will arrive in a few minutes (check your spam folder too).</p>'); return;
  }
  $err = '';
  if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') { form_rate_guard('club-join', 10); [$u, $err] = club_join($_POST); if ($u !== '') { header('Location: ' . $u, true, 303); return; } }
  if (!club_open()) header('X-Robots-Tag: noindex');
  $src = substr(preg_replace('/[^a-z0-9_-]/', '', strtolower((string)($_GET['src'] ?? $_POST['src'] ?? ''))), 0, 20);
  st_head(CLUB_NAME . ' | ' . $c['name'], 'A new printable Emma & Bailey coloring pack every month, with a name page for your child and a Junior Colorist certificate. For parents. Cancel anytime.', CLUB_URL, $L['accent'], $L['bg'], '', cs_wall($cid));
  $plan = isset(CLUB_PLANS[$_POST['plan'] ?? '']) ? $_POST['plan'] : 'monthly'; $kidsIn = (array)($_POST['kid'] ?? []);
  $card = function (string $k) use ($plan) { $p = CLUB_PLANS[$k]; $o = club_offer($k);
    return '<label class="plan"><input type="radio" name="plan" value="' . $k . '" data-kids="' . $p['kids'] . '"' . ($plan === $k ? ' checked' : '') . '><span><b>' . h($p['label']) . '</b>'
      . '<i>' . st_money($p['cents']) . ' / ' . $p['every'] . '</i><small>' . ($p['kids'] > 1 ? 'Name pages for up to ' . $p['kids'] . ' children' : 'Name page for 1 child') . '</small>'
      . ($o ? '<em>First month ' . st_money($o) . '</em>' : ($k === 'yearly' ? '<em>12 months for the price of 10</em>' : '')) . '</span></label>'; };
  $samples = ''; $n = 0; foreach (st_items($cid) as $it) { if (empty($it['cover']) || in_array('posters', (array)($it['cats'] ?? []), true)) continue;
    $samples .= '<img src="' . h(st_img_url('i', $it['id'])) . '" alt="' . h($it['name']) . '" loading="lazy">'; if (++$n >= 4) break; }
  echo '<style>.cl-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;max-width:900px;margin:18px auto}.cl-box{background:#ffffff12;border:1px solid #ffffff24;border-radius:16px;padding:16px}'
    . '.cl-box b{display:block;font-size:17px;margin-bottom:4px}.cl-box p{margin:0;opacity:.85;font-size:14.5px;line-height:1.45}.cl-s{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin:10px auto}.cl-s img{width:150px;max-width:44%;border-radius:12px;box-shadow:0 8px 26px #0007}'
    . '.plans{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;margin:8px 0 14px}.plan{display:block;cursor:pointer;position:relative}.plan input{position:absolute;opacity:0;width:1px;height:1px;margin:0;pointer-events:none}.plan span{display:block;padding:14px;border-radius:14px;border:2px solid #ffffff2e;text-align:center;font-size:16px}'
    . '.plan i{display:block;font-style:normal;font-weight:800;font-size:19px;margin-top:4px}.plan small{display:block;opacity:.75;font-size:12.5px;margin-top:4px}.plan em{display:inline-block;margin-top:6px;font-style:normal;font-size:12.5px;font-weight:800;color:#1a1426;background:#ffd84a;border-radius:999px;padding:3px 10px}'
    . '.plan input:checked+span{border-color:#3BD97F;background:#3BD97F22}.plan input:focus-visible+span{outline:2px solid #3BD97F}.kidrow[hidden]{display:none}.msg.bad{color:#ff6b6b}</style>';
  echo '<header class="top"><p class="ai">🖍️ For parents and guardians</p><h1>The Emma &amp; Bailey Coloring Club</h1><p class="lead">A new printable coloring pack every month, starring Emma and Bailey, with a page that has your child\'s name on it.'
    . (club_offer('monthly') ? ' <b>First month just $1.</b>' : '') . '</p></header>';
  if ($samples) echo '<div class="cl-s">' . $samples . '</div><p class="small" style="text-align:center;opacity:.7">The same style as our Emma &amp; Bailey books.</p>';
  echo '<div class="cl-grid">'
    . '<div class="cl-box"><b>📚 A new pack every month</b><p>10 to 12 new coloring pages on a fun theme, ready to print at home on the 1st of each month.</p></div>'
    . '<div class="cl-box"><b>✏️ Your child\'s name page</b><p>A page made just for them, with their name on it.</p></div>'
    . '<div class="cl-box"><b>🎬 Color along with Emma</b><p>A video of Emma coloring a page from the pack. Members get the link first.</p></div>'
    . '<div class="cl-box"><b>🏅 Junior Colorist certificate</b><p>A printable certificate with your child\'s name every month to collect.</p></div></div>';
  echo '<form class="f" id="join" method="post" style="max-width:640px">' . ($err ? '<p class="msg bad">' . h($err) . '</p>' : '') . (!empty($_GET['canceled']) ? '<p class="msg">No payment was made.</p>' : '')
    . '<h2 style="text-align:center;margin:0 0 6px">Join the club</h2><div class="plans" role="radiogroup" aria-label="Plan">' . $card('monthly') . $card('family') . $card('yearly') . '</div>'
    . '<label>Your email (parent or guardian)<input type="email" name="email" maxlength="120" required value="' . h($_POST['email'] ?? '') . '"></label>';
  for ($i = 0; $i < 3; $i++) echo '<label class="kidrow" data-i="' . $i . '"' . ($i > 0 && CLUB_PLANS[$plan]['kids'] <= $i ? ' hidden' : '') . '>' . ($i === 0 ? 'Child\'s first name (for the name page)' : 'Child ' . ($i + 1) . '\'s first name (optional)')
    . '<input name="kid[]" maxlength="20" autocomplete="off"' . ($i === 0 ? ' required' : '') . ' value="' . h($kidsIn[$i] ?? '') . '"></label>';
  echo '<input type="hidden" name="src" value="' . h($src) . '"><input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">'
    . '<label class="ck"><input type="checkbox" name="adult" value="1" required><span>I am a parent, guardian or adult (18+).</span></label>'
    . '<button class="btn" type="submit" style="margin-top:16px">Continue to secure payment</button>'
    . '<p class="small">' . (club_offer('monthly') ? 'Monthly and Family: your first month is $1, then the plan price each month. ' : '') . 'Renews automatically until you cancel. Cancel anytime from your club page or the link in every email; packs keep coming until the end of the time you paid for. '
    . 'Printable PDFs only: nothing is shipped. We keep only your email and your children\'s first names. Emma &amp; Bailey are AI-generated characters from App Planet USA.</p></form>'
    . '<script>(function(){var f=document.getElementById("join");function up(){var r=f.querySelector("input[name=plan]:checked"),k=r?+r.getAttribute("data-kids"):1;'
    . 'f.querySelectorAll(".kidrow").forEach(function(l){var i=+l.getAttribute("data-i");l.hidden=i>=k;if(i>=k)l.querySelector("input").value="";});}f.addEventListener("change",up);up();})();</script>';
  echo '<p style="text-align:center;margin-top:18px"><a href="/doglovers/store/">← Back to the Dog Lovers store</a></p>';
  st_foot();
}
function club_note(string $title, string $body): void {
  header('X-Robots-Tag: noindex'); $L = CS_PAGES[CLUB_CID];
  st_head($title . ' | ' . CLUB_NAME, $title, CLUB_URL, $L['accent'], $L['bg'], '', cs_wall(CLUB_CID));
  echo '<div class="top" style="max-width:560px;margin:40px auto"><h1>' . h($title) . '</h1>' . $body . '<p class="small"><a href="/doglovers/club/">Coloring Club</a> · Questions: info@georgialea.com</p></div>';
  st_foot();
}
function club_member_page(array $x, string $msg): void {
  header('X-Robots-Tag: noindex'); $L = CS_PAGES[CLUB_CID]; $t = $x['token'];
  st_head('My Club | ' . CLUB_NAME, 'Your Emma & Bailey Coloring Club page.', CLUB_URL, $L['accent'], $L['bg'], '', cs_wall(CLUB_CID));
  $st = $x['status'] === 'active' ? (!empty($x['ends']) ? 'Cancelled: packs keep coming until ' . fmt_date($x['ends']) : 'Active' . (!empty($x['period_end']) ? ', renews on ' . fmt_date($x['period_end']) : '')) : 'Ended';
  echo '<header class="top"><p class="ai">🖍️ ' . h(CLUB_NAME) . '</p><h1>' . h(club_kid_words($x['kids'])) . '\'s Club page</h1>'
    . (!empty($_GET['welcome']) ? '<p class="lead"><b>Welcome to the club!</b> We also emailed you this page\'s link. Keep it to get every pack.</p>' : '')
    . ($msg ? '<p class="msg">' . h($msg) . '</p>' : '') . '<p class="lead">Plan: ' . h(CLUB_PLANS[$x['plan']]['label']) . ' (' . h(club_price_text($x['plan'])) . ') · ' . h($st) . '</p></header>';
  $got = array_reverse((array)($x['got'] ?? []));
  if (!$got) echo '<p class="lead" style="text-align:center">' . ($x['status'] === 'active' ? 'Your first pack is being finished. We\'ll email you the moment it\'s ready.' : 'No packs yet.') . '</p>';
  foreach ($got as $m) { $pk = club_pack($m); if (!$pk) continue; $u = fn($k, $n = 0) => h(CLUB_URL . '?t=' . $t . '&f=' . $m . '&k=' . $k . ($k === 'pack' ? '' : '&n=' . $n));
    echo '<section class="f" style="max-width:640px;margin:14px auto"><h2 style="margin:0 0 4px">' . h($pk['title']) . '</h2><p class="small" style="margin:0 0 10px">' . h(club_month_name($m)) . '</p>'
      . '<a class="btn" href="' . $u('pack') . '" style="margin:6px 0">⬇️ Coloring pages (PDF)</a>';
    foreach ($x['kids'] as $i => $kid) echo '<a class="btn alt" href="' . $u('name', $i) . '" style="margin:6px 0">✏️ ' . h($kid) . '\'s name page</a><a class="btn alt" href="' . $u('cert', $i) . '" style="margin:6px 0">🏅 ' . h($kid) . '\'s certificate</a>';
    if (!empty($pk['video'])) echo '<a class="btn alt" href="' . h($pk['video']) . '" target="_blank" rel="noopener" style="margin:6px 0">🎬 Color along with Emma</a>';
    echo '</section>'; }
  if ($x['status'] === 'active' && empty($x['ends'])) echo '<form method="post" style="text-align:center;margin-top:22px" onsubmit="return confirm(\'Cancel your Coloring Club membership? Packs keep coming until the end of the time you paid for.\')"><input type="hidden" name="t" value="' . h($t) . '"><input type="hidden" name="do" value="cancel"><button class="btn alt" type="submit" style="max-width:300px;margin:0 auto">Cancel my membership</button></form>';
  if ($x['status'] === 'active' && !empty($x['ends'])) echo '<form method="post" style="text-align:center;margin-top:22px"><input type="hidden" name="t" value="' . h($t) . '"><input type="hidden" name="do" value="keep"><button class="btn" type="submit" style="max-width:300px;margin:0 auto">Keep my membership</button></form>';
  if ($x['status'] === 'ended') echo '<p style="text-align:center;margin-top:22px"><a class="btn" href="/doglovers/club/" style="max-width:300px;margin:0 auto">Join again</a></p>';
  echo '<p class="small" style="text-align:center;margin-top:18px">Questions: info@georgialea.com · <a href="/doglovers/store/">Dog Lovers store</a></p>';
  st_foot();
}

// ---- Admin → Creators → Coloring Club ----
function club_stats(): array {
  $o = ['active' => 0, 'plans' => [], 'new30' => 0, 'ending' => 0, 'ended' => 0, 'mrr' => 0.0, 'income' => 0.0, 'pending' => 0];
  foreach (club_data()['members'] as $x) {
    if (($x['src'] ?? '') === 'test') continue;
    foreach ((array)($x['payments'] ?? []) as $p) $o['income'] += (float)($p['amount'] ?? 0);
    if ($x['status'] === 'pending') { $o['pending']++; continue; }
    if ($x['status'] === 'ended') { $o['ended']++; continue; }
    $o['active']++; $o['plans'][$x['plan']] = ($o['plans'][$x['plan']] ?? 0) + 1;
    if (!empty($x['ends'])) $o['ending']++;
    if (strtotime((string)($x['since'] ?? $x['created'])) > time() - 30 * 86400) $o['new30']++;
    $p = CLUB_PLANS[$x['plan']]; $o['mrr'] += $p['every'] === 'year' ? $p['cents'] / 1200 : $p['cents'] / 100;
  }
  return $o;
}
function club_tile(): string {
  $s = club_stats();
  return '<a class="stat" href="admin.php?tab=creators&v=club" title="Open the Coloring Club" style="display:block;color:inherit;text-decoration:none"><span>🖍️ Coloring Club ›</span><b>' . number_format($s['active']) . '</b><small style="display:block;opacity:.75;font-size:12px">members · '
    . number_format($s['new30']) . ' new in 30 days · ' . number_format($s['ended']) . ' ended · about ' . h(money($s['mrr'])) . '/month' . (club_open() ? '' : ' · opens Jan 2') . '</small></a>';
}
function club_admin_view(): void {
  $s = club_stats(); $n = fn($v) => number_format((float)$v); $m = club_month(); $next = club_month(strtotime('first day of next month'));
  $pk = fn($mm) => club_pack($mm) ? '✅ ready: ' . h(club_pack($mm)['title']) : '⏳ not uploaded yet';
  echo '<section class="q"><h3>🖍️ ' . h(CLUB_NAME) . ' <small>· <a href="/doglovers/club/" target="_blank">open the club page</a>' . (club_open() ? '' : ' · store banner shows from Jan 2') . '</small></h3>'
    . '<div class="stats pstats cr-stats">'
    . '<div class="stat"><span>Members</span><b>' . $n($s['active']) . '</b><small style="display:block;opacity:.75;font-size:12px">' . $n($s['plans']['monthly'] ?? 0) . ' monthly · ' . $n($s['plans']['family'] ?? 0) . ' family · ' . $n($s['plans']['yearly'] ?? 0) . ' yearly</small></div>'
    . '<div class="stat"><span>New in 30 days</span><b>' . $n($s['new30']) . '</b><small style="display:block;opacity:.75;font-size:12px">' . $n($s['pending']) . ' started checkout but didn\'t pay</small></div>'
    . '<div class="stat"><span>Cancelled</span><b>' . $n($s['ending'] + $s['ended']) . '</b><small style="display:block;opacity:.75;font-size:12px">' . $n($s['ending']) . ' still active until their paid time ends · ' . $n($s['ended']) . ' ended</small></div>'
    . '<div class="stat"><span>Monthly income</span><b>' . h(money($s['mrr'])) . '</b><small style="display:block;opacity:.75;font-size:12px">' . h(money($s['income'])) . ' paid in total, before Stripe fees</small></div></div>'
    . '<p class="hint">Packs: ' . h(club_month_name($m)) . ' ' . $pk($m) . ' · ' . h(club_month_name($next)) . ' ' . $pk($next) . '. A pack is emailed to every member as soon as it is uploaded in its month.</p>';
  $rows = array_filter(club_data()['members'], fn($x) => $x['status'] !== 'pending'); uasort($rows, fn($a, $b) => strcmp((string)($b['since'] ?? $b['created']), (string)($a['since'] ?? $a['created'])));
  echo '<div style="overflow-x:auto"><table class="split salestbl"><thead><tr><th>Joined</th><th>Parent</th><th>Plan</th><th>Children</th><th>Status</th><th>Packs</th><th>Paid</th></tr></thead><tbody>';
  if (!$rows) echo '<tr><td colspan="7" class="muted">No members yet.</td></tr>';
  foreach ($rows as $x) { $paid = array_sum(array_map(fn($p) => (float)($p['amount'] ?? 0), (array)($x['payments'] ?? [])));
    echo '<tr><td>' . h(fmt_date((string)($x['since'] ?? $x['created']))) . '</td><td>' . h($x['email']) . (($x['src'] ?? '') === 'test' ? ' (test)' : '') . '</td><td>' . h(CLUB_PLANS[$x['plan']]['label']) . '</td><td>' . count($x['kids']) . '</td>'
      . '<td>' . h($x['status'] === 'active' ? (!empty($x['ends']) ? 'cancelled, ends ' . fmt_date($x['ends']) : 'active') : $x['status']) . '</td><td>' . count((array)($x['got'] ?? [])) . '</td><td>' . h(money($paid)) . '</td></tr>'; }
  echo '</tbody></table></div><p class="hint">Only the parent\'s email and the children\'s first names are kept. Members join and cancel on their own; their club page link is in every club email.</p></section>';
}
