<?php
/**
 * One sign-in for both admin portals (Joseph, 2026-12-01: "click into any admin no matter which I am signed into").
 * ClipNow Admin and the App Planet USA admin run on the same server, so a signed-in admin of one gets a one-time pass
 * (random, kept in a private folder outside the website, valid 60 seconds, used once) that opens the other already
 * signed in. The other side still checks the email against its own owners and the shared Admin users list (roles).
 *   sso.php?go=appplanet  → (signed in here) open the App Planet USA admin
 *   sso.php?t=<pass>      → arriving from the App Planet USA admin
 */
declare(strict_types=1);
require __DIR__ . '/lib.php';
header('Cache-Control: no-store');
header('Referrer-Policy: no-referrer');

$cnKeep = 400 * 86400; $cnSd = CN_DATA . '/sessions';   // same session setup as index.php
if (!is_dir($cnSd)) @mkdir($cnSd, 0700, true);
if (is_dir($cnSd)) { ini_set('session.save_path', $cnSd); ini_set('session.gc_maxlifetime', (string)$cnKeep); ini_set('session.gc_probability', '1'); ini_set('session.gc_divisor', '500'); }
session_name('cn_admin');
$cnCp = ['lifetime' => $cnKeep, 'path' => '/admin/', 'secure' => !empty($_SERVER['HTTPS']), 'httponly' => true, 'samesite' => 'Lax'];
session_set_cookie_params($cnCp);
session_start();

function sso_dir(): string { $d = CN_HOME . '/admin-sso'; if (!is_dir($d)) @mkdir($d, 0700, true); return $d; }
function sso_clean(): void { foreach (glob(sso_dir() . '/*.json') ?: [] as $f) if (filemtime($f) < time() - 300) @unlink($f); }
function sso_issue(string $email, string $to): string {
  sso_clean(); $t = bin2hex(random_bytes(32));
  file_put_contents(sso_dir() . '/' . hash('sha256', $t) . '.json', json_encode(['email' => $email, 'to' => $to, 'exp' => time() + 60]), LOCK_EX);
  @chmod(sso_dir() . '/' . hash('sha256', $t) . '.json', 0600);
  return $t;
}
/** The email a pass was made for, or '' (wrong, used, expired or meant for the other site). Each pass works once. */
function sso_take(string $t, string $to): string {
  if (!preg_match('/^[a-f0-9]{64}$/', $t)) return '';
  $f = sso_dir() . '/' . hash('sha256', $t) . '.json';
  $w = $f . '.' . bin2hex(random_bytes(4));
  if (!@rename($f, $w)) return '';   // already used (or never existed)
  $j = json_decode((string)file_get_contents($w), true); @unlink($w);
  return (is_array($j) && ($j['to'] ?? '') === $to && ($j['exp'] ?? 0) >= time()) ? strtolower((string)($j['email'] ?? '')) : '';
}

$authed = !empty($_SESSION['admin']) && ($_SESSION['seen'] ?? 0) > time() - 365 * 86400;
if (($_GET['go'] ?? '') === 'appplanet') {
  if (!$authed || empty($_SESSION['admin_email'])) { header('Location: ./'); exit; }
  header('Location: https://appplanetusa.com/portal/sso.php?t=' . sso_issue((string)$_SESSION['admin_email'], 'appplanet'), true, 303); exit;
}
if (isset($_GET['t'])) {
  $email = sso_take((string)$_GET['t'], 'clipnow');
  if ($email !== '' && cn_admin_role($email) !== '') {   // owners and the shared Admin users list (2026-12-08); index.php applies the role
    session_regenerate_id(true);
    $_SESSION['admin_email'] = $email; $_SESSION['admin'] = true; $_SESSION['seen'] = time();
    setcookie(session_name(), session_id(), ['expires' => time() + $cnKeep] + array_diff_key($cnCp, ['lifetime' => 1]));
    cn_log(['what' => 'admin sign-in from the App Planet USA admin', 'email' => $email]);
  }
  header('Location: ./', true, 303); exit;
}
header('Location: ./', true, 303);
