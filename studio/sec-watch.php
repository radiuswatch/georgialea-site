<?php
/* Security alerts (Joseph, 2026-12-31: "Can I also get alerts if someone tries any of these attacks"). Run every hour by
 * watch.php (or by hand: php sec-watch.php --dry). It reads:
 *   1. the web servers' visitor logs for all sites (/home1/thrypjmy/access-logs), new lines since the last run: probes for
 *      private files (.git, .env, backups), "../" file reads, database injection, WordPress/phpMyAdmin scans, and floods of
 *      refused sign-in or admin requests from one address;
 *   2. the security event log the sites write (tools/security/sec_event.php): wrong admin keys, bad webhook signatures,
 *      repeat free trials, self-referrals, free offers tried again, rate limits.
 * It emails the owner AT ONCE when something serious happens (a private file was actually downloaded, a sign-in flood, any
 * "high" event), at most one email an hour and never twice a day for the same thing. Everything else (the constant bot
 * scans that are already blocked) goes in the daily tools check as one line. It only reads; it never blocks anyone.
 * State: studio-data/sec-watch.json. */
declare(strict_types=1);
if (PHP_SAPI !== 'cli') { http_response_code(404); exit; }
require_once __DIR__ . '/lib.php';

function sw_run(bool $dry = false): array {
  $home = '/home1/thrypjmy';
  $logDir = getenv('SEC_LOGS') ?: "$home/access-logs";
  $evF = (getenv('SEC_DIR') ?: "$home/security") . '/events.log';
  $stF = ST_DATA . '/sec-watch.json';
  $st = st_read($stF, ['off' => [], 'alerted' => [], 'days' => [], 'last_mail' => 0]);
  $SITES = ['appplanetusa' => 'App Planet USA', 'doglovers' => 'Dog Lovers / movie', 'sparkstudiosai' => 'Spark Studios', 'website-05f463c5' => 'ClipNow',
    'happycats' => 'Cat Lovers', 'mlslisting' => 'MLS listing', 'sites.appplanetusa' => 'App Planet sites', 'tabzero' => 'TabZero', 'ejspro' => 'EJS Pro', 'thr.ypj' => 'Georgia Lea'];
  $SENS = '#/\.(git|env|svn|hg|aws|ssh|docker)(/|$|\.|-)|/\.htpasswd|/\.htaccess|wp-config\.php|\.(sql|bak|old|orig|swp|save)$|\.sql\.gz$|/config\.json$|/composer\.(json|lock)$|/(id_rsa|\.bash_history)$#i';
  $ATT = '#\.\./|%2e%2e|/etc/passwd|union(\s|%20|\+)+(all(\s|%20|\+)+)?select|<script|%3cscript|sleep\(\d|benchmark\(|\$\{jndi|/wp-login\.php|/xmlrpc\.php|/wp-admin|/wp-content|/wp-includes|phpmyadmin|/vendor/phpunit|/cgi-bin/|/server-status|/actuator|/\.well-known/[^a]|\.php\d?\?[^ ]*(cmd|exec|shell)=|/(shell|c99|r57|wso|alfa)\.php#i';
  $LOGIN = '#/(admin|login|signin|api/verify|api/login|oauth|code|verify)\b#i';
  $mine = []; foreach ((array)gethostbynamel((string)gethostname()) as $ip) $mine[$ip] = true;   // the server's own checks
  $day = date('Y-m-d'); $D = $st['days'][$day] ?? ['probes' => 0, 'ips' => [], 'kinds' => [], 'events' => [], 'sites' => []];
  $alerts = []; $refused = []; $probeIp = []; $leakTry = [];

  // 1. Visitor logs
  foreach (glob("$logDir/*") ?: [] as $f) {
    if (!is_file($f) || !is_readable($f)) continue;
    $base = basename($f); $site = $base;
    foreach ($SITES as $k => $n) if (str_starts_with($base, $k)) { $site = $n; break; }
    $size = filesize($f); $key = $base . ':' . fileinode($f); $off = (int)($st['off'][$key] ?? (isset($st['off']) && $st['off'] ? 0 : $size));   // first run starts at the end; a new (rotated) log from the start
    if ($off > $size) $off = 0;
    if ($size === $off) { $st['off'][$key] = $size; continue; }
    $fh = fopen($f, 'r'); if (!$fh) continue; fseek($fh, $off);
    while (($l = fgets($fh)) !== false) {
      if (!preg_match('#^(\S+) \S+ \S+ \[[^\]]+\] "(\S+) (\S+)[^"]*" (\d{3}) (\d+|-)#', $l, $m)) continue;
      [, $ip, $meth, $path, $code, $bytes] = $m; $code = (int)$code; $bytes = $bytes === '-' ? 0 : (int)$bytes;
      if (isset($mine[$ip])) continue;
      $sens = preg_match($SENS, $path); $att = !$sens && preg_match($ATT, $path);
      if ($sens || $att) {
        $D['probes']++; $D['ips'][$ip] = ($D['ips'][$ip] ?? 0) + 1; $D['sites'][$site] = ($D['sites'][$site] ?? 0) + 1;
        $kind = $sens ? 'private-file probe' : (preg_match('#wp-|xmlrpc|phpmyadmin|phpunit|cgi-bin#i', $path) ? 'WordPress/admin-tool scan' : 'attack string (../, injection, script)');
        $D['kinds'][$kind] = ($D['kinds'][$kind] ?? 0) + 1;
        $probeIp[$ip] = ($probeIp[$ip] ?? 0) + 1;
        // A private file answered with real content: the most serious case (it was downloaded).
        if ($sens && $code === 200 && $bytes > 0 && count($leakTry) < 15) $leakTry[$base . '|' . $path] = [$site, $ip, $path, $bytes, $base];
      }
      if (in_array($code, [401, 403, 429], true) && preg_match($LOGIN, $path)) $refused[$site . '|' . $ip] = ($refused[$site . '|' . $ip] ?? 0) + 1;
    }
    $st['off'][$key] = ftell($fh); fclose($fh);
  }
  // A "200" in the log is often the host's bot-check page, not the file. Fetch it again and look for the file itself.
  $HOSTS = ['appplanetusa' => 'appplanetusa.com', 'doglovers' => 'doglovers.space', 'sparkstudiosai' => 'sparkstudiosai.com', 'website-05f463c5' => 'clipnow.vip', 'thr.ypj' => 'georgialea.com', 'happycats' => 'happycats.thr.ypj.mybluehost.me'];
  foreach ($leakTry as [$site, $ip, $path, $bytes, $base]) {
    $host = ''; foreach ($HOSTS as $k => $h) if (str_starts_with($base, $k)) { $host = $h; break; }
    if ($host === '' || sw_file_open("https://$host$path")) $alerts['leak:' . $base . $path] = "$site: a visitor at $ip DOWNLOADED $path ($bytes bytes)" . ($host ? ' and it still opens' : '') . '. Block this file at once (it should give 403/404).';
  }
  foreach ($refused as $k => $n) if ($n >= 30) { [$site, $ip] = explode('|', $k, 2); $alerts["flood:$k"] = "$site: $n refused sign-in or admin requests from $ip in the last hour (someone may be guessing codes or keys). The rate limits are holding."; }
  foreach ($probeIp as $ip => $n) if ($n >= 300) $alerts["scan:$ip"] = "A heavy scan from $ip: $n attack requests in the last hour. They were refused; tell Claude if you want this address blocked.";

  // 2. Events the sites wrote
  $eo = (int)($st['ev_off'] ?? 0);
  if (is_file($evF) && is_readable($evF)) {
    $sz = filesize($evF); if ($eo > $sz) $eo = 0;
    $fh = fopen($evF, 'r'); fseek($fh, $eo); $byIp = [];
    while (($l = fgets($fh)) !== false) {
      $e = json_decode($l, true); if (!is_array($e)) continue;
      $k = ($e['site'] ?? '?') . ': ' . ($e['kind'] ?? '?');
      $D['events'][$k] = ($D['events'][$k] ?? 0) + 1;
      $byIp[$k . '|' . ($e['ip'] ?? '')] = ($byIp[$k . '|' . ($e['ip'] ?? '')] ?? 0) + 1;
      if (($e['level'] ?? '') === 'high') $alerts['ev:' . $k . ':' . ($e['ip'] ?? '')] = sw_explain($e);
    }
    $st['ev_off'] = ftell($fh); fclose($fh);
    foreach ($byIp as $k => $n) if ($n >= (str_contains($k, 'admin_') ? 3 : 25)) { [$what, $ip] = explode('|', $k, 2); $alerts["evflood:$k"] = "$what happened $n times from $ip in the last hour (someone is retrying). The limits held."; }
  }

  // Keep the day's summary small: top 20 addresses only, and two weeks of days.
  arsort($D['ips']); $D['ips'] = array_slice($D['ips'], 0, 20, true);
  $st['days'][$day] = $D; $st['days'] = array_slice($st['days'], -14, null, true);

  // 3. Email new serious items (once a day per item, at most one email an hour)
  $st['alerted'] = array_filter($st['alerted'], fn($t) => $t > time() - 86400);
  $new = array_diff_key($alerts, $st['alerted']);
  $sent = false;
  if ($new && ($dry || (int)$st['last_mail'] < time() - 3300)) {
    $text = "Security alert, " . date('l j F, g:i a') . "\n\nSomething on your sites needs a look:\n\n- " . implode("\n- ", $new)
      . "\n\nNothing was changed. Ask Claude to look into it (paste this email), or reply if you want an address blocked.\n\n"
      . "(Sent by the hourly security alerts, studio/sec-watch.php. Blocked bot scans are only counted in the daily tools check.)";
    if ($dry) echo "WOULD EMAIL:\n$text\n";
    else { foreach ((array)st_config()['admin_emails'] as $to) st_mail((string)$to, 'Security alert: ' . count($new) . ' thing' . (count($new) > 1 ? 's' : '') . ' to look at', $text); }
    foreach ($new as $k => $v) $st['alerted'][$k] = time();
    $st['last_mail'] = time(); $sent = true;
  }
  if (!$dry) st_write($stF, $st);
  return ['probes_today' => $D['probes'], 'alerts' => count($alerts), 'new' => count($new), 'emailed' => $sent];
}

