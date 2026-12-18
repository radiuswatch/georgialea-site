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
// Shopify checkout for the full movie: product "Personalized Emma and Bailey Movie" ($29.99, Joseph 2026-12-18),
// one variant per adventure. The cart link carries the order key as a line item property ("Movie order"), so each
// Shopify order says which movie it pays for. SELLING stays false while the product is a DRAFT (the link would fail).
const SELLING = false;
const SHOP = 'https://xt0tep-42.myshopify.com';
const PRICE = '$29.99';
const VARIANTS = ['berry-woods' => '68506479853738', 'christmas' => '68506479886506', 'birthday' => '68506479919274'];
function checkout_url(array $o): string {
  if (!SELLING || empty(VARIANTS[$o['adventure']])) return '';
  $props = rtrim(strtr(base64_encode(json_encode(['Movie order' => $o['key'], 'Child' => $o['child']['name']])), '+/', '-_'), '=');
  return SHOP . '/cart/' . VARIANTS[$o['adventure']] . ':1?properties=' . $props . '&checkout[email]=' . rawurlencode($o['email']);
}

// Adventures shown on the landing page. 'img' is in movie/img/.
const ADVENTURES = [
  'berry-woods' => ['title' => 'The Berry Woods Adventure', 'badge' => 'Best seller', 'img' => 'adv-berry-woods.jpg',
    'blurb' => 'Your child joins Emma and Bailey in Berry Woods, where the Magic Book shows them the way home.'],
  'christmas' => ['title' => 'Christmas in Berry Woods', 'badge' => 'Hot this month', 'img' => 'adv-christmas.jpg',
    'blurb' => 'Snow falls on Berry Woods and Santa needs a helper. Guess who Emma and Bailey pick?'],
  'birthday' => ['title' => "Bailey's Big Birthday Party", 'badge' => '', 'img' => 'adv-birthday.jpg',
    'blurb' => 'Bailey is throwing a party and your child is the guest of honor.'],
];
const OCCASIONS = ['Birthday', 'Christmas', 'Just because', 'A big achievement', 'Something else'];
const RELATIONSHIPS = ['Parent', 'Grandparent', 'Aunt or Uncle', 'Sibling', 'Family friend', 'Other'];
const STATUSES = ['new', 'preview_ready', 'paid', 'in_production', 'delivered', 'cancelled'];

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
function send_mail(string $to, string $subject, string $body, string $replyTo = ''): bool {
  $headers = ['From: ' . BRAND . ' Movies <' . FROM_EMAIL . '>', 'MIME-Version: 1.0',
    'Content-Type: text/plain; charset=UTF-8', 'Content-Transfer-Encoding: 8bit'];
  if ($replyTo !== '') $headers[] = "Reply-To: $replyTo";
  if ($f = getenv('MOVIE_MAIL_FILE'))
    return (bool)file_put_contents($f, "To: $to\n" . implode("\n", $headers) . "\nSubject: $subject\n\n$body\n-----\n", FILE_APPEND);
  return @mail($to, '=?UTF-8?B?' . base64_encode($subject) . '?=', $body, implode("\r\n", $headers), '-f' . FROM_EMAIL);
}
function preview_url(string $key): string { return SITE_URL . '/p.php?k=' . $key; }
function media_file(string $key, string $kind): ?string {
  foreach (['jpg', 'png', 'mp4'] as $ext) { $f = order_dir($key) . "/$kind.$ext"; if (is_file($f)) return $f; }
  return null;
}
// Deletes children's photos PHOTO_DAYS_AFTER_DELIVERY days after delivery (and from cancelled orders after 30 days).
function purge_old_photos(): int {
  $n = 0;
  foreach (glob(data_dir() . '/orders/*/order.json') ?: [] as $f) {
    $o = json_decode((string)file_get_contents($f), true) ?: [];
    $photo = dirname($f) . '/photo.jpg';
    if (!is_file($photo)) continue;
    $t = $o['status'] === 'delivered' ? strtotime($o['delivered_at'] ?? 'now') + PHOTO_DAYS_AFTER_DELIVERY * 86400
       : (in_array($o['status'], ['new', 'preview_ready', 'cancelled'], true) ? strtotime($o['created']) + 30 * 86400 : PHP_INT_MAX);
    if (time() >= $t) { unlink($photo); $o['photo_deleted_at'] = gmdate('c'); $o['key'] = basename(dirname($f)); save_order($o); $n++; }
  }
  return $n;
}
