<?php
// Receives the 4-step form (multipart POST) and creates an order with the child's photo.
// The photo is decoded and re-encoded with GD, which drops EXIF (GPS, camera) data.
declare(strict_types=1);
require __DIR__ . '/lib.php';
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
function out(int $code, array $a): never { http_response_code($code); echo json_encode($a); exit; }

if ($_SERVER['REQUEST_METHOD'] !== 'POST') out(405, ['ok' => false, 'error' => 'POST only']);
if (($_POST['website'] ?? '') !== '') out(200, ['ok' => true]);           // honeypot: bots fill every field

// simple per-IP limit
$ipHash = hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . 'movie');
$rl = data_dir() . '/ratelimit.json';
@mkdir(data_dir() . '/orders', 0700, true);
$hits = json_decode((string)@file_get_contents($rl), true) ?: [];
$hits = array_filter($hits, fn($t) => $t > time() - 86400);
$mine = array_filter($hits, fn($t, $k) => str_starts_with((string)$k, $ipHash), ARRAY_FILTER_USE_BOTH);
if (count(array_filter($mine, fn($t) => $t > time() - 3600)) >= ORDERS_PER_IP_PER_HOUR || count($mine) >= ORDERS_PER_IP_PER_DAY)
  { mv_sec('rate_limited', 'free preview form'); out(429, ['ok' => false, 'error' => 'Too many previews from this connection today. Please try again tomorrow, or use Contact us.']); }

$adv = (string)($_POST['adventure'] ?? '');
$name = clean_line((string)($_POST['name'] ?? ''), 40);
$pron = clean_line((string)($_POST['pronunciation'] ?? ''), 60);
$hero = (string)($_POST['hero'] ?? '');
$suit = in_array($adv, SUIT_ADVS, true) ? (string)($_POST['suit'] ?? '') : '';
$style = (string)($_POST['style'] ?? 'cartoon'); // picked on the preview page now (both styles are previewed)
$rel = (string)($_POST['relationship'] ?? '');
$occ = (string)($_POST['occasion'] ?? '');
$msg = clean_line((string)($_POST['message'] ?? ''), 150);
$email = trim((string)($_POST['email'] ?? ''));
$errs = [];
if (!isset(ADVENTURES[$adv])) $errs[] = 'Pick an adventure.';
if ($name === '' || !preg_match('/^[\p{L}\p{M}\' .-]+$/u', $name)) $errs[] = "Enter the child's first name (letters only).";
if (!in_array($hero, ['boy', 'girl'], true)) $errs[] = 'Choose boy or girl.';
elseif (!suit_ok($adv, $hero, $suit)) $errs[] = $adv === 'race' ? 'Choose a racing suit color.' : 'Choose a super suit color.';
if (!isset(STYLES[$style])) $errs[] = 'Choose a movie style.';
if (!in_array($rel, RELATIONSHIPS, true)) $errs[] = 'Choose your relationship to the child.';
if (!in_array($occ, OCCASIONS, true)) $errs[] = 'Choose the occasion.';
if (!filter_var($email, FILTER_VALIDATE_EMAIL) || strlen($email) > 120) $errs[] = 'Enter a valid email address.';
if (($_POST['consent'] ?? '') !== 'yes') $errs[] = "Please confirm you have permission to use this child's photo.";
$up = $_FILES['photo'] ?? null;
if (!$up || ($up['error'] ?? 1) !== UPLOAD_ERR_OK) $errs[] = 'Add a photo of the child.';
elseif ($up['size'] > MAX_UPLOAD) $errs[] = 'That photo is too large (15 MB max).';
// Children 2 and 3 (optional): name2/pronunciation2/hero2/photo2, name3/...
$more = []; $moreUp = [];
for ($i = 2; $i <= MAX_KIDS; $i++) {
  $n = clean_line((string)($_POST["name$i"] ?? ''), 40);
  if ($n === '') break;                       // child 3 only counts when child 2 is there
  $o2 = ['name' => $n, 'pronunciation' => clean_line((string)($_POST["pronunciation$i"] ?? ''), 60), 'hero' => (string)($_POST["hero$i"] ?? '')];
  if (in_array($adv, SUIT_ADVS, true)) $o2['suit'] = (string)($_POST["suit$i"] ?? '');
  if (!preg_match('/^[\p{L}\p{M}\' .-]+$/u', $n)) $errs[] = "Enter child $i's first name (letters only).";
  if (!in_array($o2['hero'], ['boy', 'girl'], true)) $errs[] = "Choose boy or girl for child $i.";
  elseif (!suit_ok($adv, $o2['hero'], (string)($o2['suit'] ?? ''))) $errs[] = ($adv === 'race' ? 'Choose a racing suit color' : 'Choose a super suit color') . " for $n.";
  $u = $_FILES["photo$i"] ?? null;
  if (!$u || ($u['error'] ?? 1) !== UPLOAD_ERR_OK) $errs[] = "Add a photo of $n.";
  elseif ($u['size'] > MAX_UPLOAD) $errs[] = "The photo of $n is too large (15 MB max).";
  $more[] = $o2; $moreUp[] = $u;
}
if ($errs) out(422, ['ok' => false, 'error' => implode(' ', $errs)]);
if (email_norm($email) !== email_norm(OWNER_EMAIL)) {
  [$had, $paidBefore, $lastKey] = email_previews($email);
  if (!$paidBefore && $had >= PREVIEWS_PER_EMAIL) {
    // Same answer as a new order, so the page never tells anyone whether an email has been used. The email itself explains.
    send_mail($email, 'Your free Emma and Bailey preview',
      "Hi!\n\nThis email already has its free preview (Cartoon and Real), so we did not create another one.\n\n" .
      ($lastKey !== '' ? "Your preview page: " . preview_url($lastKey) . "\n\nOpen it to choose your movie." : 'Please use the link in our earlier email.') .
      " If you need help, use Contact us on " . SITE_URL . "/\n\nEmma and Bailey\n");
    mv_sec('free_reuse', 'second free preview for one email');
    $hits[$ipHash . '-dup-' . bin2hex(random_bytes(4))] = time(); file_put_contents($rl, json_encode($hits), LOCK_EX);
    out(200, ['ok' => true]);
  }
}

