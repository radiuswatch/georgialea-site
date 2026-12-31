<?php
// Emma and Bailey personalized movies: shared settings and helpers.
// Private data (orders, children's photos, previews, movies) lives OUTSIDE the web root in MOVIE_DATA,
// one folder per order: orders/<key>/order.json, photo.jpg, preview.(jpg|mp4), movie.mp4.
// MOVIE_DATA/admin.key holds the producer key (created on the server by hand, never in git).
// Local testing: MOVIE_DATA=/some/dir MOVIE_MAIL_FILE=/some/mail.txt php -S 127.0.0.1:8090 -t movie
declare(strict_types=1);

const SITE_URL   = 'https://doglovers.space/movie';
const FROM_EMAIL = 'movies@doglovers.space';      // a domain on this hosting account, so mail is not marked spam
const OWNER_EMAIL = 'doglovers@appplanetusa.com'; // relay forwards to Joseph
const BRAND = 'Emma and Bailey';
const PHOTO_DAYS_AFTER_DELIVERY = 7;              // promise on the site: photo deleted 7 days after delivery
const MAX_UPLOAD = 15 * 1024 * 1024;
const ORDERS_PER_IP_PER_HOUR = 6;
const ORDERS_PER_IP_PER_DAY = 4;   // free previews cost studio credits (security review 2026-12-31)
// Free preview orders per email (Joseph, 2026-12-31: "Allow 2 free preview per email that gives the both cartoon and real look", then "1"):
// ONE free order per email, which already creates both previews (Cartoon and Real), about 124 studio credits, made before anyone looks.
// A paid customer can always order another; the owner's own address is never limited.
const PREVIEWS_PER_EMAIL = 1;
// Text messages (Joseph, 2026-12-31: "Build it for later on don't add it when sales pick up we will include it"). BUILT BUT OFF.
// To turn on: buy SMS credits in Brevo, get a verified US toll-free sender, put it in SMS_SENDER, set SMS_ON = true, upload
// lib.php, start.php, index.php, admin/api.php. While off, the form shows no phone field and nothing is ever sent.
const SMS_ON = false;
const SMS_SENDER = '';                                          // the verified Brevo sender (US toll-free number), e.g. '18885551234'
const SMS_KEY_FILE = '/home1/thrypjmy/studio-data/brevo-key.txt'; // same Brevo account as the studio emails (never print it)
// Free phone notifications (Joseph, 2026-12-31: "Yes build the free notifications"). Web push straight to Apple's and Google's free
// notification services: no company in between, no cost per message. A customer who saves their order page to the Home Screen
// taps the bell (p.php), the phone's subscription is kept in the order folder (push.json), and they get a notification when the
// preview is ready (admin/api.php) and when the movie is delivered (deliver_to_customer). Keys: data_dir()/vapid.json (server only).
const PUSH_HOSTS = ['fcm.googleapis.com', 'web.push.apple.com', 'push.apple.com', 'updates.push.services.mozilla.com', 'push.services.mozilla.com', 'notify.windows.com'];
function b64u(string $s): string { return rtrim(strtr(base64_encode($s), '+/', '-_'), '='); }
function b64u_dec(string $s): string { return (string)base64_decode(strtr($s, '-_', '+/') . str_repeat('=', (4 - strlen($s) % 4) % 4)); }
function ec_raw_public($k): string { $d = openssl_pkey_get_details($k)['ec']; return "\x04" . str_pad($d['x'], 32, "\0", STR_PAD_LEFT) . str_pad($d['y'], 32, "\0", STR_PAD_LEFT); }
function ec_public_pem(string $raw): string {   // 65-byte P-256 point -> PEM public key
  return "-----BEGIN PUBLIC KEY-----\n" . chunk_split(base64_encode(hex2bin('3059301306072a8648ce3d020106082a8648ce3d030107034200') . $raw), 64, "\n") . "-----END PUBLIC KEY-----\n";
}
/** The site's own notification keys, created once and kept outside the website folder. */
function push_keys(): array {
  $f = data_dir() . '/vapid.json'; $v = json_decode((string)@file_get_contents($f), true);
  if (!empty($v['private']) && !empty($v['public'])) return $v;
  $k = openssl_pkey_new(['curve_name' => 'prime256v1', 'private_key_type' => OPENSSL_KEYTYPE_EC]);
  openssl_pkey_export($k, $pem);
  $v = ['private' => $pem, 'public' => b64u(ec_raw_public($k)), 'created' => gmdate('c')];
  file_put_contents($f, json_encode($v), LOCK_EX); @chmod($f, 0600);
  return $v;
}
function push_host_ok(string $url): bool {
  $p = parse_url($url); if (($p['scheme'] ?? '') !== 'https' || empty($p['host'])) return false;
  foreach (PUSH_HOSTS as $h) if ($p['host'] === $h || str_ends_with($p['host'], ".$h")) return true;
  return false;
}
/** DER signature -> the 64-byte r||s form a web token needs. */
function der_to_raw(string $der): string {
  $o = 3; $rl = ord($der[$o]); $r = substr($der, $o + 1, $rl); $o += 1 + $rl + 1; $sl = ord($der[$o]); $s = substr($der, $o + 1, $sl);
  return str_pad(ltrim($r, "\0"), 32, "\0", STR_PAD_LEFT) . str_pad(ltrim($s, "\0"), 32, "\0", STR_PAD_LEFT);
}
/** Encrypts the message for one phone (the standard aes128gcm web push format). */
function push_encrypt(string $payload, string $uaPub, string $auth): string {
  $eph = openssl_pkey_new(['curve_name' => 'prime256v1', 'private_key_type' => OPENSSL_KEYTYPE_EC]);
  $asPub = ec_raw_public($eph);
  $shared = openssl_pkey_derive(openssl_pkey_get_public(ec_public_pem($uaPub)), $eph, 32);
  $ikm = hash_hkdf('sha256', $shared, 32, "WebPush: info\0" . $uaPub . $asPub, $auth);
  $salt = random_bytes(16);
  $cek = hash_hkdf('sha256', $ikm, 16, "Content-Encoding: aes128gcm\0", $salt);
  $nonce = hash_hkdf('sha256', $ikm, 12, "Content-Encoding: nonce\0", $salt);
  $ct = openssl_encrypt($payload . "\x02", 'aes-128-gcm', $cek, OPENSSL_RAW_DATA, $nonce, $tag);
  return $salt . pack('N', 4096) . chr(65) . $asPub . $ct . $tag;
}
/** Sends one notification. Returns the HTTP code (201 = delivered to Apple/Google; 404/410 = that phone unsubscribed). */
function push_send(array $sub, array $msg): int {
  $ep = (string)($sub['endpoint'] ?? ''); if (!push_host_ok($ep)) return 0;
  $uaPub = b64u_dec((string)($sub['keys']['p256dh'] ?? '')); $auth = b64u_dec((string)($sub['keys']['auth'] ?? ''));
  if (strlen($uaPub) !== 65 || strlen($auth) !== 16) return 0;
  $v = push_keys(); $p = parse_url($ep);
  $jwt = b64u(json_encode(['typ' => 'JWT', 'alg' => 'ES256'])) . '.' . b64u(json_encode(['aud' => "https://{$p['host']}", 'exp' => time() + 12 * 3600, 'sub' => SITE_URL . '/']));
  openssl_sign($jwt, $der, openssl_pkey_get_private($v['private']), OPENSSL_ALGO_SHA256);
  $jwt .= '.' . b64u(der_to_raw($der));
  $body = push_encrypt(json_encode($msg), $uaPub, $auth);
  if ($f = getenv('MOVIE_MAIL_FILE')) { file_put_contents($f, "PUSH to {$p['host']}: " . json_encode($msg) . "\n-----\n", FILE_APPEND); return 201; }
  $ch = curl_init($ep);
  curl_setopt_array($ch, [CURLOPT_POST => true, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 15, CURLOPT_POSTFIELDS => $body,
    CURLOPT_HTTPHEADER => ['Content-Type: application/octet-stream', 'Content-Encoding: aes128gcm', 'TTL: 172800', 'Urgency: high',
      "Authorization: vapid t=$jwt, k={$v['public']}"]]);
  curl_exec($ch); $code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
  return $code;
}
function push_subs(string $key): array { return json_decode((string)@file_get_contents(order_dir($key) . '/push.json'), true) ?: []; }
/** Notifies every phone that turned on notifications for this order; drops phones that unsubscribed. Never stops anything. */
function push_notify(array $o, string $title, string $body, string $url): int {
  $key = (string)($o['key'] ?? ''); $subs = push_subs($key); if (!$subs) return 0;
  $sent = 0; $keep = [];
  foreach ($subs as $s) {
    $c = push_send($s, ['title' => $title, 'body' => $body, 'url' => $url]);
    if ($c >= 200 && $c < 300) $sent++;
    if (!in_array($c, [404, 410], true)) $keep[] = $s;
  }
  if (count($keep) !== count($subs)) file_put_contents(order_dir($key) . '/push.json', json_encode(array_values($keep)), LOCK_EX);
  return $sent;
}
/** US numbers only: 10 digits, or 11 starting with 1. Returns '1XXXXXXXXXX' or ''. */
function sms_phone(string $p): string {
  $d = preg_replace('/\D/', '', $p);
  if (strlen($d) === 10) $d = "1$d";
  return (strlen($d) === 11 && $d[0] === '1' && $d[1] >= '2') ? $d : '';
}
/** Texts the customer only if texts are on, they ticked the box and gave a good number. Never stops the order if it fails. */
function send_sms(array $o, string $text): bool {
  if (!SMS_ON || SMS_SENDER === '' || empty($o['sms']['ok']) || ($to = sms_phone((string)($o['sms']['phone'] ?? ''))) === '') return false;
  $key = trim((string)@file_get_contents(SMS_KEY_FILE)); if ($key === '') return false;
  $text .= ' Reply STOP to opt out.';
  if ($f = getenv('MOVIE_MAIL_FILE')) return (bool)file_put_contents($f, "SMS to $to: $text
-----
", FILE_APPEND);
  $ch = curl_init('https://api.brevo.com/v3/transactionalSMS/sms');
  curl_setopt_array($ch, [CURLOPT_POST => true, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 20,
    CURLOPT_HTTPHEADER => ['api-key: ' . $key, 'Content-Type: application/json', 'Accept: application/json'],
    CURLOPT_POSTFIELDS => json_encode(['sender' => SMS_SENDER, 'recipient' => $to, 'content' => $text, 'type' => 'transactional', 'tag' => 'movie'])]);
  curl_exec($ch); $code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
  return $code >= 200 && $code < 300;
}
/** The same mailbox written different ways counts once: lower case, no +tag, and no dots for Gmail. */
function email_norm(string $e): string {
  $e = strtolower(trim($e)); [$u, $d] = array_pad(explode('@', $e, 2), 2, '');
  $u = explode('+', $u, 2)[0];
  if ($d === 'googlemail.com') $d = 'gmail.com';
  if ($d === 'gmail.com') $u = str_replace('.', '', $u);
  return "$u@$d";
}
/** How many free previews this email already has, and whether it has ever paid. */
/** Security log (rule 26 / sec-watch.php): does nothing when the shared logger is not on this machine (local tests). */
function mv_sec(string $kind, string $detail = '', string $level = 'info'): void {
  static $on = null; if ($on === null) $on = is_file('/home1/thrypjmy/security/sec_event.php') && (require_once '/home1/thrypjmy/security/sec_event.php') !== false;
  if ($on && function_exists('sec_event')) sec_event('movie', $kind, $detail, $level);
}
function email_previews(string $email): array {
  $n = email_norm($email); $c = 0; $paid = false; $last = ''; $lastT = '';
  foreach (glob(data_dir() . '/orders/*/order.json') ?: [] as $f) {
    $o = json_decode((string)@file_get_contents($f), true) ?: [];
    if (email_norm((string)($o['email'] ?? '')) !== $n) continue;
    if (in_array($o['status'] ?? '', ['paid', 'in_production', 'awaiting_approval', 'redo_requested', 'delivered'], true)) $paid = true;
    if (($o['status'] ?? '') !== 'cancelled') { $c++; if ((string)($o['created'] ?? '') >= $lastT) { $lastT = (string)($o['created'] ?? ''); $last = (string)($o['key'] ?? ''); } }
  }
  return [$c, $paid, $last];   // count, has a paid order, newest order key
}
// Shopify checkout (fallback since 2026-12-29, Stripe below is the main one) for the full movie: product "Personalized Emma and Bailey Movie" ($39.99 since 2026-12-19, was $29.99),
// one variant per adventure. The cart link carries the order key as a line item property ("Movie order"), so each
// Shopify order says which movie it pays for. SELLING is true since 2026-12-18 (product ACTIVE on the Online Store).
const SELLING = true;
const SHOP = 'https://xt0tep-42.myshopify.com';
const PRICE = '$39.99';
// Free gifts with every movie (Joseph, 2026-12-19; no bundle price): a personalized coloring book made from the child's
// photo (PDF) and an Emma and Bailey poster with the child in it (Joseph, 2026-12-31: "Emma and Bailey poster with your child") (PDF: producer.sh turns a jpg/png into a PDF; Joseph 2026-12-31: gifts are PDF downloads). Uploaded with `producer.sh gift KEY coloring|poster FILE`
// before `deliver`; shown on the review page and, after approval, on the customer's page.
const GIFTS = [
  'coloring' => ['label' => 'Personalized coloring book', 'value' => '$6.99', 'icon' => '🖍️'],
  'poster' => ['label' => 'Emma and Bailey posters with your child (Cartoon and Real)', 'value' => '$3.69', 'icon' => '🖼️'],
];
const GIFTS_LINE = 'Free with every movie, as PDF downloads: a 20-page personalized coloring book ($6.99 value) and Emma and Bailey posters with your child in both Cartoon and Real ($3.69 value).';
function gifts_of(string $key): array { $g = []; foreach (GIFTS as $k => $_) if (media_file($key, $k)) $g[] = $k; return $g; }
const VARIANTS = ['berry-woods' => '68506479853738', 'christmas' => '68506479886506', 'birthday' => '68506479919274',
  'dinosaur' => '68511527567530'];
// Stripe checkout (Joseph, 2026-12-29: "Yes switch the movie checkout to Stripe"). Same Stripe account as the App Planet
// portal (Coloring Club, Home Tours): the secret key is read on the server from portal-data/stripe.json (never in git).
// The buy button creates a Checkout Session (client_reference_id MOV-<key>); the order turns paid when the parent comes
// back (p.php?paid=cs_...) or, if they closed the tab, on the next admin list (stripe_sweep). No key -> the Shopify link.
const PRICE_CENTS = 3999;
// More than one child in one movie (Joseph, 2026-12-31: "Yes add second child option at 49.99"; asked about "69.99 ... up to 3 kids").
// The first child stays in $o['child'] (older orders and tools read it); children 2 and 3 are in $o['more_kids'], their photos are
// photo2.jpg and photo3.jpg. The movie tools put all photos side by side in one picture (herosheet.php) so a scene still uses at most
// 3 saved references. Prices (Joseph, 2026-12-31): two children $59.99 ("2 kids 59.99"), three $79.99 ("Make it 79.99 that gives us
// enough room for redues").
const MAX_KIDS = 3;
const KID_PRICES = [1 => 3999, 2 => 5999, 3 => 7999];
function kids(array $o): array { return array_values(array_filter(array_merge([$o['child'] ?? []], $o['more_kids'] ?? []), fn($k) => !empty($k['name']))); }
function kid_count(array $o): int { return max(1, count(kids($o))); }
function names_of(array $o): string { $n = array_column(kids($o), 'name'); return count($n) < 2 ? (string)($n[0] ?? '') : implode(', ', array_slice($n, 0, -1)) . ' and ' . end($n); }
function price_cents(array $o): int { return KID_PRICES[kid_count($o)] ?? KID_PRICES[1]; }
function price_text(array $o): string { return '$' . number_format(price_cents($o) / 100, 2); }
function kid_photo(string $key, int $i): string { return order_dir($key) . ($i ? '/photo' . ($i + 1) . '.jpg' : '/photo.jpg'); }
const MOVIE_TAX_CODE = 'txcd_10000000';   // electronically supplied services (the account uses Stripe Managed Payments, which needs one)
function stripe_key(): string {
  $j = json_decode((string)@file_get_contents(getenv('MOVIE_STRIPE_FILE') ?: '/home1/thrypjmy/portal-data/stripe.json'), true);
  return is_array($j) ? (string)($j['secret_key'] ?? '') : '';
}
function stripe_api(string $method, string $path, array $params = []): array {
  $key = stripe_key(); if ($key === '') return ['error' => ['message' => 'no Stripe key']];
  $q = http_build_query($params);
  $ch = curl_init((getenv('MOVIE_STRIPE_BASE') ?: 'https://api.stripe.com') . $path . ($method === 'GET' && $q !== '' ? "?$q" : ''));
  curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 30, CURLOPT_USERPWD => $key . ':', CURLOPT_HTTPHEADER => ['Stripe-Version: 2025-03-31.basil']]
    + ($method === 'GET' ? [] : [CURLOPT_POST => true, CURLOPT_POSTFIELDS => $q]));
  $r = curl_exec($ch); curl_close($ch);
  $j = json_decode((string)$r, true);
  return is_array($j) ? $j : ['error' => ['message' => 'Stripe did not answer']];
}
/** A Stripe payment page for this order's movie. Saves the session id on the order. Returns the URL or ''. */
function stripe_checkout(array &$o): string {
  $adv = ADVENTURES[$o['adventure']]['title'] ?? 'Emma and Bailey adventure';
  $s = stripe_api('POST', '/v1/checkout/sessions', [
    'mode' => 'payment', 'client_reference_id' => 'MOV-' . $o['key'], 'customer_email' => $o['email'],
    'line_items' => [['quantity' => 1, 'price_data' => ['currency' => 'usd', 'unit_amount' => price_cents($o), 'product_data' => [
      'name' => 'Personalized Emma and Bailey Movie' . (kid_count($o) > 1 ? ' (' . kid_count($o) . ' children)' : ''), 'description' => names_of($o) . ' in ' . $adv . ' (' . STYLES[style_of($o)]['movie'] . ')',
      'tax_code' => MOVIE_TAX_CODE]]]],
    'metadata' => ['kind' => 'movie', 'movie_order' => $o['key'], 'style' => style_of($o), 'adventure' => $o['adventure']],
    'payment_intent_data' => ['description' => 'Emma and Bailey movie ' . $o['key']],
    'success_url' => preview_url($o['key']) . '&paid={CHECKOUT_SESSION_ID}', 'cancel_url' => preview_url($o['key'])]);
  if (empty($s['id']) || empty($s['url'])) { error_log('movie stripe checkout: ' . ($s['error']['message'] ?? 'no url')); return ''; }
  $o['stripe_session'] = $s['id']; $o['history'][] = ['at' => gmdate('c'), 'status' => $o['status'], 'note' => 'Stripe checkout opened'];
  save_order($o);
  return (string)$s['url'];
}
/** Marks the order paid if its Stripe checkout is paid in full. True if the order is (now) paid by Stripe. */
function stripe_settle(array &$o, string $sid = ''): bool {
  $sid = $sid !== '' ? $sid : (string)($o['stripe_session'] ?? '');
  if (!preg_match('/^cs_[A-Za-z0-9_]{10,200}$/', $sid)) return false;
  if (!in_array($o['status'], ['new', 'preview_ready'], true)) return ($o['paid_via'] ?? '') === 'stripe';
  $s = stripe_api('GET', '/v1/checkout/sessions/' . rawurlencode($sid));
  if (($s['payment_status'] ?? '') !== 'paid' || ($s['client_reference_id'] ?? '') !== 'MOV-' . $o['key'] || (int)($s['amount_total'] ?? 0) < price_cents($o)) return false;
  $amt = '$' . number_format(((int)$s['amount_total']) / 100, 2);
  $o['status'] = 'paid'; $o['paid_via'] = 'stripe'; $o['paid_at'] = gmdate('c'); $o['stripe_session'] = $sid;
  $o['history'][] = ['at' => gmdate('c'), 'status' => 'paid', 'note' => "Stripe $sid, $amt"];
  save_order($o);
  $name = names_of($o); $adv = ADVENTURES[$o['adventure']]['title'] ?? 'the adventure'; $st = STYLES[style_of($o)]['movie'];
  @send_mail($o['email'], "Thank you! We're creating $name's movie 🎬",
    "Thank you for your order!\n\nWe're now creating $name's full $st, \"$adv\". We'll email you as soon as it's ready, along with your free gifts (a personalized coloring book and Emma and Bailey posters with $name in both Cartoon and Real, all PDF downloads).\n\nYou can check on it any time here:\n" . preview_url($o['key']) . "\n\nEmma and Bailey");
  @send_mail(OWNER_EMAIL, "Movie paid by card: $name ($amt)", "A movie was paid through Stripe.\n\nChild: $name\nAdventure: $adv\nStyle: $st\nAmount: $amt\nOrder: " . $o['key'] . "\n\nThe hourly movie run will start it.");
  return true;
}
/** For the admin list: settles open orders whose parent paid but never came back to the page. */
function stripe_sweep(): int {
  $n = 0;
  foreach (glob(data_dir() . '/orders/*/order.json') ?: [] as $f) {
    $x = json_decode((string)file_get_contents($f), true);
    if (!$x || empty($x['stripe_session']) || !in_array($x['status'], ['new', 'preview_ready'], true)) continue;
    if (strtotime($x['updated'] ?? $x['created']) < time() - 3 * 86400) continue;   // Stripe sessions expire after a day
    if (stripe_settle($x)) $n++;
  }
  return $n;
}
function checkout_url(array $o): string {
  if (!SELLING || empty(VARIANTS[$o['adventure']]) || kid_count($o) > 1) return '';   // the Shopify product is the one-child price
  $props = rtrim(strtr(base64_encode(json_encode(['Movie order' => $o['key'], 'Child' => $o['child']['name'], 'Style' => STYLES[style_of($o)]['label']])), '+/', '-_'), '=');
  return SHOP . '/cart/' . VARIANTS[$o['adventure']] . ':1?properties=' . $props . '&checkout[email]=' . rawurlencode($o['email']);
}

