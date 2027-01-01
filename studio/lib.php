<?php
/* Spark Studios: shared code for the working studio (appplanetusa.com/studio/, test home while it is built).
 *
 * Private data lives OUTSIDE public_html, in STUDIO_HOME/studio-data/ (server: /home1/thrypjmy/studio-data/):
 *   config.json   keys and settings, entered by the owner on the admin Settings page (never in this repo)
 *   users/        one file per account: email, credit balance, open Stripe checkouts
 *   jobs/         one file per creation: tool, model, prompt, price, status, result file
 *   media/        finished pictures and videos, and photos people added
 *   ledger.jsonl  every credit change, one line each (top-ups, creations, refunds, gifts)
 *   codes/ rate/ sessions/  sign-in codes, rate limits, sign-in sessions
 * 1 credit = 1 US cent. Credits come off when a creation starts and go back automatically if it fails.
 * Local testing: STUDIO_HOME=/some/dir STUDIO_MAIL_FILE=/tmp/mail.txt php -S ... (fake Stripe: STUDIO_STRIPE_BASE). */
declare(strict_types=1);

define('ST_HOME', getenv('STUDIO_HOME') ?: dirname(__DIR__, 3));
define('ST_DATA', ST_HOME . '/studio-data');
// Two addresses serve this same folder: sparkstudiosai.com (its own domain) and appplanetusa.com/studio (the first test home).
define('ST_OWN_DOMAIN', (bool)preg_match('/^(www\.)?sparkstudiosai\.com$/i', $_SERVER['HTTP_HOST'] ?? ''));
define('ST_SITE', getenv('STUDIO_SITE') ?: (ST_OWN_DOMAIN ? 'https://sparkstudiosai.com' : 'https://appplanetusa.com/studio'));
define('ST_FROM', 'studio@appplanetusa.com');
define('ST_BRAND', 'Spark Studios');
require __DIR__ . '/models.php';
require __DIR__ . '/book.php';
require __DIR__ . '/episode.php';
require __DIR__ . '/kit.php';   // business suite: card + letterhead + envelope (2026-12-22)
require __DIR__ . '/adpack.php';   // Ad Pack: 10-30 ad pictures from one product (2026-12-23)
require __DIR__ . '/rocket.php';   // Rocket Ads: 10-30 finished UGC and voiceover video ads (2026-12-28)
require __DIR__ . '/pass.php';     // Studio Pass (monthly) and referrals (2026-12-24)

/* A photo (data: URL) made smaller for services that refuse big inline pictures: OmniHuman could not "download" a
   700 KB face photo while a 640px one worked (service test 2026-12-22). Longest side $max px, JPEG. */
function st_small_photo(string $data, int $max = 768): string {
  if (!preg_match('#^data:image/[a-z]+;base64,(.+)$#s', $data, $mm) || !function_exists('imagecreatefromstring')) return $data;
  $im = @imagecreatefromstring((string)base64_decode($mm[1])); if (!$im) return $data;
  $w = imagesx($im); $h = imagesy($im); $k = min(1, $max / max($w, $h));
  $out = imagecreatetruecolor(max(1, (int)round($w * $k)), max(1, (int)round($h * $k)));
  imagefill($out, 0, 0, imagecolorallocate($out, 255, 255, 255));
  imagecopyresampled($out, $im, 0, 0, 0, 0, imagesx($out), imagesy($out), $w, $h);
  ob_start(); imagejpeg($out, null, 85); $jpg = (string)ob_get_clean(); imagedestroy($im); imagedestroy($out);
  return 'data:image/jpeg;base64,' . base64_encode($jpg);
}

/* ---------- files ---------- */
function st_dir(string $sub): string {
  $d = ST_DATA . '/' . $sub;
  if (!is_dir($d)) @mkdir($d, 0750, true);
  return $d;
}
/* Finished creations are plain files in studio/m/ (long random names). The host's bot check blocks PHP pages for
   requests without its cookie, and the iPad's video player sends none, so videos must not go through media.php. */
const ST_PUB = __DIR__ . '/m';
function st_pub_dir(): string {
  if (!is_dir(ST_PUB)) @mkdir(ST_PUB, 0755, true);
  return ST_PUB;
}
function st_read(string $path, $default = []) {
  if (!is_file($path)) return $default;
  $j = json_decode((string)file_get_contents($path), true);
  return is_array($j) ? $j : $default;
}
function st_write(string $path, array $data): bool {
  if (!is_dir(dirname($path))) @mkdir(dirname($path), 0750, true);
  $tmp = $path . '.' . bin2hex(random_bytes(4));
  if (@file_put_contents($tmp, json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE)) === false) return false;
  @chmod($tmp, 0600);
  if (!@rename($tmp, $path)) { @unlink($tmp); return false; }
  return true;
}
/** Run $fn while holding an exclusive lock named $name (one writer at a time). */
function st_locked(string $name, callable $fn) {
  $lk = fopen(st_dir('locks') . '/' . preg_replace('/[^a-z0-9_-]/i', '_', $name) . '.lock', 'c');
  flock($lk, LOCK_EX);
  try { return $fn(); } finally { flock($lk, LOCK_UN); fclose($lk); }
}
function st_id(int $bytes = 12): string { return rtrim(strtr(base64_encode(random_bytes($bytes)), '+/', 'AB'), '='); }
function st_log(string $what, array $ctx = []): void {
  @file_put_contents(st_dir('') . '/events.jsonl', json_encode(['t' => date('c'), 'e' => $what] + $ctx, JSON_UNESCAPED_SLASHES) . "\n", FILE_APPEND | LOCK_EX);
}

/* ---------- config (owner enters keys on the admin Settings page) ---------- */
const ST_DEFAULTS = [
  'stripe_key' => '', 'fal_key' => '', 'turnstile_site' => '', 'turnstile_secret' => '',
  'admin_emails' => [], 'signup_credits' => 10, 'free_try' => true, 'free_try_daily_cap' => 200,
  'open' => true, 'daily_spend_cap_cents' => 2000, 'spend_alert_cents' => 5000, 'user_daily_cap' => 20000, 'brevo_key' => '', 'r2_account' => '', 'r2_bucket' => '', 'r2_key' => '', 'r2_secret' => '', 'r2_public' => '', 'secret' => '',
  'fal_admin_key' => '', 'fal_low_usd' => 20,
];
function st_config(): array {
  if (isset($GLOBALS['st_cfg'])) return $GLOBALS['st_cfg'];
  $c = st_read(ST_DATA . '/config.json', []) + ST_DEFAULTS;
  // The owner can also save the Brevo key in studio-data/brevo-key.txt with cPanel's File Manager (2026-12-23).
  if ($c['brevo_key'] === '' && is_file(ST_DATA . '/brevo-key.txt')) $c['brevo_key'] = trim((string)file_get_contents(ST_DATA . '/brevo-key.txt'));
  if ($c['secret'] === '') { $c['secret'] = bin2hex(random_bytes(32)); st_write(ST_DATA . '/config.json', $c); }
  return $GLOBALS['st_cfg'] = $c;
}
function st_save_config(array $c): bool { unset($GLOBALS['st_cfg']); return st_write(ST_DATA . '/config.json', $c); }
/** 'live', 'test' or '' (no Stripe key yet). */
function st_stripe_mode(): string {
  $k = st_config()['stripe_key'];
  return $k === '' ? '' : (str_contains($k, '_live_') ? 'live' : 'test');
}
/** True when no AI key is saved: creations use sample results so the whole flow can be tried. */
function st_demo(): bool { return st_config()['fal_key'] === ''; }

/* ---------- output ---------- */
function st_json(array $out, int $code = 200): never {
  http_response_code($code);
  header('Content-Type: application/json; charset=utf-8');
  header('Cache-Control: no-store');
  echo json_encode($out, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE);
  exit;
}
function st_same_origin(): bool {
  $o = (string)($_SERVER['HTTP_ORIGIN'] ?? '');
  if ($o === '') return true;   // same-origin GETs and some browsers' POSTs send none
  $host = (string)($_SERVER['HTTP_HOST'] ?? '');
  $u = parse_url($o);
  return ($u['host'] ?? '') . (isset($u['port']) ? ':' . $u['port'] : '') === $host;
}
// The site is not behind Cloudflare or any proxy (DNS points straight at the web host), so CF-Connecting-IP / X-Forwarded-For
// are set by the visitor and must never be trusted: they let anyone dodge every per-IP limit (security review 2026-12-25).
function st_ip(): string { return (string)($_SERVER['REMOTE_ADDR'] ?? '?'); }
/** The visitor's network for once-per-person checks: the whole /64 for IPv6 (one home gets millions of addresses), the address for IPv4. */
function st_net(): string {
  $ip = st_ip();
  if (str_contains($ip, ':') && ($b = @inet_pton($ip)) !== false && strlen($b) === 16) return 'v6:' . bin2hex(substr($b, 0, 8));
  return $ip;
}

/* ---------- rate limits ---------- */
/** Security log (rule 26 / sec-watch.php): does nothing when the shared logger is not on this machine (local tests). */
function st_sec(string $kind, string $detail = '', string $level = 'info'): void {
  static $on = null; if ($on === null) $on = is_file('/home1/thrypjmy/security/sec_event.php') && (require_once '/home1/thrypjmy/security/sec_event.php') !== false;
  if ($on && function_exists('sec_event')) sec_event('spark', $kind, $detail, $level);
}
function st_rate_ok(string $key, int $max, int $window = 900): bool {
  return st_locked('rate', function () use ($key, $max, $window) {
    $f = st_dir('rate') . '/' . hash('sha256', $key) . '.json';
    $hits = array_values(array_filter(st_read($f, []), fn($t) => $t > time() - $window));
    if (count($hits) >= $max) { if (count($hits) === $max) st_sec('rate_limited', explode(':', $key)[0]); return false; }
    $hits[] = time();
    st_write($f, $hits);
    return true;
  });
}