/** Decodes an uploaded photo and re-encodes it (drops EXIF); returns the image or stops with a message. */
function read_photo(array $up, string $who): GdImage {
  $mime = (new finfo(FILEINFO_MIME_TYPE))->file($up['tmp_name']);
  $img = match ($mime) {
    'image/jpeg' => @imagecreatefromjpeg($up['tmp_name']),
    'image/png' => @imagecreatefrompng($up['tmp_name']),
    'image/webp' => @imagecreatefromwebp($up['tmp_name']),
    default => false,
  };
  if (!$img) out(422, ['ok' => false, 'error' => "Please use a JPG, PNG or WebP photo$who."]);
  if (imagesx($img) < 300 || imagesy($img) < 300) out(422, ['ok' => false, 'error' => "That photo$who is too small. Please use a clearer photo."]);
  $max = 2000; $w = imagesx($img); $hgt = imagesy($img);
  if (max($w, $hgt) > $max) { $s = $max / max($w, $hgt); $img = imagescale($img, (int)round($w * $s), (int)round($hgt * $s)); }
  return $img;
}
$img = read_photo($up, $more ? " of $name" : '');
$imgs = []; foreach ($moreUp as $j => $u) $imgs[] = read_photo($u, ' of ' . $more[$j]['name']);

$key = new_key();
$dir = order_dir($key);
if (!mkdir($dir, 0700, true)) out(500, ['ok' => false, 'error' => 'Could not save your order. Please try again.']);
imagejpeg($img, "$dir/photo.jpg", 92);
foreach ($imgs as $j => $im) imagejpeg($im, "$dir/photo" . ($j + 2) . '.jpg', 92);
$o = ['key' => $key, 'status' => 'new', 'created' => gmdate('c'), 'adventure' => $adv, 'style' => $style,
  'child' => ['name' => $name, 'pronunciation' => $pron, 'hero' => $hero] + ($suit !== '' ? ['suit' => $suit] : []), 'more_kids' => $more,
  'relationship' => $rel, 'occasion' => $occ, 'message' => $msg, 'email' => $email,
  'sms' => (SMS_ON && ($_POST['sms_ok'] ?? '') === 'yes' && ($ph = sms_phone((string)($_POST['phone'] ?? ''))) !== '')
    ? ['ok' => true, 'phone' => $ph, 'at' => gmdate('c'), 'text' => 'Text me when my preview and movie are ready (up to 3 texts per order; message and data rates may apply; reply STOP to opt out)'] : ['ok' => false],
  'consent' => ['given' => true, 'at' => gmdate('c'), 'text' => "I confirm I have permission to use this child's photo to create their adventure."],
  'youtube' => ['share' => ($_POST['yt_optout'] ?? '') !== 'yes', 'at' => gmdate('c'), 'via' => 'order form'],
  'history' => [['at' => gmdate('c'), 'status' => 'new']]];
save_order($o);
// Start the free preview right now instead of waiting for the next cron minute (studio/movie-preview.php, locked against overlap).
if (function_exists('exec')) @exec('nohup /usr/local/bin/php /home1/thrypjmy/public_html/appplanetusa/studio/movie-preview.php --follow >> /home1/thrypjmy/studio-data/movie-preview.log 2>&1 &');
$hits[$ipHash . '-' . $key] = time();
file_put_contents($rl, json_encode($hits), LOCK_EX);

$title = ADVENTURES[$adv]['title'];
$all = names_of($o); $many = count($more) > 0;
send_mail($email, "We're creating $all's free preview!",
  "Hi!\n\nThank you for choosing $title. We're creating $all's free preview now, as a 3D cartoon and as a real-looking movie, and will email you as soon as it's ready" .
  " (usually within 24 hours).\n\nYour preview page: " . preview_url($key) . "\n\nYou only pay if you love it.\n\n" .
  ($many ? "We use the photos only to create this movie. They are never shared or made public, and we delete them " : "We use $name's photo only to create this movie. It is never shared or made public, and we delete it ") .
  PHOTO_DAYS_AFTER_DELIVERY . " days after the movie is delivered.\n\nEmma and Bailey\n" . SITE_URL . "/\n");
send_mail(OWNER_EMAIL, "New movie preview order: $all ($title)",
  "Adventure: $title\nStyle: both previews (customer picks at checkout)\nChild: $name" . ($pron ? " ($pron)" : '') . ", $hero" . ($suit ? ", $suit suit" : '') . "\n" .
  implode('', array_map(fn($k, $i) => 'Child ' . ($i + 2) . ': ' . $k['name'] . ($k['pronunciation'] ? " ({$k['pronunciation']})" : '') . ", {$k['hero']}" . (!empty($k['suit']) ? ", {$k['suit']} suit" : '') . "\n", $more, array_keys($more))) .
  ($many ? 'Price: ' . price_text($o) . ' (' . count(kids($o)) . " children)\n" : '') . "From: $rel, occasion: $occ\nMessage: $msg\n" .
  "Email: $email\nKey: $key\nPreview page: " . preview_url($key) . "\n", $email);
out(200, ['ok' => true]);   // the preview link goes only to the email address (security review 2026-12-31)