// Adventures shown on the landing page. 'img' is in movie/img/.
const ADVENTURES = [
  'berry-woods' => ['title' => 'The Berry Woods Adventure', 'badge' => 'Best seller', 'img' => 'adv-berry-woods.jpg',
    'clips' => ['cartoon' => 'adv-berry-woods-cartoon.mp4', 'real' => 'adv-berry-woods-real.mp4'],
    'blurb' => 'Your child joins Emma and Bailey in Berry Woods, where the Magic Book shows them the way home.'],
  'dinosaur' => ['title' => 'The Lost Baby Dinosaur', 'badge' => 'New', 'img' => 'adv-dinosaur.jpg',
    'clips' => ['cartoon' => 'adv-dinosaur-cartoon.mp4', 'real' => 'adv-dinosaur-real.mp4'],
    'blurb' => 'A baby dinosaur is lost in Berry Woods. Your child, Emma and Bailey bring it home to its mom.'],
  'superhero' => ['title' => 'The Super Hero Adventure', 'badge' => 'New', 'img' => 'adv-superhero.jpg',
    'clips' => ['cartoon' => 'adv-superhero-cartoon.mp4', 'real' => 'adv-superhero-real.mp4'],
    'blurb' => 'A shooting star gives your child super powers. With Emma and Bailey, they save Berry Town and rescue a little kitten.'],
  'race' => ['title' => 'The Big Race Adventure', 'badge' => 'New', 'img' => 'adv-race.jpg',
    'clips' => ['cartoon' => 'adv-race-cartoon.mp4', 'real' => 'adv-race-real.mp4'],
    'blurb' => 'Your child gets a racing suit and their own race car, races through Berry Woods with Bailey as co-pilot, and wins a gold medal on the winners stage.'],
  'christmas' => ['title' => 'Christmas in Berry Woods', 'badge' => 'Hot this month', 'img' => 'adv-christmas.jpg',
    'clips' => ['cartoon' => 'adv-christmas-cartoon.mp4', 'real' => 'adv-christmas-real.mp4'],
    'blurb' => 'Snow falls on Berry Woods and Santa needs a helper. Guess who Emma and Bailey pick?'],
  'birthday' => ['title' => "Bailey's Big Birthday Party", 'badge' => '', 'img' => 'adv-birthday.jpg',
    'clips' => ['cartoon' => 'adv-birthday-cartoon.mp4', 'real' => 'adv-birthday-real.mp4'],
    'blurb' => 'Bailey is throwing a party and your child is the guest of honor.'],
];
// Movie styles (Joseph, 2026-12-19: photoreal added as a second style after a test). 'cartoon' is the default.
//   cartoon: 3D animated, the Emma and Bailey episode look (tools/movie/birthday-scenes.py STYLE).
//   real:    live-action look, real-looking child, Emma and Bailey (README: "Photoreal style").
const STYLES = [
  'cartoon' => ['label' => 'Cartoon', 'movie' => 'Cartoon movie', 'long' => '3D animated cartoon', 'img' => 'style-cartoon.jpg', 'clip' => 'style-cartoon.mp4'],
  'real' => ['label' => 'Real movie', 'movie' => 'Real movie', 'long' => 'Live-action, real-looking movie', 'img' => 'style-real.jpg', 'clip' => 'style-real.mp4'],
];
function style_of(array $o): string { return isset(STYLES[$o['style'] ?? '']) ? $o['style'] : 'cartoon'; }
function style_long(array $o): string { return STYLES[style_of($o)]['long']; }
const OCCASIONS = ['Birthday', 'Christmas', 'Just because', 'A big achievement', 'Something else'];
// Super suit colors for The Super Hero Adventure, picked for each child (Joseph, 2026-12-31: "3 costume picks for the super hero
// look that can be chosen for each kid red blue for boys and pink and any other color for girls"). Gold trim, cape and star stay.
const SUITS = ['boy' => ['red' => 'Red', 'blue' => 'Blue', 'purple' => 'Purple'], 'girl' => ['pink' => 'Pink', 'purple' => 'Purple', 'teal' => 'Teal']];
const SUIT_DOTS = ['red' => '#d7262e', 'blue' => '#1f5fd6', 'pink' => '#ec3f9a', 'purple' => '#6e2bb5', 'teal' => '#0f9a8e'];
// The Big Race uses the same colors for the racing suit and car (Joseph, 2026-12-31: "driving uniform same choices for boys and girls").
const SUIT_ADVS = ['superhero', 'race'];
function suit_ok(string $adv, string $hero, string $suit): bool { return !in_array($adv, SUIT_ADVS, true) || isset(SUITS[$hero][$suit]); }
const RELATIONSHIPS = ['Parent', 'Grandparent', 'Aunt or Uncle', 'Sibling', 'Family friend', 'Other'];
const STATUSES = ['new', 'preview_ready', 'paid', 'in_production', 'awaiting_approval', 'redo_requested', 'delivered', 'cancelled'];