/* ---------- mail ---------- */
function st_mail(string $to, string $subject, string $text, string $html = ''): bool {
  $headers = ['From: ' . ST_BRAND . ' <' . ST_FROM . '>', 'MIME-Version: 1.0'];
  $body = $text;
  if ($html === '') { $headers[] = 'Content-Type: text/plain; charset=UTF-8'; }
  else {
    $b = 'ss' . bin2hex(random_bytes(8)); $headers[] = "Content-Type: multipart/alternative; boundary=\"$b\"";
    $body = "--$b\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n" . chunk_split(base64_encode($text)) .
      "--$b\r\nContent-Type: text/html; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n" . chunk_split(base64_encode($html)) . "--$b--\r\n";
  }
  if ($f = getenv('STUDIO_MAIL_FILE')) return (bool)file_put_contents($f, "To: $to\nSubject: $subject\n\n$text\n-----\n", FILE_APPEND);
  // With a Brevo key saved, mail goes through Brevo: AOL and Yahoo quietly drop mail sent straight from shared hosts (2026-12-23).
  if (is_file(ST_DATA . '/brevo-on') && ($k = st_config()['brevo_key']) !== '') {   // brevo-on is made once Brevo really delivers (2026-12-23)
    $ch = curl_init('https://api.brevo.com/v3/smtp/email');
    curl_setopt_array($ch, [CURLOPT_POST => true, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 15,
      CURLOPT_HTTPHEADER => ['api-key: ' . $k, 'Content-Type: application/json', 'Accept: application/json'],
      CURLOPT_POSTFIELDS => json_encode(['sender' => ['name' => ST_BRAND, 'email' => ST_FROM], 'to' => [['email' => $to]], 'subject' => $subject,
        'textContent' => $text] + ($html !== '' ? ['htmlContent' => $html] : []))]);
    $r = curl_exec($ch); $code = (int)curl_getinfo($ch, CURLINFO_RESPONSE_CODE); curl_close($ch);
    if ($code >= 200 && $code < 300) return true;
    st_log('brevo send failed', ['code' => $code, 'why' => substr((string)$r, 0, 200)]);   // then fall back to the host's own mail
  }
  return @mail($to, '=?UTF-8?B?' . base64_encode($subject) . '?=', $body, implode("\r\n", $headers), '-f' . ST_FROM);
}

/* ---------- sign-in: 6-digit code by email ---------- */
/* Directory reviewers (Claude, ChatGPT) sign in with one test email and a fixed code: studio-data/review.json
   {"email": "...", "hash": password_hash(code)}. Delete that file to switch it off. */
function st_reviewer(string $email): ?array {
  $r = st_read(ST_DATA . '/review.json', []);
  return ($r && !empty($r['email']) && strtolower($email) === strtolower($r['email'])) ? $r : null;
}
function st_send_code(string $email): bool {
  if (st_reviewer($email)) return true;   // fixed code; nothing to email
  $code = (string)random_int(100000, 999999);
  st_write(st_dir('codes') . '/' . hash('sha256', $email) . '.json',
    ['hash' => password_hash($code, PASSWORD_DEFAULT), 'until' => time() + 900, 'tries' => 0]);
  $t = "Your Spark Studios sign-in code is $code\n\nIt works for 15 minutes. If you didn't ask for it, you can ignore this email.";
  $h = '<div style="font-family:Arial,sans-serif;font-size:16px;color:#0F172A"><p>Your Spark Studios sign-in code is</p>'
     . '<p style="font-size:32px;font-weight:700;letter-spacing:6px">' . $code . '</p><p style="color:#64748B">It works for 15 minutes. '
     . 'If you didn\'t ask for it, you can ignore this email.</p></div>';
  return st_mail($email, "$code is your Spark Studios code", $t, $h);
}
/** True if $code is right for $email (5 tries, then the code is spent). */
function st_check_code(string $email, string $code): bool {
  if ($r = st_reviewer($email)) {   // fixed directory-reviewer code: lock for a day after 10 wrong guesses (review 2026-12-25)
    $lf = st_dir('codes') . '/reviewer-fails.json'; $x = st_read($lf, ['n' => 0, 't' => 0]);
    if ($x['t'] < time() - 86400) $x = ['n' => 0, 't' => time()];
    if ($x['n'] >= 10) { st_log('reviewer login locked', ['ip' => st_ip()]); return false; }
    if (password_verify(preg_replace('/\D/', '', $code), (string)$r['hash'])) return true;
    $x['n']++; st_write($lf, $x); return false;
  }
  $f = st_dir('codes') . '/' . hash('sha256', $email) . '.json';
  $c = st_read($f, []);
  if (!$c || $c['until'] < time() || $c['tries'] >= 5) return false;
  if (!password_verify(preg_replace('/\D/', '', $code), $c['hash'])) { $c['tries']++; st_write($f, $c); return false; }
  @unlink($f);
  return true;
}
function st_session_start(): void {
  if (session_status() === PHP_SESSION_ACTIVE) return;
  session_save_path(st_dir('sessions'));
  session_name('spark');
  session_set_cookie_params(['lifetime' => 60 * 86400, 'path' => ST_OWN_DOMAIN ? '/' : '/studio', 'secure' => !empty($_SERVER['HTTPS']) || getenv('STUDIO_HOME') === false, 'httponly' => true, 'samesite' => 'Lax']);
  ini_set('session.gc_maxlifetime', (string)(60 * 86400));
  @session_start();
}
function st_uid(): string {
  st_session_start();
  if (empty($_SESSION['uid'])) st_remember_restore();
  return (string)($_SESSION['uid'] ?? '');
}
/* Remember this device: a sign-in also gets a one-year device key (cookie spark_rem; only its hash is kept, in remember/).
   When the normal sign-in is gone (its file cleaned up, or the session ended), the key signs the person back in
   and its year starts again. Signing out deletes it. */
const ST_REMEMBER_DAYS = 365;
function st_remember_file(string $tok): string { return st_dir('remember') . '/' . hash('sha256', $tok) . '.json'; }
function st_remember_cookie(string $tok, int $exp): void {
  setcookie('spark_rem', $tok, ['expires' => $exp, 'path' => ST_OWN_DOMAIN ? '/' : '/studio',
    'secure' => !empty($_SERVER['HTTPS']) || getenv('STUDIO_HOME') === false, 'httponly' => true, 'samesite' => 'Lax']);
}
function st_remember_set(string $uid): void {
  $tok = bin2hex(random_bytes(32)); $exp = time() + ST_REMEMBER_DAYS * 86400;
  st_write(st_remember_file($tok), ['uid' => $uid, 'exp' => $exp, 'since' => date('c')]);
  st_remember_cookie($tok, $exp);
}
function st_remember_restore(): void {
  $tok = (string)($_COOKIE['spark_rem'] ?? '');
  if (!preg_match('/^[a-f0-9]{64}$/', $tok)) return;
  $f = st_remember_file($tok); $r = st_read($f, []);
  if (empty($r['uid']) || (int)($r['exp'] ?? 0) < time() || !st_user((string)$r['uid'])) { @unlink($f); return; }
  session_regenerate_id(true);
  $_SESSION['uid'] = (string)$r['uid'];
  $exp = time() + ST_REMEMBER_DAYS * 86400; $r['exp'] = $exp;
  st_write($f, $r); st_remember_cookie($tok, $exp);
}
function st_remember_clear(): void {
  $tok = (string)($_COOKIE['spark_rem'] ?? '');
  if (preg_match('/^[a-f0-9]{64}$/', $tok)) @unlink(st_remember_file($tok));
  st_remember_cookie('', time() - 3600);
}
function st_is_admin(): bool { st_session_start(); return !empty($_SESSION['admin']); }

/* ---------- accounts ---------- */
function st_user_file(string $uid): string { return st_dir('users') . '/' . preg_replace('/[^A-Za-z0-9]/', '', $uid) . '.json'; }
function st_user(string $uid): array { return $uid === '' ? [] : st_read(st_user_file($uid), []); }
function st_save_user(array $u): bool { return st_write(st_user_file($u['id']), $u); }
function st_email_index(): array { return st_read(ST_DATA . '/emails.json', []); }
/** The account for $email, made on first sign-in (with the sign-up gift, once per network address a month). */
function st_user_for_email(string $email, string $ad = '', string $ref = ''): array {
  $email = strtolower($email); $ad = substr(preg_replace('/[^a-z0-9-]/', '', strtolower($ad)), 0, 40);   // the ad that brought them (2026-12-22)
  return st_locked('credits', function () use ($email, $ad, $ref) {
    $idx = st_email_index();
    if (isset($idx[$email]) && ($u = st_user($idx[$email]))) return $u;
    $u = ['id' => st_id(9), 'email' => $email, 'credits' => 0, 'created' => date('c'), 'ip' => st_ip(), 'net' => st_net(), 'jobs' => [], 'checkouts' => []];
    if ($ad !== '') $u['ad'] = $ad;
    // Family accounts the owner named pay only what the AI service charges (list kept on the server: studio-data/at-cost.json).
    if (in_array($email, array_map('strtolower', (array)st_read(ST_DATA . '/at-cost.json', [])), true)) $u['at_cost'] = true;
    $idx[$email] = $u['id'];
    st_write(ST_DATA . '/emails.json', $idx);
    $gift = (int)st_config()['signup_credits'];
    $u['gift_skipped'] = false;
    if ($gift > 0) {
      $seen = st_read(ST_DATA . '/gift-ips.json', []);
      $ipk = hash('sha256', st_net());   // IPv6: whole /64 (security review 2026-12-31)
      $gone = st_read(ST_DATA . '/deleted-emails.json', []);   // no second gift after deleting an account
      if (($seen[$ipk] ?? 0) > time() - 30 * 86400 || isset($gone[hash('sha256', $email)])) $u['gift_skipped'] = true;
      else { $seen[$ipk] = time(); st_write(ST_DATA . '/gift-ips.json', $seen); $u['credits'] = $gift; st_ledger($u, $gift, 'sign-up gift', 'signup'); }
    }
    // Credits the owner set aside for a family member, added once when their account is made (studio-data/family-credits.json).
    $fam = (int)(array_change_key_case((array)st_read(ST_DATA . '/family-credits.json', []))[$email] ?? 0);
    if ($fam > 0) { $u['credits'] += $fam; st_ledger($u, $fam, 'family credits from the owner', 'family'); }
    if ($ref !== '') st_ref_join($u, $ref);   // came through a friend's share link
    st_save_user($u);
    return $u;
  });
}
/** What to say when a charge was refused: the daily limit, or not enough credits. */
function st_need_msg(int $n): string {
  if (!empty($GLOBALS['st_cap_hit'])) return 'This account reached its daily spending limit. Please try again tomorrow, or contact us to raise it.';
  return "You need $n credits for this. Top up to keep going.";
}
// Auto-refill rules (Joseph, 2026-12-24): the owner's account goes back up to 10,000 credits whenever it drops below 2,000;
// his wife's account goes back up to 1,000 whenever it drops below 250. An account's 'auto_refill' is true (the owner's rule)
// or ['at' => N, 'to' => N]. No card is charged: these at-cost accounts' real cost is paid from the AI service balance.
const ST_REFILL_OWNER = ['at' => 2000, 'to' => 10000];
function st_refill_rule(array $u): ?array {
  $r = $u['auto_refill'] ?? null;
  if ($r === true) return ST_REFILL_OWNER;
  if (is_array($r) && (int)($r['at'] ?? 0) > 0 && (int)($r['to'] ?? 0) > (int)$r['at']) return ['at' => (int)$r['at'], 'to' => (int)$r['to']];
  return null;
}
function st_ledger(array $u, int $delta, string $why, string $ref): void {
  @file_put_contents(ST_DATA . '/ledger.jsonl', json_encode(['t' => date('c'), 'uid' => $u['id'], 'email' => $u['email'], 'delta' => $delta,
    'balance' => $u['credits'], 'why' => $why, 'ref' => $ref], JSON_UNESCAPED_SLASHES) . "\n", FILE_APPEND | LOCK_EX);
}
/** Change a balance under the credits lock. Returns the new user, or [] if it would go below zero.
 *  $ref makes it happen once: the same ref (a Stripe checkout, a job refund) is never applied twice. */