/** True when $url really serves a private file (its first bytes look like git, env, SQL, JSON settings or PHP source). */
function sw_file_open(string $url): bool {
  foreach (['humans_21909=1', ''] as $ck) {
    $ch = curl_init($url);
    curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 15, CURLOPT_FOLLOWLOCATION => false, CURLOPT_RANGE => '0-400', CURLOPT_COOKIE => $ck, CURLOPT_USERAGENT => 'Mozilla/5.0 (security alerts)']);
    $b = (string)curl_exec($ch); $c = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
    if (($c === 200 || $c === 206) && preg_match('/^(ref: refs\/|\[core\]|\s*[A-Z_][A-Z0-9_]{2,}\s*=|\{\s*"|PK\x03\x04|-- |CREATE TABLE|INSERT INTO|<\?php|[a-z0-9_.-]+:\$)/', $b)) return true;
  }
  return false;
}

/** Plain words for a high event from a site. */
function sw_explain(array $e): string {
  $s = (string)($e['site'] ?? 'a site'); $ip = (string)($e['ip'] ?? ''); $d = (string)($e['detail'] ?? '');
  $w = match ((string)($e['kind'] ?? '')) {
    'admin_key_bad' => 'someone tried the admin with a wrong key',
    'admin_code_bad' => 'someone entered wrong admin sign-in codes',
    'webhook_bad_sig' => 'a payment notice arrived with a forged or wrong signature (ignored)',
    'payment_mismatch' => 'a payment did not match its order (amount or signature) and was refused',
    'trial_repeat' => 'a card that already had a free trial started another one (the new trial was ended, so it is charged now)',
    'self_referral' => 'an affiliate commission was refused because the buyer used the same card as the affiliate or another referral',
    'upload_php' => 'a program file appeared in an upload folder',
    default => (string)($e['kind'] ?? 'something unusual'),
  };
  return "$s: $w" . ($ip !== '' && $ip !== 'cli' ? " (from $ip)" : '') . ($d !== '' ? ". $d" : '') . '.';
}