function data_dir(): string { return rtrim(getenv('MOVIE_DATA') ?: '/home1/thrypjmy/movie-orders', '/'); }
function order_dir(string $key): string { return data_dir() . '/orders/' . $key; }
function clean_key(?string $k): string { return preg_replace('/[^A-Za-z0-9]/', '', (string)$k) ?? ''; }
function h(?string $s): string { return htmlspecialchars((string)$s, ENT_QUOTES, 'UTF-8'); }

function load_order(string $key): ?array {
  if ($key === '' || strlen($key) < 16) return null;
  $j = @file_get_contents(order_dir($key) . '/order.json');
  return $j ? json_decode($j, true) : null;
}
function save_order(array $o): void {
  $o['updated'] = gmdate('c');
  $f = order_dir($o['key']) . '/order.json';
  file_put_contents("$f.tmp", json_encode($o, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES), LOCK_EX);
  rename("$f.tmp", $f);
}
function new_key(): string {
  $a = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789'; $k = '';
  for ($i = 0; $i < 22; $i++) $k .= $a[random_int(0, strlen($a) - 1)];
  return $k;
}
function clean_line(string $s, int $max): string {
  $s = trim(preg_replace('/[\x00-\x1F\x7F]+/u', ' ', $s) ?? '');
  return mb_substr($s, 0, $max);
}
// $html (optional) adds an HTML part next to the plain text (multipart/alternative), e.g. for buttons.
function send_mail(string $to, string $subject, string $body, string $replyTo = '', string $html = ''): bool {
  $headers = ['From: ' . BRAND . ' Movies <' . FROM_EMAIL . '>', 'MIME-Version: 1.0'];
  if ($html === '') { $headers[] = 'Content-Type: text/plain; charset=UTF-8'; $headers[] = 'Content-Transfer-Encoding: 8bit'; }
  else {
    $b = 'eb' . bin2hex(random_bytes(8)); $headers[] = "Content-Type: multipart/alternative; boundary=\"$b\"";
    $body = "--$b\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n" . chunk_split(base64_encode($body)) .
      "--$b\r\nContent-Type: text/html; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n" . chunk_split(base64_encode($html)) . "--$b--\r\n";
  }
  if ($replyTo !== '') $headers[] = "Reply-To: $replyTo";
  if ($f = getenv('MOVIE_MAIL_FILE'))
    return (bool)file_put_contents($f, "To: $to\n" . implode("\n", $headers) . "\nSubject: $subject\n\n$body\n-----\n", FILE_APPEND);
  return @mail($to, '=?UTF-8?B?' . base64_encode($subject) . '?=', $body, implode("\r\n", $headers), '-f' . FROM_EMAIL);
}
function preview_url(string $key): string { return SITE_URL . '/p.php?k=' . $key; }
// Owner approval (Joseph, 2026-12-19: "I would still like to approve each movie for now before it goes out"):
// a finished movie waits in status awaiting_approval; the owner gets an email with review.php?k=KEY&t=TOKEN and
// only the Approve button there (or the producer API's approve) sends it to the customer.
function review_url(array $o): string { return SITE_URL . '/review.php?k=' . $o['key'] . '&t=' . $o['review_token']; }
// Owner alert with three buttons: Review (watch), Approve, Redo (say what to change). All open review.php; nothing
// changes until a button on that page is pressed (so mail scanners that open links can't approve anything).
function alert_owner_review(array $o): bool {
  $name = names_of($o); $adv = ADVENTURES[$o['adventure']]['title'] ?? 'Adventure'; $u = review_url($o);
  $gifts = implode(', ', array_map(fn($g) => GIFTS[$g]['label'], gifts_of($o['key']))) ?: 'none attached yet';
  $text = "A finished movie is waiting for your OK.\n\nChild: $name\nAdventure: $adv\nStyle: " . style_long($o) . "\nFree gifts: $gifts\nMessage: " . ($o['message'] ?? '') .
    "\n\nReview: $u\nApprove: $u&go=approve\nRedo: $u&go=redo\n\nThe customer gets it only after you approve.\n";
  $btn = fn($href, $label, $bg) => '<a href="' . h($href) . '" style="display:inline-block;margin:6px 6px 6px 0;padding:12px 22px;border-radius:999px;background:' . $bg . ';color:#1b2340;font:600 17px Arial,sans-serif;text-decoration:none">' . $label . '</a>';
  $html = '<div style="font:16px Arial,sans-serif;color:#1b2340"><p>A finished movie is waiting for your OK.</p>' .
    '<p><b>' . h($name) . '</b> · ' . h($adv) . '<br>Style: ' . h(style_long($o)) . '<br>Free gifts: ' . h($gifts) . '<br>Message: ' . h($o['message'] ?? '') . '</p><p>' .
    $btn($u, '▶ Review', '#cfe3ff') . $btn("$u&go=approve", '✓ Approve', '#ffd54a') . $btn("$u&go=redo", '↻ Redo', '#ffd0d0') .
    '</p><p style="color:#667">The customer gets it only after you approve.</p></div>';
  return send_mail(OWNER_EMAIL, "Approve movie: $name ($adv)", $text, '', $html);
}
function review_ok(array $o, string $t): bool { return !empty($o['review_token']) && hash_equals($o['review_token'], $t); }
function deliver_to_customer(array &$o, string $note = ''): bool {
  $name = names_of($o); $adv = ADVENTURES[$o['adventure']]['title'] ?? 'your adventure';
  $o['status'] = 'delivered'; $o['delivered_at'] = gmdate('c');
  $o['history'][] = ['at' => gmdate('c'), 'status' => 'delivered'] + ($note !== '' ? ['note' => $note] : []);
  @send_sms($o, "$name's Emma and Bailey movie is ready! Watch and download it here: " . preview_url($o['key']));
  @push_notify($o, "$name's movie is ready! 🎉", 'Tap to watch and download it.', preview_url($o['key']));
  return send_mail($o['email'], "$name's movie is ready! 🎉",
    "Hi!\n\n$name's movie $adv is ready to watch and download:\n" . preview_url($o['key']) .
    (gifts_of($o['key']) ? "\n\nYour free gifts are on the same page: " . implode(' and ', array_map(fn($g) => ['coloring' => "$name's personalized coloring book", 'poster' => "Emma and Bailey posters with $name in both Cartoon and Real"][$g], gifts_of($o['key']))) . " (PDF downloads). Print them as often as you like!" : '') .
    "\n\nWe hope $name " . (kid_count($o) > 1 ? 'love' : 'loves') . " it! As promised, we'll delete " . (kid_count($o) > 1 ? 'the photos' : "$name's photo") . " in " . PHOTO_DAYS_AFTER_DELIVERY . " days.\n\nEmma and Bailey\n");
}
function media_file(string $key, string $kind): ?string {
  foreach (['jpg', 'png', 'mp4', 'pdf'] as $ext) { $f = order_dir($key) . "/$kind.$ext"; if (is_file($f)) return $f; }
  return null;
}
// ---- Site tracker (Joseph 2026-12-19: "add the same site tracking as I did for home tours"). Same cookie-free counter as the
// App Planet USA tours page (lv_track): one visit per visitor per day by a salted hash, the source, and what they clicked.
// The admin's Movies tab (App Planet USA portal, movies-admin.php) reads <data_dir>/stats/<day>.json.
const MV_TEV = ['view' => 'Page views', 'clip' => 'Sample clip plays', 'card' => 'Adventure picked', 'begin' => 'Started the order form',
  'start' => 'Free preview requested', 'preview' => 'Preview page views', 'buy' => 'Buy button clicks'];