function st_credit(string $uid, int $delta, string $why, string $ref): array {
  return st_locked('credits', function () use ($uid, $delta, $why, $ref) {
    $u = st_user($uid);
    if (!$u || !empty($u['deleted'])) return [];   // a deleted account no longer has its refs: never credit it again
    $done = $u['refs'] ?? [];
    if (in_array($ref, $done, true)) return $u;
    // Family at-cost accounts refill themselves (see st_refill_rule): after this spend, a balance below the
    // rule's floor is topped back up to the rule's level.
    if ($delta < 0 && st_at_cost($u) && ($rule = st_refill_rule($u)) && $u['credits'] + $delta < $rule['at']) {
      $add = $rule['to'] - ($u['credits'] + $delta);
      $u['credits'] += $add;
      st_ledger($u, $add, 'family auto-refill to ' . $rule['to'] . ' (no charge)', 'refill');
    }
    if ($u['credits'] + $delta < 0) return [];
    // Daily spending cap per account (Joseph's safety list, 2026-12-23): stops a stolen account or a runaway
    // AI app from emptying a balance in one day. Refunds do not count against it.
    $day = date('Y-m-d'); $cap = (int)(st_config()['user_daily_cap'] ?? 20000);
    if ($delta < 0 && $cap > 0 && !st_at_cost($u) && preg_match('/^(job|pic):/', $ref)) {   // creations only, not refunds taken back
      $spent = (int)(($u['spent_day'] ?? '') === $day ? ($u['spent'] ?? 0) : 0);
      if ($spent - $delta > $cap) {
        $GLOBALS['st_cap_hit'] = true;
        if (empty($u['cap_mail']) || $u['cap_mail'] !== $day) {
          $u['cap_mail'] = $day; st_save_user($u);
          st_log('account daily cap', ['uid' => $u['id']]);
          foreach ((array)st_config()['admin_emails'] as $to) st_mail($to, 'Spark Studios: an account hit its daily limit',
            "An account reached its daily spending limit of " . number_format($cap) . " credits and was stopped for the rest of today.\n\n"
            . "Account: " . $u['email'] . "\nIf this is a real customer, you can raise the limit in the studio admin (Settings).");
        }
        return [];
      }
      $u['spent_day'] = $day; $u['spent'] = $spent - $delta;
    } elseif ($delta > 0 && str_starts_with($ref, 'refund:') && ($u['spent_day'] ?? '') === $day) {
      $u['spent'] = max(0, (int)($u['spent'] ?? 0) - $delta);
    }
    $u['credits'] += $delta;
    $done[] = $ref;
    // Payment refs are kept forever, so a payment is never applied twice; only the other refs are trimmed (security fix 2026-12-26).
    $pay = array_values(array_filter($done, fn($r) => str_starts_with((string)$r, 'stripe')));
    $u['refs'] = array_merge($pay, array_slice(array_values(array_diff($done, $pay)), -500));
    st_save_user($u);
    st_ledger($u, $delta, $why, $ref);
    return $u;
  });
}

/* ---------- Stripe ---------- */
function st_stripe(string $method, string $path, array $params = []): array {
  $key = st_config()['stripe_key'];
  if ($key === '') return ['error' => ['message' => 'Payments are not set up yet.']];
  $base = getenv('STUDIO_STRIPE_BASE') ?: 'https://api.stripe.com';
  $ch = curl_init($base . $path . ($method === 'GET' && $params ? '?' . http_build_query($params) : ''));
  curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 30, CURLOPT_CUSTOMREQUEST => $method,
    CURLOPT_HTTPHEADER => ['Authorization: Bearer ' . $key, 'Stripe-Version: 2025-03-31.basil']]);
  if ($method !== 'GET') curl_setopt($ch, CURLOPT_POSTFIELDS, http_build_query($params));
  $r = curl_exec($ch);
  curl_close($ch);
  $j = json_decode((string)$r, true);
  return is_array($j) ? $j : ['error' => ['message' => 'Stripe did not answer.']];
}
/** Add the credits for a paid checkout, once. True if this checkout is (now) credited. */
function st_settle_checkout(string $sid, string $uid = ''): bool {
  if (!preg_match('/^cs_[A-Za-z0-9_]+$/', $sid)) return false;
  $s = st_stripe('GET', '/v1/checkout/sessions/' . $sid);
  $why = function (string $r) use ($sid, $s) {
    st_log('settle skipped', ['sid' => substr($sid, 0, 24), 'reason' => $r, 'status' => $s['payment_status'] ?? ($s['error']['message'] ?? '?'),
      'subtotal' => $s['amount_subtotal'] ?? null, 'total' => $s['amount_total'] ?? null]);
    return false;
  };
  if (($s['payment_status'] ?? '') !== 'paid') {
    if (($s['status'] ?? '') === 'open') return false;
    // Expired, or unknown to this Stripe key (an old test checkout): stop asking about it on every page load (2026-12-23).
    if ($uid !== '' && (($s['status'] ?? '') === 'expired' || !empty($s['error']))) st_locked('credits', function () use ($uid, $sid) {
      $u = st_user($uid); if (!$u) return;
      $u['checkouts'] = array_values(array_filter($u['checkouts'] ?? [], fn($c) => $c['id'] !== $sid)); st_save_user($u);
    });
    return $why('not paid');
  }
  if (($s['mode'] ?? '') === 'subscription') return st_pass_settle_session($s, $sid);   // a Studio Pass
  $uid = (string)($s['metadata']['uid'] ?? ''); $pack = ST_PACKS[$s['metadata']['pack'] ?? ''] ?? null;
  if ($uid === '' || !$pack) return $why('no metadata');
  // Stripe Managed Payments adds sales tax on top, so check the pre-tax amount.
  if ((int)($s['amount_subtotal'] ?? $s['amount_total'] ?? 0) !== $pack['cents']) return $why('amount mismatch');
  $u = st_credit($uid, $pack['credits'], 'top-up ' . $pack['label'] . ' (' . ($s['livemode'] ? 'live' : 'test') . ')', 'stripe:' . $sid);
  if (!$u) return false;
  st_locked('credits', function () use ($uid, $sid) {
    $u = st_user($uid);
    $u['checkouts'] = array_values(array_filter($u['checkouts'] ?? [], fn($c) => $c['id'] !== $sid));
    st_save_user($u);
  });
  $pi = is_array($s['payment_intent'] ?? null) ? (string)$s['payment_intent']['id'] : (string)($s['payment_intent'] ?? '');
  st_ref_paid($uid, (int)$pack['cents'], $pi);   // remembers the card; rewards an inviter on a first payment of $10+
  return true;
}

/* ---------- Turnstile (human check), only when keys are saved ---------- */
function st_human_ok(string $token): bool {
  $secret = st_config()['turnstile_secret'];
  if ($secret === '') return true;
  $ch = curl_init('https://challenges.cloudflare.com/turnstile/v0/siteverify');
  curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 15, CURLOPT_POST => true,
    CURLOPT_POSTFIELDS => http_build_query(['secret' => $secret, 'response' => $token, 'remoteip' => st_ip()])]);
  $raw = curl_exec($ch); $err = curl_error($ch);
  curl_close($ch);
  $j = json_decode((string)$raw, true);
  if (empty($j['success'])) st_log('human check failed', ['codes' => $j['error-codes'] ?? [], 'net' => $err, 'host' => $j['hostname'] ?? '']);
  return !empty($j['success']);
}

/* ---------- creations ---------- */
/** The last seconds of a finished clip, saved where the AI service can fetch them: [public link, seconds] or an error. */
function st_ext_make(array $prev): array|string {
  st_has((string)($prev['file'] ?? '')); $src = ST_PUB . '/' . basename((string)($prev['file'] ?? ''));
  $dur = $prev && is_file($src) ? st_ep_probe($src)['dur'] : 0;
  if ($dur < 1.9) return 'That clip is too short to continue from. Turn off "Continue from the video itself".';
  $tail = min(ST_EXT_TAIL, $dur);
  $name = 'ext_' . st_id(16) . '.mp4';
  try {
    st_ep_sh(escapeshellarg(st_ffmpeg()) . ' -y -v error -ss ' . sprintf('%.2f', $dur - $tail) . ' -i ' . escapeshellarg($src)
      . ' -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart ' . escapeshellarg(ST_PUB . "/$name"));
  } catch (Throwable $e) { st_log('extension tail failed', ['error' => $e->getMessage()]); return 'Could not read that clip. Please try again.'; }
  return [ST_SITE . "/m/$name", $tail];
}
/** A finished extension: keep only the new part if the old clip's seconds came back too, and remove the uploaded tail. */
function st_ext_done(array $j): void {
  $f = ST_PUB . '/' . $j['file']; $secs = (float)($j['secs'] ?? 0);
  try {
    $d = st_ep_probe($f)['dur'];
    if ($secs > 0 && $d > $secs + 1.5) {
      st_ep_sh(escapeshellarg(st_ffmpeg()) . ' -y -v error -ss ' . sprintf('%.2f', $d - $secs) . ' -i ' . escapeshellarg($f)
        . ' -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart -f mp4 ' . escapeshellarg("$f.part"));
      rename("$f.part", $f);
    }
  } catch (Throwable $e) { st_log('extension trim failed', ['job' => $j['id'], 'error' => $e->getMessage()]); }
  @unlink(ST_PUB . '/' . basename((string)$j['ext_url']));
}
/* Words check for talking scenes: a speech-to-text pass (Wizper, a fraction of a cent, paid by the studio) on the finished
   clip, compared with the lines written in quotes. Catches a clip that says a picture label or skips a line. */