/** One line for the daily tools check: what was blocked in the last day. */
function sw_daily_line(): array {
  $st = st_read(ST_DATA . '/sec-watch.json', ['days' => []]);
  $d = $st['days'][date('Y-m-d', strtotime('-1 day'))] ?? null; $t = $st['days'][date('Y-m-d')] ?? null;
  if (!$d && !$t) return ['', ''];
  $sum = ['probes' => 0, 'ips' => [], 'kinds' => [], 'events' => []];
  foreach (array_filter([$d, $t]) as $x) { $sum['probes'] += $x['probes']; foreach ($x['ips'] as $k => $v) $sum['ips'][$k] = 1;
    foreach ($x['kinds'] as $k => $v) $sum['kinds'][$k] = ($sum['kinds'][$k] ?? 0) + $v; foreach ($x['events'] as $k => $v) $sum['events'][$k] = ($sum['events'][$k] ?? 0) + $v; }
  arsort($sum['kinds']); arsort($sum['events']);
  $k = []; foreach (array_slice($sum['kinds'], 0, 3, true) as $n => $v) $k[] = "$v $n";
  $e = []; foreach (array_slice($sum['events'], 0, 5, true) as $n => $v) $e[] = "$n x$v";
  $line = 'Security: ' . $sum['probes'] . ' attack tries blocked since yesterday from ' . count($sum['ips']) . '+ addresses' . ($k ? ' (' . implode(', ', $k) . ')' : '')
    . ($e ? '. Site events: ' . implode(', ', $e) : '');
  return [$line, (int)(st_read(ST_DATA . '/sec-watch.json', [])['last_mail'] ?? 0) > time() - 86400 ? 'alert email sent in the last day' : ''];
}

if (realpath($_SERVER['SCRIPT_FILENAME'] ?? '') === __FILE__) {
  $r = sw_run(in_array('--dry', $argv, true));
  echo date('c'), ' security: ', json_encode($r), "\n";
}