function stats_dir(): string { $d = data_dir() . '/stats'; if (!is_dir($d)) @mkdir($d, 0750, true); return $d; }
function mv_is_bot(string $ua): bool {
  return $ua === '' || (bool)preg_match('/bot|crawl|spider|slurp|preview|fetch|monitor|headless|lighthouse|curl|wget|python|scrapy|httpclient|facebookexternalhit|whatsapp|telegram|discord|skype|embedly|uptime|pingdom/i', $ua);
}
/** Where a visit came from: ?s= / utm_source first, then the referring site (same names as the portal's tr_source). */
function mv_source(string $tag, string $ref): string {
  $tag = strtolower(preg_replace('/[^a-z0-9]/i', '', $tag));
  $alias = ['fb' => 'facebook', 'ig' => 'instagram', 'tt' => 'tiktok', 'yt' => 'youtube', 'twitter' => 'x', 'link' => 'direct'];
  $tag = $alias[$tag] ?? $tag;
  $known = ['google', 'bing', 'yahoo', 'duckduckgo', 'facebook', 'instagram', 'tiktok', 'youtube', 'x', 'linkedin', 'pinterest', 'snapchat', 'reddit', 'email', 'direct'];
  if ($tag !== '' && in_array($tag, $known, true)) return $tag;
  $host = preg_replace('/^(www|m|l|lm|mobile)\./', '', strtolower((string)parse_url($ref, PHP_URL_HOST)));
  if ($host === '' || $host === 'doglovers.space') return 'direct';
  $map = ['google' => '/(^|\.)google\./', 'bing' => '/(^|\.)bing\.com$/', 'yahoo' => '/yahoo\./', 'duckduckgo' => '/duckduckgo\.com$/',
    'facebook' => '/facebook\.com$|fb\.me$|fb\.com$/', 'instagram' => '/instagram\.com$/', 'tiktok' => '/tiktok\.com$/', 'youtube' => '/youtube\.com$|youtu\.be$/',
    'x' => '/(^|\.)(x|twitter)\.com$|t\.co$/', 'linkedin' => '/linkedin\.com$|lnkd\.in$/', 'pinterest' => '/pinterest\./', 'snapchat' => '/snapchat\.com$/',
    'reddit' => '/reddit\.com$/', 'email' => '/mail\.|outlook\.|proton/'];
  foreach ($map as $k => $re) if (preg_match($re, $host)) return $k;
  return 'site:' . substr($host, 0, 60);
}
function mv_track(array $in): bool {
  $ua = substr((string)($_SERVER['HTTP_USER_AGENT'] ?? ''), 0, 400); if (mv_is_bot($ua)) return false;
  $e = (string)($in['e'] ?? ''); if (!isset(MV_TEV[$e])) return false;
  $day = gmdate('Y-m-d'); $dir = stats_dir();
  $sf = "$dir/salt.txt"; if (!is_file($sf)) { @file_put_contents($sf, bin2hex(random_bytes(16))); @chmod($sf, 0640); }
  $who = substr(hash('sha256', $day . '|' . ($_SERVER['REMOTE_ADDR'] ?? '') . '|' . $ua . '|' . trim((string)@file_get_contents($sf))), 0, 16);
  $h = @fopen("$dir/$day.json", 'c+'); if (!$h) return false; flock($h, LOCK_EX);
  $j = json_decode(stream_get_contents($h) ?: '{}', true); if (!is_array($j)) $j = [];
  if (in_array($e, ['view', 'preview'], true) && empty($j['u'][$who]) && count($j['u'] ?? []) < 50000) {
    $j['u'][$who] = 1; $src = mv_source((string)($in['s'] ?? ''), (string)($in['r'] ?? '')); $j['src'][$src] = ($j['src'][$src] ?? 0) + 1; }
  $j['e'][$e] = ($j['e'][$e] ?? 0) + 1;
  ftruncate($h, 0); rewind($h); fwrite($h, json_encode($j, JSON_UNESCAPED_SLASHES)); fflush($h); flock($h, LOCK_UN); fclose($h);
  return true;
}
/** Tracker script. $page: 'home' (landing page) or 'preview' (a customer's preview page). Skipped for viewers who turned
 *  tracking off (localStorage "tr-off" = "1", the same switch as the stores). movie.js calls mvT("start") after an order is sent. */