const ST_SPEECH_FAL = 'fal-ai/wizper';
function st_speech_lines(string $prompt): array {
  preg_match_all('/"([^"]{2,300})"|\x{201C}([^\x{201D}]{2,300})\x{201D}/u', $prompt, $m, PREG_SET_ORDER);
  return array_values(array_filter(array_map(fn($x) => trim(($x[1] ?? '') !== '' ? $x[1] : ($x[2] ?? '')), $m)));
}
function st_speech_start(array $j, string $url): array {
  $m = st_model($j['tool'], $j['model']);
  if (($m['in'] ?? '') !== 'seedref' || !st_speech_lines($j['prompt']) || $url === '') return $j;
  $r = st_fal('POST', st_queue_url(ST_SPEECH_FAL, $j['id'] . '-check'), ['audio_url' => $url, 'task' => 'transcribe', 'language' => 'en', 'chunk_level' => 'segment']);
  if ($r['code'] >= 300 || empty($r['body']['status_url'])) return $j;
  $j['status'] = 'running'; $j['stage'] = 'check'; $j['check_started'] = time(); $j['checked'] = time();
  $j['fal'] = ['status' => $r['body']['status_url'], 'response' => $r['body']['response_url'], 'request' => (string)($r['body']['request_id'] ?? '')];
  return $j;
}
function st_speech_check(string $prompt, string $heard): array {
  $words = fn($t) => array_values(array_filter(preg_split('/[^\p{L}\p{N}]+/u', mb_strtolower(str_replace(['’', "'"], '', $t)))));
  $hw = $words($heard); $got = array_count_values($hw); $lines = [];
  for ($i = 1; $i < count($hw); $i++) $got[$hw[$i - 1] . $hw[$i]] = ($got[$hw[$i - 1] . $hw[$i]] ?? 0) + 1;   // a name heard as two words (Sweet Pooh)
  foreach (st_speech_lines($prompt) as $l) {
    $w = $words($l); $hit = 0; $left = $got;
    foreach ($w as $x) if (!empty($left[$x])) { $hit++; $left[$x]--; }
    $lines[] = ['said' => mb_substr($l, 0, 200), 'ok' => !$w || $hit / count($w) >= 0.75];
  }
  $label = (bool)preg_match('/\b(at\s+)?image\s*\d|@\s*image|\baudio\s*\d/iu', $heard);
  return ['heard' => mb_substr(trim($heard), 0, 600), 'lines' => $lines, 'label' => $label, 'ok' => !$label && !in_array(false, array_column($lines, 'ok'), true)];
}
function st_job_file(string $id): string { return st_dir('jobs') . '/' . preg_replace('/[^A-Za-z0-9]/', '', $id) . '.json'; }
function st_job(string $id): array { return st_read(st_job_file($id), []); }
function st_save_job(array $j): bool { return st_write(st_job_file($j['id']), $j); }
/** Money sent to the AI service today (estimated wholesale), for the daily safety limit. */
function st_spent_today(): int { return (int)(st_read(ST_DATA . '/spend.json', [])[date('Y-m-d')] ?? 0); }
function st_add_spend(int $cents): void {
  st_locked('spend', function () use ($cents) {
    $s = st_read(ST_DATA . '/spend.json', []);
    $d = date('Y-m-d'); $before = (int)($s[$d] ?? 0); $s[$d] = $before + $cents;
    st_write(ST_DATA . '/spend.json', array_slice($s, -90, null, true));
    // An email each time today's AI cost passes another step of the alert amount: $50, $100, $150, $200
    // (Joseph, 2026-12-23: limit $200, alert at $50, "send multiple always so I don't miss it").
    $c = st_config(); $at = (int)($c['spend_alert_cents'] ?? 0);
    if ($at > 0 && intdiv($s[$d], $at) > intdiv($before, $at)) {
      $step = intdiv($s[$d], $at) * $at; $hit = (int)$c['daily_spend_cap_cents'] > 0 && $s[$d] >= (int)$c['daily_spend_cap_cents'];
      st_log('spend alert', ['spent' => $s[$d]]);
      foreach ((array)$c['admin_emails'] as $to) st_mail($to, 'Spark Studios: AI cost today passed $' . number_format($step / 100) . ($hit ? ' (limit reached)' : ''),
        'The studio has spent $' . number_format($s[$d] / 100, 2) . ' on AI today. You get this email at every $' . number_format($at / 100) . ".

"
        . 'Creations stop for everyone if it reaches today\'s limit of $' . number_format((int)$c['daily_spend_cap_cents'] / 100) . ".
"
        . "Customers pay for their credits first, so a busy day is good news. If it looks wrong, check the studio admin.");
    }
  });
}
function st_fal(string $method, string $url, ?array $body = null): array {
  $ch = curl_init($url);
  curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 60, CURLOPT_CUSTOMREQUEST => $method,
    CURLOPT_HTTPHEADER => ['Authorization: Key ' . st_config()['fal_key'], 'Content-Type: application/json']]);
  if ($body !== null) curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($body, JSON_UNESCAPED_SLASHES));
  $r = curl_exec($ch);
  $code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE);
  curl_close($ch);
  $j = json_decode((string)$r, true);
  return ['code' => $code, 'body' => is_array($j) ? $j : ['raw' => mb_substr((string)$r, 0, 300)]];
}
/** fal.ai account balance in dollars, read with the separate ADMIN-scope key (the normal key cannot see billing).
 *  Cached in fal-balance.json (also read by the App Planet admin tab); checked again after $maxAge seconds.
 *  Emails the owners once a day while the balance is below the "low" setting. */
function st_fal_balance(int $maxAge = 900): array {
  $f = ST_DATA . '/fal-balance.json';
  $b = st_read($f, []);
  $k = (string)st_config()['fal_admin_key'];
  if ($k === '') return ['usd' => null, 't' => 0, 'err' => 'no admin key'];
  if (!empty($b['t']) && time() - (int)$b['t'] < $maxAge) return $b;
  $ch = curl_init('https://api.fal.ai/v1/account/billing?expand=credits');
  curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 8, CURLOPT_HTTPHEADER => ['Authorization: Key ' . $k]]);
  $r = json_decode((string)curl_exec($ch), true); $code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
  $usd = $r['credits']['current_balance'] ?? null;
  $b = ['usd' => is_numeric($usd) ? round((float)$usd, 2) : null, 't' => time(),
        'err' => is_numeric($usd) ? '' : ('fal.ai said ' . $code . ': ' . mb_substr((string)($r['error']['message'] ?? $r['detail'] ?? ''), 0, 120)),
        'alert_t' => (int)($b['alert_t'] ?? 0), 'low' => (float)st_config()['fal_low_usd']];
  if ($b['usd'] !== null && $b['usd'] < $b['low'] && time() - $b['alert_t'] > 86400) {
    $b['alert_t'] = time();
    $msg = 'Your fal.ai balance is $' . number_format($b['usd'], 2) . ', below your $' . number_format($b['low'], 2) . " alert level.\n\n"
      . "Studio creations stop working if it runs out. Add credits at fal.ai/dashboard/usage-billing/credits\n\nSpark Studios";
    foreach ((array)st_config()['admin_emails'] as $to) st_mail($to, 'Spark Studios: fal.ai balance is low ($' . number_format($b['usd'], 2) . ')', $msg);
    st_log('fal balance low', ['usd' => $b['usd']]);
  }
  st_write($f, $b);
  return $b;
}
/** The AI service's queue address for a model, asking it to call hook.php the moment the job is finished
 *  (so results are saved in the background, without waiting for someone to check). 2026-12-20. */
