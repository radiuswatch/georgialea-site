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
// Shopify checkout for the full movie: product "Personalized Emma and Bailey Movie" ($39.99 since 2026-12-19, was $29.99),
// one variant per adventure. The cart link carries the order key as a line item property ("Movie order"), so each
// Shopify order says which movie it pays for. SELLING is true since 2026-12-18 (product ACTIVE on the Online Store).
const SELLING = true;
const SHOP = 'https://xt0tep-42.myshopify.com';
const PRICE = '$39.99';
// Free gifts with every movie (Joseph, 2026-12-19; no bundle price): a personalized coloring book made from the child's
// photo (PDF) and a random Emma and Bailey poster (printable image). Uploaded with `producer.sh gift KEY coloring|poster FILE`
// before `deliver`; shown on the review page and, after approval, on the customer's page.
const GIFTS = [
  'coloring' => ['label' => 'Personalized coloring book', 'value' => '$9.99', 'icon' => '🖍️'],
  'poster' => ['label' => 'Emma and Bailey poster', 'value' => '$3.69', 'icon' => '🖼️'],
];
const GIFTS_LINE = 'Free with every movie: a 20-page personalized coloring book ($9.99 value) and an Emma and Bailey poster ($3.69 value).';
function gifts_of(string $key): array { $g = []; foreach (GIFTS as $k => $_) if (media_file($key, $k)) $g[] = $k; return $g; }
const VARIANTS = ['berry-woods' => '68506479853738', 'christmas' => '68506479886506', 'birthday' => '68506479919274',
  'dinosaur' => '68511527567530'];
function checkout_url(array $o): string {
  if (!SELLING || empty(VARIANTS[$o['adventure']])) return '';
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
  $name = $o['child']['name']; $adv = ADVENTURES[$o['adventure']]['title'] ?? 'Adventure'; $u = review_url($o);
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
  $name = $o['child']['name']; $adv = ADVENTURES[$o['adventure']]['title'] ?? 'your adventure';
  $o['status'] = 'delivered'; $o['delivered_at'] = gmdate('c');
  $o['history'][] = ['at' => gmdate('c'), 'status' => 'delivered'] + ($note !== '' ? ['note' => $note] : []);
  return send_mail($o['email'], "$name's movie is ready! 🎉",
    "Hi!\n\n$name's movie $adv is ready to watch and download:\n" . preview_url($o['key']) .
    (gifts_of($o['key']) ? "\n\nYour free gifts are on the same page: " . implode(' and ', array_map(fn($g) => ['coloring' => "$name's personalized coloring book", 'poster' => 'an Emma and Bailey poster'][$g], gifts_of($o['key']))) . ". Print them as often as you like!" : '') .
    "\n\nWe hope $name loves it! As promised, we'll delete $name's photo in " . PHOTO_DAYS_AFTER_DELIVERY . " days.\n\nEmma and Bailey\n");
}
function media_file(string $key, string $kind): ?string {
  foreach (['jpg', 'png', 'mp4', 'pdf'] as $ext) { $f = order_dir($key) . "/$kind.$ext"; if (is_file($f)) return $f; }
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