function track_js(string $page): string {
  $js = '(function(){function T(e){try{if(localStorage.getItem("tr-off")==="1")return;}catch(x){}var q=new URLSearchParams(location.search);'
    . 'var b=JSON.stringify({e:e,r:document.referrer,s:q.get("s")||q.get("utm_source")||""});'
    . 'if(navigator.sendBeacon)navigator.sendBeacon("track.php",new Blob([b],{type:"application/json"}));else fetch("track.php",{method:"POST",body:b,keepalive:true});}window.mvT=T;';
  if ($page === 'home') $js .= 'T("view");document.querySelectorAll(".pv,.styles .play").forEach(function(b){b.addEventListener("click",function(){T("clip");});});'
    . 'document.querySelectorAll(".card").forEach(function(c){c.addEventListener("click",function(){T("card");});});'
    . 'var f=document.getElementById("f");if(f){var bg=0;f.addEventListener("input",function(){if(!bg){bg=1;T("begin");}},true);}';
  else $js .= 'T("preview");document.querySelectorAll("form[method=post]").forEach(function(f){f.addEventListener("submit",function(){T("buy");},true);});';
  return '<script>' . $js . '})();</script>';
}
// Deletes children's photos PHOTO_DAYS_AFTER_DELIVERY days after delivery (and from cancelled orders after 30 days).
function purge_old_photos(): int {
  $n = 0;
  foreach (glob(data_dir() . '/orders/*/order.json') ?: [] as $f) {
    $o = json_decode((string)file_get_contents($f), true) ?: [];
    $photos = array_filter(glob(dirname($f) . '/photo{,2,3}.jpg', GLOB_BRACE) ?: [], 'is_file');
    if (!$photos) continue;
    $t = $o['status'] === 'delivered' ? strtotime($o['delivered_at'] ?? 'now') + PHOTO_DAYS_AFTER_DELIVERY * 86400
       : (in_array($o['status'], ['new', 'preview_ready', 'cancelled'], true) ? strtotime($o['created']) + 30 * 86400 : PHP_INT_MAX);
    if (time() >= $t) { foreach ($photos as $photo) unlink($photo); $o['photo_deleted_at'] = gmdate('c'); $o['key'] = basename(dirname($f)); save_order($o); $n++; }
  }
  return $n;
}
// ---- Daily ad agent, step 1 (Joseph 2026-12-20). tools/movie/ad-agent.sh makes 15-second reels from existing clips and posts each
// here (admin/api.php a=ad_new). The reel is kept as a plain file in ../adq/ (iPhones play plain files, not PHP-served video) under an
// unguessable name; the record is <data_dir>/ads/<id>.json. Joseph gets an email with Review / Approve / Redo / Skip (adreview.php).
// Nothing is posted or spent in step 1: Approve only marks the reel ready for step 2 (posting + a new Shop Now ad).
function ads_dir(): string { $d = data_dir() . '/ads'; if (!is_dir($d)) @mkdir($d, 0750, true); return $d; }
function ad_load(string $id): ?array { $id = preg_replace('/[^a-z0-9-]/', '', $id) ?? ''; $f = ads_dir() . "/$id.json";
  return $id !== '' && is_file($f) ? (json_decode((string)file_get_contents($f), true) ?: null) : null; }