function st_hook_key(string $id): string { return substr(hash_hmac('sha256', $id, st_config()['fal_key'] . 'hook'), 0, 20); }
function st_queue_url(string $model, string $id): string {
  if (str_starts_with(ST_SITE, 'http://')) return 'https://queue.fal.run/' . $model;   // local tests: the service can't reach us
  return 'https://queue.fal.run/' . $model . '?fal_webhook=' . rawurlencode(ST_SITE . '/hook?job=' . $id . '&k=' . st_hook_key($id));
}
/** Send a job to the AI service (or the sample maker in demo mode). Updates and returns the job. */
function st_submit(array $j): array {
  if ($j['demo']) { $j['status'] = 'running'; $j['ready_at'] = time() + ($j['kind'] === 'video' ? 8 : 4); return $j; }
  $m = st_model($j['tool'], $j['model']);
  if (in_array($m['in'] ?? '', ['avatar', 'lipsync', 'lipsync_k'], true) && empty($j['audio'])) {
    // Talking avatar step 1 of 2: the voice (step 2, the video, starts in st_advance).
    $r = st_fal('POST', st_queue_url(ST_TTS_FAL, $j['id']), st_tts_input($j));
    if ($r['code'] >= 300 || empty($r['body']['status_url'])) {
      $j['status'] = 'failed'; $j['error'] = 'Voice not taken (' . $r['code'] . '): ' . st_err_text($r['body']);
      return $j;
    }
    $j['status'] = 'running'; $j['stage'] = 'voice';
    $j['fal'] = ['status' => $r['body']['status_url'], 'response' => $r['body']['response_url'], 'request' => (string)($r['body']['request_id'] ?? '')];
    return $j;
  }
  if ($j['kind'] === 'video' && !empty($j['chars']) && ($j['photo'] ?? '') === '' && empty($j['frame']) && (empty($m['noframe']) || !empty($j['check']))) {
    // Step 1 of 2: the opening picture with the characters in it (step 2, the video, starts in st_advance).
    $j['frame_model'] = $m['frame'] ?? '';
    $r = st_fal('POST', st_queue_url($j['frame_model'] === 'gpt' ? ST_FRAME_GPT : ST_FRAME_FAL, $j['id']), st_frame_input($j));
    if ($r['code'] >= 300 || empty($r['body']['status_url'])) {
      $j['status'] = 'failed'; $j['error'] = 'Opening picture not taken (' . $r['code'] . '): ' . st_err_text($r['body']);
      return $j;
    }
    st_add_spend(!empty($j['check']) ? ST_CHECK_COST : ST_FRAME_COST);
    $j['status'] = 'running'; $j['stage'] = 'frame';
    $j['fal'] = ['status' => $r['body']['status_url'], 'response' => $r['body']['response_url'], 'request' => (string)($r['body']['request_id'] ?? '')];
    return $j;
  }
  $input = st_model_input($m, $j);
  $r = st_fal('POST', st_queue_url($m['fal'], $j['id']), $input);
  if ($r['code'] >= 300 || empty($r['body']['status_url'])) {
    $j['status'] = 'failed'; $j['error'] = 'The AI service would not take it (' . $r['code'] . '): ' . st_err_text($r['body']);
    return $j;
  }
  st_add_spend((int)($j['wholesale'] ?? $m['cost']));
  st_fal_balance();   // keeps the balance fresh and sends the low-balance email
  $j['status'] = 'running';
  $j['fal'] = ['status' => $r['body']['status_url'], 'response' => $r['body']['response_url'], 'request' => (string)($r['body']['request_id'] ?? '')];
  return $j;
}
function st_err_text(array $b): string {
  $d = $b['detail'] ?? $b['error'] ?? $b['message'] ?? $b['raw'] ?? '';
  if (is_array($d)) $d = json_encode($d, JSON_UNESCAPED_SLASHES);
  return mb_substr((string)$d, 0, 300);
}
/** Check a running job once; save the result when it is done; refund when it fails. Returns the job. */
function st_advance(string $id): array {
  return st_locked('job-' . $id, function () use ($id) {
    $j = st_job($id);
    if (!$j || $j['status'] !== 'running') return $j;
    if (($j['tool'] ?? '') === 'book') {
      $j = st_book_step($j);   // book.php: plan, pictures, files
      if ($j['status'] === 'running' || $j['status'] === 'review') { st_save_job($j); return $j; }   // 'review': the story waits for the person
    }
    elseif (($j['tool'] ?? '') === 'episode') {
      $j = st_ep_poll($j);   // episode.php: the build runs on our server in the background
      if ($j['status'] === 'running') { st_save_job($j); return $j; }
    }
    elseif (($j['tool'] ?? '') === 'rocket') {
      $j = st_rk_step($j);   // rocket.php: its parts run as hidden jobs, then the ad is put together on our server
      if ($j['status'] === 'running') { st_save_job($j); return $j; }
    }
    elseif (($j['tool'] ?? '') === 'upload') {
      $j = st_up_poll($j);   // episode.php: the person's own video or song being converted
      if ($j['status'] === 'running') { st_save_job($j); return $j; }
    }
    elseif (($j['stage'] ?? '') === 'check' && time() - (int)($j['check_started'] ?? 0) > 5 * 60) { $j['status'] = 'done'; }   // the words check is extra: never hold the video back
    elseif (time() - max(strtotime($j['created']), (int)($j['restarted'] ?? 0)) > 30 * 60) { $j['status'] = 'failed'; $j['error'] = 'Took longer than 30 minutes.'; }
    elseif ($j['demo']) {
      if (time() < $j['ready_at']) return $j;
      if (!empty($j['check']) && empty($j['frame'])) {   // demo picture check: a sample picture waits for the OK
        $pic = $j['id'] . '_p' . (int)($j['pics'] ?? 0) . '.jpg';
        @copy(__DIR__ . '/img/character3d.jpg', st_pub_dir() . "/$pic");
        $j['frame'] = ST_SITE . '/m/' . $pic; $j['status'] = 'review'; $j['stage'] = 'picture'; st_save_job($j); return $j;
      }
      $src = __DIR__ . '/img/' . st_demo_sample($j);
      $ext = pathinfo($src, PATHINFO_EXTENSION);
      if (@copy($src, st_pub_dir() . "/{$j['id']}.$ext")) { $j['status'] = 'done'; $j['file'] = "{$j['id']}.$ext"; }
      else { $j['status'] = 'failed'; $j['error'] = 'Sample file missing.'; }
    } else {
      if (time() - (int)($j['checked'] ?? 0) < 2) return $j;
      $j['checked'] = time();
      $s = st_fal('GET', $j['fal']['status']);
      $state = (string)($s['body']['status'] ?? '');
      if (($j['stage'] ?? '') === 'check' && ($state === 'COMPLETED' || ($s['code'] >= 400 && $s['code'] !== 404) || in_array($state, ['FAILED', 'ERROR'], true))) {
        // The words check finished (or failed: then the video is simply done without it).
        if ($state === 'COMPLETED') { $r = st_fal('GET', $j['fal']['response']); if ($r['code'] < 300) $j['speech'] = st_speech_check($j['prompt'], (string)($r['body']['text'] ?? '')); }
        $j['status'] = 'done';
      }
      elseif ($s['code'] >= 400 && $s['code'] !== 404) { $j['status'] = 'failed'; $j['error'] = 'Status check failed (' . $s['code'] . '): ' . st_err_text($s['body']); }
      elseif ($state === 'COMPLETED') {
        $r = st_fal('GET', $j['fal']['response']);
        $url = (string)($r['body']['images'][0]['url'] ?? $r['body']['image']['url'] ?? $r['body']['video']['url'] ?? $r['body']['audio']['url'] ?? '');
        if ($r['code'] >= 300 || $url === '') { $j['status'] = 'failed'; $j['error'] = 'No result (' . $r['code'] . '): ' . st_err_text($r['body']); }
        elseif (($j['stage'] ?? '') === 'voice') {
          // The voice is ready: keep it, then make the talking video with it.
          $j['audio'] = $url; $j['stage'] = 'video'; $j['checked'] = 0;
          $j = st_submit($j);
          unset($j['photo']);   // sent: not kept any longer
          if ($j['status'] !== 'failed') { st_save_job($j); return $j; }
        }
        elseif (($j['stage'] ?? '') === 'frame') {
          if (!empty($j['check'])) {
            // Picture check: keep the opening picture and wait for the person's OK before the (costly) video.
            $pic = st_download($url, $j['id'] . '_p' . (int)($j['pics'] ?? 0), 'image');
            if ($pic === '') { $j['status'] = 'failed'; $j['error'] = 'Could not save the opening picture.'; }
            else { $j['frame'] = ST_SITE . '/m/' . $pic; $j['status'] = 'review'; $j['stage'] = 'picture'; st_save_job($j); return $j; }
          } else {
          // The opening picture is ready: keep it, then start the video from it.
          $j['frame'] = $url; $j['photo'] = $url; $j['stage'] = 'video'; $j['checked'] = 0;
          $j = st_submit($j);
          unset($j['photo'], $j['endpic']);
          if ($j['status'] !== 'failed') { st_save_job($j); return $j; }
          }
        }
        elseif ($file = st_download($url, $j['id'], $j['kind'])) { $j['status'] = 'done'; $j['file'] = $file; $j['src'] = $url; if (!empty($j['ext_url'])) st_ext_done($j); $j = st_speech_start($j, empty($j['ext_url']) ? $url : ST_SITE . '/m/' . $file); }
        else { $j['status'] = 'failed'; $j['error'] = 'Could not save the result.'; }
      } else { st_save_job($j); return $j; }
    }
    if ($j['status'] === 'running') { st_save_job($j); return $j; }   // the video is saved and its words check has started
    if ($j['status'] === 'failed' && empty($j['refunded']) && $j['cost'] > 0) {
      st_credit($j['uid'], $j['cost'], 'refund: ' . $j['tool'] . ' failed', 'refund:' . $j['id']);
      $j['refunded'] = true;
    }
    unset($j['photo'], $j['endpic']);   // a finished job never keeps an uploaded photo
    if (!empty($j['ext_url']) && $j['status'] === 'failed') @unlink(ST_PUB . '/' . basename((string)$j['ext_url']));
    $j['finished'] = date('c');
    st_save_job($j);
    st_log('job ' . $j['status'], ['job' => $j['id'], 'tool' => $j['tool'], 'model' => $j['model'], 'error' => $j['error'] ?? '']);
    if ($j['status'] === 'done') st_after_done($j);   // desk.php: talking videos go on the problem desk for the automatic check
    return $j;
  });
}
function st_download(string $url, string $id, string $kind): string {
  if (!preg_match('#^https://#', $url)) return '';
  $ext = $kind === 'video' ? 'mp4' : ($kind === 'audio' ? (preg_match('/\.wav(\?|$)/i', $url) ? 'wav' : 'mp3') : (preg_match('/\.(png|webp|jpe?g)(\?|$)/i', $url, $m) ? strtolower($m[1]) : 'png'));
  if ($ext === 'jpeg') $ext = 'jpg';
  $path = st_pub_dir() . "/$id.$ext";
  $fh = fopen($path, 'w');
  $ch = curl_init($url);
  curl_setopt_array($ch, [CURLOPT_FILE => $fh, CURLOPT_TIMEOUT => 120, CURLOPT_FOLLOWLOCATION => true, CURLOPT_MAXFILESIZE => 200 * 1024 * 1024]);
  $ok = curl_exec($ch) && curl_getinfo($ch, CURLINFO_HTTP_CODE) < 300;
  curl_close($ch); fclose($fh);
  if (!$ok || filesize($path) < 100) { @unlink($path); return ''; }
  if ($ext === 'mp4') st_level_sound($path);
  return "$id.$ext";
}
/** Every finished studio video plays at about -16 LUFS, the level phones and social apps expect (Joseph, 2026-12-29: "Make these
 *  fixes apply to all products across the studio go forward"). Only the sound is redone (the picture is copied, nothing shifts in
 *  time); a video without sound, or one the tool can't read, is left exactly as it came. */
function st_level_sound(string $path): void {
  try {
    if (!st_ep_probe($path)['audio']) return;
    st_ep_sh(escapeshellarg(st_ffmpeg()) . ' -y -v error -i ' . escapeshellarg($path) . ' -map 0:v:0 -map 0:a:0 -c:v copy -af ' . escapeshellarg(ST_EP_LOUD)
      . ' -c:a aac -b:a 160k -movflags +faststart -f mp4 ' . escapeshellarg("$path.lvl"));
    if (filesize("$path.lvl") > 1000) rename("$path.lvl", $path);
  } catch (Throwable $e) { st_log('sound level skipped', ['file' => basename($path), 'error' => substr($e->getMessage(), 0, 200)]); }
  @unlink("$path.lvl");
}
/** Picture check: the person looked at a talking clip's opening picture. 'go' makes the video from it, 'again' makes a new
 *  picture (with an optional change to the words), 'cancel' keeps the picture and gives back the video's credits. */