function ad_save(array $a): void { file_put_contents(ads_dir() . '/' . $a['id'] . '.json', json_encode($a, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE), LOCK_EX); }
function ad_url(array $a): string { return SITE_URL . '/adreview.php?id=' . $a['id'] . '&t=' . $a['token']; }
function alert_owner_ad(array $a): bool {
  $u = ad_url($a); $hook = implode(' ', $a['hook']) . ' ' . implode(' ', $a['hook2']);
  $text = "A new 15-second ad is ready for your OK.\n\nHook: $hook\nCaption: {$a['caption']}\n\nReview: $u\nApprove: $u&go=approve\nRedo: $u&go=redo\nSkip: $u&go=skip\n\nNothing is posted until you approve.\n";
  $btn = fn($href, $label, $bg) => '<a href="' . h($href) . '" style="display:inline-block;margin:6px 6px 6px 0;padding:12px 22px;border-radius:999px;background:' . $bg . ';color:#1b2340;font:600 17px Arial,sans-serif;text-decoration:none">' . $label . '</a>';
  $html = '<div style="font:16px Arial,sans-serif;color:#1b2340"><p>A new 15-second ad is ready for your OK.</p>'
    . '<p><a href="' . h($u) . '"><img src="' . h(SITE_URL . '/adq/' . $a['poster']) . '" alt="" width="240" style="border-radius:12px;border:3px solid #e8b64c"></a></p>'
    . '<p><b>' . h($hook) . '</b></p><p style="color:#445">' . h($a['caption']) . '</p><p>'
    . $btn($u, '▶ Review', '#cfe3ff') . $btn("$u&go=approve", '✓ Approve', '#ffd54a') . $btn("$u&go=redo", '↻ Redo', '#ffd0d0') . $btn("$u&go=skip", '✕ Skip', '#e6e6ee')
    . '</p><p style="color:#667">Nothing is posted until you approve.</p></div>';
  return send_mail(OWNER_EMAIL, 'New ad to approve: ' . $hook, $text, '', $html);
}