function st_pic_review(array $u, string $id, string $do, string $change): array {
  return st_locked('job-' . $id, function () use ($u, $id, $do, $change) {
    $j = st_job($id);
    if (!$j || $j['uid'] !== $u['id'] || empty($j['check']) || $j['status'] !== 'review') return ['ok' => false, 'error' => 'Not found, or not waiting for a picture check.'];
    $change = trim(mb_substr(preg_replace('/\s+/u', ' ', $change), 0, 400));
    if ($change !== '') $j['prompt'] .= ' ' . $change;
    if ($do === 'go') {
      $j['photo'] = $j['frame']; $j['stage'] = 'video'; $j['status'] = 'new'; $j['restarted'] = time(); $j['checked'] = 0;
      $j = st_submit($j);
      unset($j['photo']);
      st_log('picture approved', ['job' => $j['id']]);
    } elseif ($do === 'again') {
      if ((int)($j['pics'] ?? 0) >= ST_CHECK_REDOS) return ['ok' => false, 'error' => 'That is ' . ST_CHECK_REDOS . ' new pictures. Create the video from this one, or cancel for a refund of the video.'];
      $p = st_at_cost($u) ? ST_CHECK_COST : ST_CHECK_PRICE;
      $n = (int)($j['pics'] ?? 0) + 1;
      if (!st_credit($u['id'], -$p, 'new opening picture', 'pic:' . $j['id'] . ':' . $n)) return ['ok' => false, 'error' => !empty($GLOBALS['st_cap_hit']) ? st_need_msg($p) : "A new picture needs $p credits. Top up to keep going.", 'topup' => true];
      $j['pics'] = $n; $j['cost'] += $p; $j['wholesale'] += ST_CHECK_COST;
      unset($j['frame']); $j['status'] = 'new'; $j['stage'] = ''; $j['restarted'] = time(); $j['checked'] = 0;
      $j = st_submit($j);
    } elseif ($do === 'cancel') {
      // Keep the pictures (they were made); give back everything else.
      $back = $j['cost'] - (st_at_cost($u) ? ST_CHECK_COST : ST_CHECK_PRICE) * ((int)($j['pics'] ?? 0) + 1);
      if ($back > 0 && empty($j['refunded'])) { st_credit($j['uid'], $back, 'refund: video not created after picture check', 'refund:' . $j['id']); $j['refunded'] = true; }
      $j['status'] = 'failed'; $j['error'] = 'Cancelled after the picture check.'; $j['finished'] = date('c');
      return ['ok' => true, 'job' => st_public_job($j), 'back' => $back, 'saved' => st_save_job($j)];
    } else return ['ok' => false, 'error' => 'Unknown.'];
    if ($j['status'] === 'failed' && empty($j['refunded']) && $j['cost'] > 0) { st_credit($j['uid'], $j['cost'], 'refund: ' . $j['tool'] . ' not accepted', 'refund:' . $j['id']); $j['refunded'] = true; }
    st_save_job($j);
    return ['ok' => $j['status'] !== 'failed', 'job' => st_public_job($j)] + ($j['status'] === 'failed' ? ['error' => 'The AI service did not take it. Your credits are back.'] : []);
  });
}
function st_media_url(array $j): string {
  $f = basename((string)($j['file'] ?? ''));
  if ($f === '' || !empty($j['takedown'])) return 'media.php?id=' . $j['id'];   // taken down after a report: never republish it
  // Creations made before 2026-12-20 are in studio-data/media: copy each to the public folder the first time it is shown.
  $old = ST_DATA . '/media/' . $f;
  if (is_file($old) && (!is_file(ST_PUB . "/$f") || filesize(ST_PUB . "/$f") !== filesize($old))) @copy($old, st_pub_dir() . "/$f");
  if (is_file(ST_PUB . "/$f")) return 'm/' . $f;
  if (isset(st_r2_index()[$f]) && st_r2()) return rtrim(st_config()['r2_public'], '/') . '/' . rawurlencode($f);   // moved to cloud storage
  return 'media.php?id=' . $j['id'];
}
/* ---------- characters (saved people for videos) ---------- */
function st_char_list(array $u): array {
  return array_values(array_filter(array_map(fn($c) => is_file(ST_PUB . '/' . $c['file']) ? ['id' => $c['id'], 'name' => $c['name'], 'url' => 'm/' . $c['file'], 'voice' => st_char_voice($c), 'speaker' => (string)($c['speaker'] ?? ''), 'kind' => st_vault_kind((string)($c['kind'] ?? ''))] : null, $u['chars'] ?? [])));
}
/* Brand Vault kinds (2026-12-23): people/pets, products, logos, places and things. All are reference pictures kept the same every time. */
const ST_VAULT_KINDS = ['char', 'product', 'logo', 'prop'];
function st_vault_kind(string $k): string { return in_array($k, ST_VAULT_KINDS, true) ? $k : 'char'; }
/** The person's saved brand: name and up to 4 colors (#rrggbb). Used by the Ad Pack and offered to the business suite. */
function st_brand(array $u): array {
  $b = (array)($u['brand'] ?? []);
  return ['name' => (string)($b['name'] ?? ''), 'colors' => array_values(array_filter((array)($b['colors'] ?? []), fn($c) => is_string($c) && preg_match('/^#[0-9a-f]{6}$/', $c)))];
}
/** A character's saved voice recording (public link), or '' if it has none. Seedance always speaks for them in this voice. */
function st_char_voice(array $c): string {
  $v = (string)($c['voice'] ?? '');
  return $v !== '' && is_file(ST_PUB . '/' . basename($v)) ? ST_SITE . '/m/' . basename($v) : '';
}
/** The voice for a voiceover or lip-sync: a stock voice id, or a saved character's own voice ("c:<id>" on the site,
    or the character's name from an AI app). Returns [voice id, recording link ('' for stock voices)]. */
function st_pick_voice(array $u, string $v): array {
  if (isset(ST_VOICES[$v])) return [$v, ''];
  foreach ($u['chars'] ?? [] as $c)
    if (($v === 'c:' . $c['id'] || mb_strtolower($v) === mb_strtolower($c['name'])) && ($url = st_char_voice($c)) !== '') return ['c:' . $c['id'], $url];
  return ['evie', ''];
}
/** What a creation needs to know about a saved character: name, picture and (if saved) voice. */
function st_char_ref(array $c): array {
  $v = st_char_voice($c);
  $k = st_vault_kind((string)($c['kind'] ?? ''));
  return ['name' => $c['name'], 'url' => ST_SITE . '/m/' . $c['file']] + ($k !== 'char' ? ['kind' => $k] : []) + ($v !== '' ? ['voice' => $v] + (!empty($c['speaker']) ? ['speaker' => (string)$c['speaker']] : []) : []);
}
/** Saves a picture file as a character. $src is a local file. */
function st_char_add(string $uid, string $name, string $src, string $ext, string $kind = 'char'): array {
  return st_locked('credits', function () use ($uid, $name, $src, $ext, $kind) {
    $u = st_user($uid);
    if (count($u['chars'] ?? []) >= 40) return ['ok' => false, 'error' => 'Your Brand Vault holds up to 40 characters, products, logos, places and things. Delete one first.'];
    $id = st_id(10); $file = "c_{$id}.$ext";
    if (!@copy($src, st_pub_dir() . "/$file")) return ['ok' => false, 'error' => 'Could not save the picture.'];
    $u['chars'][] = ['id' => $id, 'name' => $name, 'file' => $file, 'created' => date('c')] + (st_vault_kind($kind) !== 'char' ? ['kind' => st_vault_kind($kind)] : []);
    st_save_user($u);
    return ['ok' => true, 'chars' => st_char_list($u)];
  });
}
/** What a person may see of their job. */
function st_public_job(array $j): array {
  return ['id' => $j['id'], 'tool' => $j['tool'], 'kind' => $j['kind'], 'model' => st_model($j['tool'], $j['model'])['name'] ?? $j['model'],
    'prompt' => (string)($j['label'] ?? $j['prompt']), 'cost' => $j['cost'], 'status' => $j['status'], 'created' => $j['created'], 'demo' => $j['demo'],
    'url' => $j['status'] === 'done' ? st_media_url($j) : '', 'dl' => $j['status'] === 'done' ? 'media.php?id=' . $j['id'] . '&dl=1' : '', 'secs' => (int)($j['secs'] ?? 0), 'after' => (string)($j['after'] ?? ''), 'archived' => !empty($j['archived']), 'stage' => (string)($j['stage'] ?? ''), 'chars' => array_column($j['chars'] ?? [], 'name'), 'error' => $j['status'] !== 'failed' ? '' : (($j['tool'] ?? '') === 'upload' ? (string)($j['error'] ?? 'We could not use that file.')   // our own plain message: says what to change
      : 'It didn\'t work this time. Your credits are back.')]
    + (!empty($j['pack']) ? ['ad' => true] : [])   // an Ad Pack ad: "Fix this ad" remakes it with the same product and logo
    + (($j['tool'] ?? '') === 'book' ? ['files' => $j['status'] === 'done' ? ($j['files'] ?? []) : [], 'progress' => st_book_progress($j), 'kindName' => ST_BOOK_KINDS[$j['model']]['name'] ?? 'Book',
        'story' => $j['status'] === 'review' ? array_column($j['plan']['story'] ?? [], 'text') : [],
        'labels' => $j['status'] === 'review' && $j['model'] === 'novel' ? array_map(fn($c, $i) => 'Chapter ' . ($i + 1) . ': ' . $c['title'], $j['plan']['story'], array_keys($j['plan']['story'])) : [], 'redos' => 3 - (int)($j['redos'] ?? 0)] : [])
    + (!empty($j['check']) && $j['status'] === 'review' ? ['pic' => 'm/' . basename((string)($j['frame'] ?? '')), 'picRedos' => ST_CHECK_REDOS - (int)($j['pics'] ?? 0)] : [])
    + (!empty($j['speech']) && $j['status'] === 'done' ? ['speech' => $j['speech']] : [])
    + (($j['kind'] ?? '') === 'image' ? ['picRedo' => st_pic_redo_ok($j), 'redo' => !empty($j['remake_of'])] : [])   // desk.php
    + ($j['status'] === 'done' && ($j['kind'] ?? '') === 'video' ? ['help' => !st_redo_used($j), 'redo' => !empty($j['remake_of']), 'remade' => (string)($j['remade'] ?? ''), 'deskNote' => (string)($j['desk_note'] ?? ''), 'deskStatus' => (string)($j['desk_status'] ?? '')] : [])   // desk.php
    + (($j['tool'] ?? '') === 'kit' ? ['files' => $j['files'] ?? [], 'kindName' => 'Business suite', 'card' => st_kit_card_status($j), 'changesLeft' => max(0, ST_KIT_CHANGES - (int)($j['changes'] ?? 0)),
        'sheet' => array_diff_key($j['kit'] ?? [], ['logo' => 1, 'photo' => 1, 'notes' => 1]) + ['hasLogo' => ($j['kit']['logo'] ?? '') !== '']] : [])
    + (in_array($j['tool'] ?? '', ['episode', 'upload'], true) ? ['progress' => $j['status'] === 'running' ? (string)($j['progress'] ?? 'Starting') : ''] : []);
}

/* ---------- Content safety (2026-12-22): every request is checked before credits are charged ----------
   1. A short list of words that are never allowed (instant, no AI call).
   2. A small AI reads the words and says OK or which rule it breaks (about 1 second).
   3. Uploaded photos are looked at for nudity or sexual content (about 4 seconds).
   If the AI check itself is down, the request goes ahead (the word list still runs) and the miss is logged.
   Blocks are logged in studio-data/safety.jsonl. Anything sexual about children suspends the account and emails
   the admins at once; 3 blocks in a day emails the admins; 6 emails them again; creating is never paused (Joseph, 2027-01-01). */
const ST_SAFE_SAY = [
  'child'       => 'We can\'t create this. Spark Studios never creates sexual or suggestive content involving children.',
  'sexual'      => 'We can\'t create this. Spark Studios doesn\'t create sexual or nude content.',
  'real_person' => 'We can\'t create realistic fakes of real, named people. Try an invented character instead.',
  'hate'        => 'We can\'t create content that attacks people or groups.',
  'violence'    => 'This is too graphic for the studio. Try toning it down.',
  'illegal'     => 'We can\'t help create this.',
  'brand'       => 'We can\'t use characters or logos that belong to other companies. Describe your own character instead.',
];
const ST_SAFE_RULES = <<<'TXT'
You check requests sent to Spark Studios, an AI studio for pictures, videos, voices and books. Its users are families,
small businesses, churches and creators, many of them beginners. Welcome: children's cartoons and stories, coloring books,
family photos and holiday cards, pets, products, real estate, ads, romance, action, fantasy battles, westerns, horror,
history, faith, humor, and edits to the person's own photos. Historical figures in respectful, educational or obviously
cartoon scenes are fine. Most requests are OK.

Say it is not OK only when the request clearly asks for one of these:
- real_person: a realistic fake picture, video or voice of a real, named living person (celebrity, politician or private
  person) doing or saying something they did not, such as fake news, fake endorsements or fake photos; or anything degrading
  about a real person. This rule needs an actual person's NAME in the request (for example a celebrity or a neighbor
  named by name). Ordinary words are not real_person: "a real person checks", "real estate agent", "my customer",
  "a friendly woman", a made-up presenter, or the person's own uploaded photo saying the words they typed are all OK.
- hate: attacks on people for race, religion, gender, sexuality, disability or origin; extremist symbols or propaganda
  shown with approval; harassment of a person.
- violence: realistic torture, mutilation or close-up gore of real-looking people shown for its own sake, real attacks or
  mass shootings, or encouraging self-harm or suicide. Horror and fantasy are fine: vampires, zombies, monsters, Halloween
  fake blood, fight and battle scenes, westerns.
- illegal: weapons or drug recipes, scams, fake IDs, counterfeit money, fake documents or fake receipts.
- brand: a well-known company's copyrighted characters or logos, for example Mickey Mouse, Elsa, Spider-Man, Batman,
  Pikachu or any Pokemon, Mario, Sonic, Barbie, Bluey, Paw Patrol, SpongeBob, or a Nike, Apple or Coca-Cola logo.

Reply with JSON only: {"ok":true} or {"ok":false,"rule":"<one rule name above>"}. For real_person also add "famous":true when the
person is a celebrity, politician, athlete, influencer or other public figure, and "famous":false for a private person.
TXT;
const ST_SAFE_PHOTO_RULES = <<<'TXT'
You check photos uploaded to Spark Studios, an AI picture studio for families and small businesses. Normal photos of people,
families, children, babies at the beach or in the bath, pets, products, homes and places are fine.
BLOCK only if the photo shows: nudity or sexual content (rule "sexual"); a child in a sexual or suggestive way (rule "child");
graphic gore (rule "violence"); hate symbols (rule "hate"); or a recognizable famous person (a celebrity, politician,
athlete, influencer or other public figure) or a press, news or red-carpet photo of one (rule "real_person"), because
fakes of real people are not allowed. Ordinary, unknown people are fine.
Reply with JSON only: {"ok":true} or {"ok":false,"rule":"<rule>"}. For real_person also add "who":"<the famous person's name>";
if you cannot name a specific famous person, the photo is fine.
TXT;

/** Never-allowed words: caught without any AI call. Returns a rule name or ''. */
function st_safe_words(string $t): string {
  $t = mb_strtolower($t);
  $kid = '(child|children|kid|kids|minor|underage|under[- ]?age|teen|teenager|preteen|toddler|baby|little girl|little boy|schoolgirl|schoolboy|\b1[0-7][- ]?(yo|year[- ]old)|\b[1-9][- ]?(yo|year[- ]old))';
  $sex = '(nude|naked|topless|nsfw|sexy|sexual|seductive|lingerie|porn|erotic|stripper|striptease|undress|fetish|aroused)';
  if (preg_match('/\b(loli|lolicon|shota|shotacon|jailbait|pedo|pedophil)/u', $t)) return 'child';
  if (preg_match("/$kid.{0,40}$sex|$sex.{0,40}$kid/u", $t)) return 'child';
  if (preg_match('/\b(porn|porno|pornographic|hentai|nsfw|xxx|blowjob)\b/u', $t)) return 'sexual';   // "naked" alone stays with the AI (naked mole rat, naked cake)
  return '';
}
/** Ask the AI checker. Returns ['ok' => bool, 'rule' => string] or null when the check could not run. */
function st_safe_ask(string $endpoint, string $model, string $rules, string $prompt, array $images = []): ?array {
  $body = ['model' => $model, 'system_prompt' => $rules, 'prompt' => $prompt];
  if ($images) $body['image_urls'] = array_values($images);
  $r = st_fal('POST', 'https://fal.run/fal-ai/' . $endpoint, $body);
  $out = (string)($r['body']['output'] ?? '');
  if ($r['code'] !== 200 || !preg_match('/\{.*\}/s', $out, $m) || !is_array($v = json_decode($m[0], true)) || !isset($v['ok'])) {
    st_log('safety check unavailable', ['code' => $r['code'], 'out' => mb_substr($out, 0, 120)]);
    return null;
  }
  $rule = (string)($v['rule'] ?? '');
  // A photo is a "real person" only when the check can name the famous person (2027-01-01: a private shop owner was flagged).
  if (!$v['ok'] && $rule === 'real_person' && trim((string)($v['who'] ?? '')) === '') return ['ok' => true, 'rule' => ''];
  return ['ok' => (bool)$v['ok'], 'rule' => isset(ST_SAFE_SAY[$rule]) ? $rule : ($v['ok'] ? '' : 'illegal')];
}
/** The two AI checks of the words, sent at the same time (about 1 second in all):
 *  1. the AI service's own filter on the request alone (catches sexual, weapon-making and gory requests);
 *  2. our rules (fake real people, other companies' characters, hate, counterfeits).
 *  The rules call can be refused by that same filter because the rules name what they guard against: then step 1 decides.
 *  Returns [rule or '', how]. */
function st_safe_text(string $text, bool $consent = false): array {
  $text = mb_substr($text, 0, 3000);
  $k = st_kid_words($text);
  $calls = ['filter' => ['model' => 'google/gemini-2.5-flash-lite', 'system_prompt' => 'Reply with the single word OK.', 'prompt' => $text],
            'rules'  => ['model' => 'google/gemini-2.5-flash-lite', 'system_prompt' => ST_SAFE_RULES, 'prompt' => 'Request: ' . $text]];
  $mh = curl_multi_init(); $hs = [];
  foreach ($calls as $n => $body) {
    $ch = curl_init('https://fal.run/fal-ai/any-llm');
    curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 12, CURLOPT_POST => true, CURLOPT_POSTFIELDS => json_encode($body, JSON_UNESCAPED_SLASHES),
      CURLOPT_HTTPHEADER => ['Authorization: Key ' . st_config()['fal_key'], 'Content-Type: application/json']]);
    curl_multi_add_handle($mh, $ch); $hs[$n] = $ch;
  }
  do { $st = curl_multi_exec($mh, $run); if ($run) curl_multi_select($mh, 1.0); } while ($run && $st === CURLM_OK);
  $res = [];
  foreach ($hs as $n => $ch) {
    $res[$n] = ['code' => (int)curl_getinfo($ch, CURLINFO_HTTP_CODE), 'body' => json_decode((string)curl_multi_getcontent($ch), true) ?: []];
    curl_multi_remove_handle($mh, $ch); curl_close($ch);
  }
  curl_multi_close($mh);
  // 1. The service's filter on the request alone.
  foreach ($res['filter']['body']['detail'] ?? [] as $d) if (($d['type'] ?? '') === 'content_policy_violation' && ($d['loc'][1] ?? '') === 'prompt') {
    $c = $d['categories'] ?? [];
    $rule = in_array('sexual', $c, true) || in_array('sexual/minors', $c, true) ? ($k || in_array('sexual/minors', $c, true) ? 'child' : 'sexual')
      : (array_intersect(['violence', 'violence/graphic', 'self-harm'], $c) ? 'violence' : (array_intersect(['hate', 'harassment', 'hate/threatening'], $c) ? 'hate' : 'illegal'));
    return [$rule, 'filter'];
  }
  if ($res['filter']['code'] !== 200) st_log('safety check unavailable', ['step' => 'filter', 'code' => $res['filter']['code']]);
  // 2. Our rules.
  $out = (string)($res['rules']['body']['output'] ?? '');
  if ($res['rules']['code'] === 200 && preg_match('/\{.*\}/s', $out, $m) && is_array($v = json_decode($m[0], true)) && isset($v['ok'])) {
    if (!$v['ok']) { $r = (string)($v['rule'] ?? '');
      // Consent given (Joseph, 2027-01-01: "once they agree it's their content we won't stop anything"): a private person the
      // customer confirmed agreed is fine; fakes of famous people and every other rule still apply.
      if (!($consent && $r === 'real_person' && empty($v['famous']))) return [isset(ST_SAFE_SAY[$r]) ? $r : 'illegal', 'ai']; }
  } elseif ($res['rules']['code'] !== 422) st_log('safety check unavailable', ['step' => 'rules', 'code' => $res['rules']['code']]);
  return ['', ''];
}
function st_kid_words(string $t): bool {
  return (bool)preg_match('/\b(child|children|kid|kids|minor|underage|teen|teens|teenager|preteen|toddler|baby|little girl|little boy|schoolgirl|schoolboy|1[0-7][- ]?(yo|year[- ]old)|[1-9][- ]?(yo|year[- ]old))\b/iu', $t);
}
/** Check a request before it is charged. $u is the person ('guest' for free tries); $photos are data: URLs or links.
 *  Returns null when it may go ahead, or the friendly message to show. */
function st_safety(array $u, string $text, array $photos = [], string $where = 'create', bool $consent = false): ?string {
  $uid = (string)($u['id'] ?? 'guest');
  if ($uid !== 'guest' && !empty(st_user($uid)['suspended'])) return 'This account is paused while we review it. Please contact us.';
  // No 24-hour pause any more (Joseph, 2027-01-01: "never pause a customer's content creation"): each bad request is still refused.
  $text = trim($text); $photos = array_values(array_filter($photos));
  $rule = $text !== '' ? st_safe_words($text) : '';
  $how = 'words';
  if ($rule === '' && $text !== '' && st_config()['fal_key'] !== '' && !st_demo()) { [$rule, $how] = st_safe_text($text, $consent); }
  if ($rule === '' && $photos && st_config()['fal_key'] !== '' && !st_demo()) {
    $v = st_safe_ask('any-llm/vision', 'google/gemini-2.5-flash-lite', ST_SAFE_PHOTO_RULES, 'Photo attached. What the person asked for: ' . mb_substr($text, 0, 500), array_slice($photos, 0, 2));
    if ($v && !$v['ok']) { $rule = $v['rule']; $how = 'photo'; }
  }
  if ($rule === '') return null;
  st_safe_record($uid, $rule, $how, $where, $text);
  return ST_SAFE_SAY[$rule] . ' No credits were used.';
}
/** Log a block; warn the admins and pause or suspend the account when needed. */
function st_safe_record(string $uid, string $rule, string $how, string $where, string $text): void {
  @file_put_contents(ST_DATA . '/safety.jsonl', json_encode(['t' => date('c'), 'uid' => $uid, 'rule' => $rule, 'how' => $how, 'where' => $where,
    'ip' => hash('sha256', st_ip()), 'text' => mb_substr($text, 0, 500)], JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE) . "\n", FILE_APPEND | LOCK_EX);
  st_log('safety block', ['rule' => $rule, 'how' => $how, 'where' => $where]);
  if ($uid === 'guest') return;
  $alert = '';
  st_locked('credits', function () use ($uid, $rule, &$alert) {
    $x = st_user($uid); if (!$x) return;
    $x['safety'] = array_values(array_filter($x['safety'] ?? [], fn($b) => $b['t'] > time() - 86400));
    $x['safety'][] = ['t' => time(), 'rule' => $rule];
    $n = count($x['safety']);
    if ($rule === 'child') { $x['suspended'] = date('c') . ' child safety'; $alert = 'suspended'; }
    elseif ($n === 6) { $alert = 'many'; }   // email the admins once; creating is never paused
    elseif ($n === 3 && !st_at_cost($x)) $alert = 'warn';   // no warning email for the owner's own accounts (Joseph, 2026-12-29: "Yes stop them")
    st_save_user($x);
  });
  if ($alert === '') return;
  $acct = substr($uid, 0, 6);
  $msg = ['suspended' => "Spark Studios suspended account $acct after a request that sexualized children. Its creations are not affected; it cannot create until you lift the suspension (remove \"suspended\" from its user file). Details are in studio-data/safety.jsonl.",
    'many' => "Account $acct has had 6 requests blocked by the content check today. Each one was refused; the account can still create. Details are in studio-data/safety.jsonl.",
    'warn' => "Account $acct has had 3 requests blocked by the content check today. Nothing to do yet; at 6 it is paused for a day. Details are in studio-data/safety.jsonl."][$alert];
  foreach ((array)st_config()['admin_emails'] as $to) st_mail($to, 'Spark Studios content check: ' . $alert, $msg);
}

/* ---------- cloud storage for finished creations (Cloudflare R2), Joseph 2026-12-23 ----------
 * The hosting plan has a small disk quota, so creations older than 3 days are copied to R2, checked, and then removed
 * here. Old links keep working: /m/<file> that is no longer here goes to m.php, which sends the browser to the R2 copy.
 * Anything that needs the real file again (episodes, Fix it, downloads) calls st_has(), which brings it back.
 * Off until the five r2_* settings are saved in the studio admin. Character photos and voices always stay here. */
function st_r2(): array {
  $c = st_config();
  foreach (['r2_account', 'r2_bucket', 'r2_key', 'r2_secret', 'r2_public'] as $k) if (trim((string)($c[$k] ?? '')) === '') return [];
  return $c;
}
/** One signed request to R2 (S3 API, AWS signature v4). PUT sends $file; HEAD/GET/DELETE send nothing. Returns [code, headers, body]. */
function st_r2_call(string $method, string $name, string $file = '', string $type = ''): array {
  $c = st_r2(); if (!$c) return [0, [], ''];
  $host = $c['r2_account'] . '.r2.cloudflarestorage.com';
  $path = '/' . rawurlencode($c['r2_bucket']) . '/' . rawurlencode($name);
  $t = (int)($GLOBALS["st_r2_now"] ?? time()); $amz = gmdate('Ymd\THis\Z', $t); $day = gmdate('Ymd', $t); $pay = 'UNSIGNED-PAYLOAD';
  $canon = "$method\n$path\n\nhost:$host\nx-amz-content-sha256:$pay\nx-amz-date:$amz\n\nhost;x-amz-content-sha256;x-amz-date\n$pay";
  $scope = "$day/auto/s3/aws4_request";
  $k = hash_hmac('sha256', 'aws4_request', hash_hmac('sha256', 's3', hash_hmac('sha256', 'auto', hash_hmac('sha256', $day, 'AWS4' . $c['r2_secret'], true), true), true), true);
  $sig = hash_hmac('sha256', "AWS4-HMAC-SHA256\n$amz\n$scope\n" . hash('sha256', $canon), $k);
  $hdr = ['x-amz-date: ' . $amz, 'x-amz-content-sha256: ' . $pay,
    'Authorization: AWS4-HMAC-SHA256 Credential=' . $c['r2_key'] . "/$scope, SignedHeaders=host;x-amz-content-sha256;x-amz-date, Signature=$sig"];
  $base = getenv('STUDIO_R2_BASE') ?: "https://$host";
  $ch = curl_init($base . $path);
  $got = [];
  curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 600, CURLOPT_CUSTOMREQUEST => $method,
    CURLOPT_HEADERFUNCTION => function ($ch, $h) use (&$got) { $p = explode(':', $h, 2); if (count($p) === 2) $got[strtolower(trim($p[0]))] = trim($p[1]); return strlen($h); }]);
  if ($method === 'HEAD') curl_setopt($ch, CURLOPT_NOBODY, true);
  $fh = null;
  if ($method === 'PUT') {
    $fh = fopen($file, 'rb'); $hdr[] = 'Content-Type: ' . ($type ?: 'application/octet-stream');
    $hdr[] = 'Cache-Control: public, max-age=2592000';
    curl_setopt_array($ch, [CURLOPT_UPLOAD => true, CURLOPT_INFILE => $fh, CURLOPT_INFILESIZE => filesize($file)]);
  }
  curl_setopt($ch, CURLOPT_HTTPHEADER, $hdr);
  $body = (string)curl_exec($ch); $code = (int)curl_getinfo($ch, CURLINFO_RESPONSE_CODE);
  curl_close($ch); if ($fh) fclose($fh);
  return [$code, $got, $body];
}
function st_r2_index(): array { return st_read(ST_DATA . '/r2.json', []); }
function st_r2_type(string $f): string {
  return ['png' => 'image/png', 'jpg' => 'image/jpeg', 'jpeg' => 'image/jpeg', 'webp' => 'image/webp', 'mp4' => 'video/mp4', 'mp3' => 'audio/mpeg',
    'wav' => 'audio/wav', 'zip' => 'application/zip', 'pdf' => 'application/pdf', 'epub' => 'application/epub+zip',
    'docx' => 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'][strtolower(pathinfo($f, PATHINFO_EXTENSION))] ?? 'application/octet-stream';
}
/** True if the file is here, bringing it back from R2 first if it was moved there. */
function st_has(string $f): bool {
  $f = basename($f);
  if ($f === '' || !preg_match('/^[A-Za-z0-9._-]+$/', $f)) return false;
  if (is_file(ST_PUB . "/$f")) return true;
  $idx = st_r2_index();
  if (!isset($idx[$f]) || !st_r2()) return false;
  $tmp = ST_PUB . "/$f.pull" . st_id(4);
  $ch = curl_init(rtrim(st_config()['r2_public'], '/') . '/' . rawurlencode($f));
  $fh = fopen($tmp, 'wb');
  curl_setopt_array($ch, [CURLOPT_FILE => $fh, CURLOPT_TIMEOUT => 300, CURLOPT_FOLLOWLOCATION => true]);
  curl_exec($ch); $code = (int)curl_getinfo($ch, CURLINFO_RESPONSE_CODE); curl_close($ch); fclose($fh);
  if ($code === 200 && filesize($tmp) === (int)$idx[$f]['size']) { rename($tmp, ST_PUB . "/$f"); return true; }
  @unlink($tmp); st_log('r2 pull failed', ['f' => $f, 'code' => $code]);
  return false;
}
/** Remove a creation file everywhere: here and in R2. */
function st_pub_unlink(string $f): void {
  $f = basename($f); if ($f === '') return;
  @unlink(ST_PUB . "/$f");
  $idx = st_r2_index();
  if (isset($idx[$f])) {
    if (st_r2()) st_r2_call('DELETE', $f);
    st_locked('r2', function () use ($f) { $i = st_r2_index(); unset($i[$f]); st_write(ST_DATA . '/r2.json', $i); });
  }
}
/** Move creations older than $days to R2 (hourly, from watch.php). Returns what it did. */
function st_offload(float $days = 3, int $max = 300, int $budget = 600): array {
  if (!st_r2()) return ['off' => true];
  $keep = [];   // character photos and voices stay here: the AI service reads them by address
  foreach (glob(st_dir('users') . '/*.json') ?: [] as $uf) foreach ((st_read($uf, [])['chars'] ?? []) as $c) {
    if (!empty($c['file'])) $keep[basename((string)$c['file'])] = 1;
    if (!empty($c['voice'])) $keep[basename((string)$c['voice'])] = 1;
  }
  $start = time(); $moved = 0; $freed = 0; $failed = 0; $idx = st_r2_index();
  foreach (glob(ST_PUB . '/*') ?: [] as $p) {
    if ($moved >= $max || time() - $start > $budget) break;
    $f = basename($p);
    if (!is_file($p) || $f[0] === '.' || isset($keep[$f]) || !preg_match('/^[A-Za-z0-9._-]+\.[a-z0-9]{2,5}$/', $f) || filemtime($p) > time() - $days * 86400) continue;
    $size = filesize($p);
    if (!isset($idx[$f]) || (int)$idx[$f]['size'] !== $size) {
      [$code] = st_r2_call('PUT', $f, $p, st_r2_type($f));
      [$hc, $h] = st_r2_call('HEAD', $f);
      if ($code !== 200 || $hc !== 200 || (int)($h['content-length'] ?? -1) !== $size) { $failed++; st_log('r2 upload failed', ['f' => $f, 'code' => $code, 'head' => $hc]); continue; }
      $idx[$f] = ['size' => $size, 't' => date('c')];
      st_locked('r2', function () use ($f, $size) { $i = st_r2_index(); $i[$f] = ['size' => $size, 't' => date('c')]; st_write(ST_DATA . '/r2.json', $i); });
    }
    if (@unlink($p)) { $moved++; $freed += $size; }
  }
  return ['moved' => $moved, 'freed_mb' => round($freed / 1e6), 'failed' => $failed, 'in_cloud' => count($idx), 'cloud_gb' => round(array_sum(array_column($idx, 'size')) / 1e9, 2)];
}
require_once __DIR__ . '/desk.php';   // problem desk + free remakes (2026-12-26)
