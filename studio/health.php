<?php
/* Daily tools check (Joseph, 2026-12-31: "set up a daily tools check to make sure the functions all are working so we can catch
 * any issues early"). The server runs it every morning and emails the owner one report: problems first, then everything that passed.
 *   php health.php            run the checks and email the report
 *   php health.php --dry      print the report, send nothing
 * Checks: every site and key page opens (and shows no PHP error), web security certificates, every scheduled job ran on time
 * (by its log file), recent errors in those logs, every PHP file on the sites still loads (no broken uploads), the hosting disk,
 * creations failing in Spark Studios, Stripe answers, movie and tour orders stuck without a preview, the nightly backup, and
 * that the order and preview settings files still read, and security (private files hidden, frame protection, outside scripts,
 * source maps, secret file permissions, PHP files that appear in upload folders or change unexpectedly). It only reads; it changes
 * nothing and spends no credits.
 * State: studio-data/health.json (last result). Log: studio-data/health.log. Not reachable from the web. */
declare(strict_types=1);
if (PHP_SAPI !== 'cli') { http_response_code(404); exit; }
require __DIR__ . '/lib.php';
set_time_limit(600);

$dry = in_array('--dry', $argv, true);
const H_HOME = '/home1/thrypjmy';
$ok = []; $bad = []; $warn = [];
$pass = function (string $what) use (&$ok) { $ok[] = $what; };
$fail = function (string $what) use (&$bad) { $bad[] = $what; };
$heads = function (string $what) use (&$warn) { $warn[] = $what; };

/* 1. Sites and key pages: open, quick, real page, no PHP error showing */
$PAGES = [
  'ClipNow' => 'https://clipnow.vip/',
  'App Planet USA' => 'https://appplanetusa.com/',
  'Spark Studios' => 'https://sparkstudiosai.com/',
  'Spark Studios Rocket Ads' => 'https://sparkstudiosai.com/rocket.html',
  'Spark Studios help' => 'https://sparkstudiosai.com/help',
  'Dog Lovers store' => 'https://appplanetusa.com/doglovers/store/',
  'Cat Lovers store' => 'https://appplanetusa.com/catlovers/store/',
  'Dog Lovers home' => 'https://doglovers.space/',
  'Movie page' => 'https://doglovers.space/movie/',
  'Listing video tours' => 'https://appplanetusa.com/listing-video',
  'Creator portal' => 'https://appplanetusa.com/portal/',
  'Georgia Lea' => 'https://georgialea.com/',
];
$fetch = function (string $url): array {
  $ch = curl_init($url);
  curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_FOLLOWLOCATION => true, CURLOPT_MAXREDIRS => 5, CURLOPT_TIMEOUT => 25,
    CURLOPT_COOKIE => 'humans_21909=1', CURLOPT_USERAGENT => 'Mozilla/5.0 (daily tools check)']);
  $body = (string)curl_exec($ch); $code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE); $t = (float)curl_getinfo($ch, CURLINFO_TOTAL_TIME); $err = curl_error($ch);
  curl_close($ch);
  return [$code, $body, $t, $err];
};
foreach ($PAGES as $name => $url) {
  [$code, $body, $t, $err] = $fetch($url);
  if ($code === 403 && str_contains($body, 'Just a moment')) { $pass("$name answers (behind a bot check, so only reachability is tested)"); continue; }
  if ($code !== 200) { $fail("$name does not open ($url gave " . ($code ?: 'no answer' . ($err ? ": $err" : '')) . ')'); continue; }
  if (preg_match('/(Fatal error|Parse error|Uncaught [A-Za-z]+|Warning<\/b>:|Notice<\/b>:)/', $body, $m)) { $fail("$name shows a PHP error on the page ($m[1]): $url"); continue; }
  if (strlen($body) < 1500) { $fail("$name opened but the page is almost empty (" . strlen($body) . " bytes): $url"); continue; }
  if ($t > 8) $heads("$name is slow: took " . round($t, 1) . " s to open");
  $pass("$name opens (" . round($t, 1) . ' s)');
}

/* 2. Web security certificates (the padlock): warn 14 days before they run out */
foreach (array_unique(array_map(fn($u) => parse_url($u, PHP_URL_HOST), $PAGES)) as $host) {
  $ctx = stream_context_create(['ssl' => ['capture_peer_cert' => true, 'verify_peer' => false, 'verify_peer_name' => false, 'SNI_enabled' => true, 'peer_name' => $host]]);
  $s = @stream_socket_client("ssl://$host:443", $en, $es, 15, STREAM_CLIENT_CONNECT, $ctx);
  if (!$s) { $fail("Could not check the security certificate for $host ($es)"); continue; }
  $c = @openssl_x509_parse(stream_context_get_params($s)['options']['ssl']['peer_certificate'] ?? '');
  fclose($s);
  $days = $c ? (int)floor(((int)$c['validTo_time_t'] - time()) / 86400) : -1;
  if ($days < 0) $fail("The security certificate for $host has run out or could not be read");
  elseif ($days < 14) $fail("The security certificate for $host runs out in $days days");
  else $pass("$host certificate good for $days more days");
}

/* 3. Scheduled jobs ran on time (by when their log last changed) and their logs show no crash in the last day */
$JOBS = [   // label => [log file, longest normal gap in minutes]
  'ClipNow daily job' => ['clipnow-data/cron.log', 26 * 60],
  'ClipNow views counter' => ['clipnow-data/views-cron.log', 60],
  'Creator portal Stripe sync' => ['portal-data/stripe-sync.log', 60],
  'Creator posting agent' => ['portal-data/creator-agent.log', 60],
  'Creator replies' => ['portal-data/creator-replies.log', 60],
  'Card Designer alarm' => ['portal-data/design-alarm.log', 3 * 60],
  'Spark Studios safety watch' => ['studio-data/watch.log', 3 * 60],
  'Spark Studios follow-up emails' => ['studio-data/followup.log', 26 * 60],
  'Security watch' => ['security-watch/run.log', 26 * 60],
  'Nightly backup' => ['backup-jobs/backup.log', 26 * 60],
  'Nightly cleanup' => ['backup-jobs/cleanup.log', 26 * 60],
];
$recentCrash = function (string $file): string {
  $fh = @fopen($file, 'r'); if (!$fh) return '';
  $size = filesize($file); fseek($fh, max(0, $size - 60000)); $tail = (string)stream_get_contents($fh); fclose($fh);
  if (filemtime($file) < time() - 86400) return '';
  foreach (array_reverse(explode("\n", $tail)) as $line)
    if (preg_match('/(PHP Fatal error|PHP Parse error|Uncaught |Allowed memory size|Maximum execution time)/', $line)) return mb_substr(trim($line), 0, 160);
  return '';
};
foreach ($JOBS as $label => [$rel, $gap]) {
  $f = H_HOME . '/' . $rel;
  if (!is_file($f)) { $fail("$label: its log is missing ($rel), so it may not be running"); continue; }
  $mins = (int)round((time() - filemtime($f)) / 60);
  $when = $mins < 120 ? "$mins min ago" : round($mins / 60, 1) . ' hours ago';
  if ($mins > $gap) { $fail("$label has not run on time: last ran $when (expected at least every " . ($gap >= 120 ? round($gap / 60) . ' hours' : "$gap min") . ')'); continue; }
  if (($c = $recentCrash($f)) !== '') { $fail("$label crashed recently: $c"); continue; }
  $pass("$label ran $when");
}
// Movie previews: only writes when an order comes in, so look for errors instead
$mp = ST_DATA . '/movie-preview.log';
if (is_file($mp)) {
  $errs = 0; $last = '';
  foreach (array_slice(file($mp) ?: [], -400) as $l) if (preg_match('/^(\S+) \S+ error: (.*)$/', trim($l), $m) && strtotime($m[1]) > time() - 86400) { $errs++; $last = mb_substr($m[2], 0, 120); }
  if (($c = $recentCrash($mp)) !== '') $fail("Movie previews crashed recently: $c");
  elseif ($errs >= 5) $heads("Movie previews logged $errs errors in the last day (last: $last)");
  else $pass('Movie previews: no crashes in the last day');
}
$cron = (string)@shell_exec('crontab -l 2>/dev/null');
if (strpos($cron, 'movie-preview.php') === false) $fail('Movie previews: the every-minute job is missing from the server schedule');
if (strpos($cron, 'health.php') === false) $heads('This daily check itself is not on the server schedule');

/* 4. Every PHP file on the sites still loads (catches a broken or half-finished upload) */
$DIRS = ['public_html/appplanetusa/studio', 'public_html/appplanetusa/portal', 'public_html/doglovers-space/movie', 'public_html/doglovers-space/movie/admin',
  'public_html/website_05f463c5', 'public_html/website_05f463c5/admin', 'public_html/appplanetusa/listing-video'];
$n = 0; $broken = [];
foreach ($DIRS as $d) foreach (glob(H_HOME . "/$d/*.php") ?: [] as $f) {
  if (preg_match('#/ck-[a-z0-9-]+\.php$#', $f)) continue;   // one-off helper stubs
  $n++; $o = []; exec('php -l ' . escapeshellarg($f) . ' 2>&1', $o, $rc);
  if ($rc !== 0) $broken[] = str_replace(H_HOME . '/public_html/', '', $f) . ': ' . mb_substr(implode(' ', $o), 0, 140);
}
foreach ($broken as $b) $fail("A site file is broken: $b");
if (!$broken) $pass("All $n site PHP files load");

/* 5. Hosting disk */
$q = (string)@shell_exec('quota -w 2>/dev/null'); $used = 0; $lim = 0;
foreach (preg_split('/\n/', $q) as $line) if (preg_match('/^\s*\S+\s+(\d+)\*?\s+(\d+)\s+(\d+)/', $line, $m) && (int)$m[1] > $used) { $used = (int)$m[1] * 1024; $lim = (int)($m[3] ?: $m[2]) * 1024; }
if ($lim > 0) {
  $pct = (int)round(100 * $used / $lim); $txt = round($used / 1e9, 1) . ' of ' . round($lim / 1e9, 1) . " GB used ($pct%)";
  if ($pct >= 90) $fail("Hosting disk almost full: $txt"); elseif ($pct >= 80) $heads("Hosting disk getting full: $txt"); else $pass("Hosting disk: $txt");
} else $heads('Could not read the hosting disk use');

/* 6. Spark Studios: creations failing in the last day, Stripe answering */
$done = 0; $failed = 0; $why = [];
foreach (glob(st_dir('jobs') . '/*.json') ?: [] as $f) {
  if (filemtime($f) < time() - 86400) continue;
  $j = st_read($f, []);
  if (($j['created'] ?? '') !== '' && strtotime((string)$j['created']) < time() - 86400) continue;
  if (($j['status'] ?? '') === 'done') $done++;
  if (($j['status'] ?? '') === 'failed') { $failed++; $e = mb_substr((string)($j['error'] ?? 'no reason given'), 0, 80); $why[$e] = ($why[$e] ?? 0) + 1; }
}
arsort($why); $top = $why ? ' (most common: ' . array_key_first($why) . ')' : '';
if ($failed >= 3 && $failed > $done) $fail("Spark Studios: $failed of " . ($done + $failed) . " creations failed in the last day$top");
elseif ($failed >= 3) $heads("Spark Studios: $failed of " . ($done + $failed) . " creations failed in the last day$top");
else $pass("Spark Studios creations: $done done, $failed failed in the last day");
$sb = st_stripe('GET', '/v1/balance');
if (isset($sb['error'])) $fail('Stripe (Spark Studios payments) did not answer: ' . mb_substr((string)($sb['error']['message'] ?? 'unknown'), 0, 120));
else $pass('Stripe answers for Spark Studios payments');

/* 7. Orders stuck: movie orders over an hour old with no preview, settings files that no longer read */
$stuck = [];
foreach (glob(H_HOME . '/movie-orders/orders/*/order.json') ?: [] as $f) {
  $o = json_decode((string)file_get_contents($f), true) ?: []; $d = dirname($f); $k = basename($d);
  if (($o['status'] ?? '') !== 'new' || !empty($o['test'])) continue;
  $age = time() - strtotime((string)($o['created'] ?? 'now'));
  if ($age < 3600 || $age > 14 * 86400) continue;
  $page = is_file(ST_DATA . "/tmp/mv_{$k}_page.txt") || glob("$d/preview*.*");
  $s = st_read(ST_DATA . "/tmp/mvauto_$k.json", []);
  if (!$page && ($s['stage'] ?? '') !== 'done') $stuck[] = substr($k, 0, 6) . ' (' . round($age / 3600, 1) . ' h, ' . ($s['stage'] ?? 'not started') . ')';
}
if ($stuck) $fail('Movie orders waiting over an hour with no preview: ' . implode(', ', $stuck));
else $pass('Movie orders: none stuck without a preview');
foreach (['movie-previews.json' => __DIR__ . '/movie-previews.json', 'Spark Studios prices' => __DIR__ . '/models.php'] as $label => $f) {
  if (!is_file($f)) { $fail("$label file is missing"); continue; }
  if (str_ends_with($f, '.json') && !is_array(json_decode((string)file_get_contents($f), true))) { $fail("$label no longer reads (broken JSON)"); continue; }
  $pass("$label file reads");
}

/* 8. Nightly backup actually finished */
$bl = H_HOME . '/backup-jobs/backup.log';
if (is_file($bl)) {
  $tail = implode('', array_slice(file($bl) ?: [], -30));
  if (preg_match('/(error|failed|could not)/i', $tail, $m) && filemtime($bl) > time() - 86400) $heads('Nightly backup log mentions "' . $m[1] . '" (look at backup-jobs/backup.log)');
}

/* 9. Security (Joseph, 2026-12-31: "Add these checks to the daily system checks also"): the attacks from the "vibe coded app"
 * video that can be tested from outside, plus signs of a break-in on the server. Reads only. */
$SEC_FILES = ['/.git/HEAD', '/.git/config', '/.env', '/.env.local', '/composer.json', '/package.json', '/backup.zip', '/backup.sql',
  '/db.sql', '/.htpasswd', '/wp-config.php.bak', '/config.json', '/.DS_Store'];
$secHosts = array_unique(array_map(fn($u) => parse_url($u, PHP_URL_HOST), $PAGES));
foreach ($secHosts as $host) {
  $open = [];
  foreach ($SEC_FILES as $p) {
    $ch = curl_init("https://$host$p");
    curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 15, CURLOPT_FOLLOWLOCATION => false, CURLOPT_RANGE => '0-300',
      CURLOPT_COOKIE => 'humans_21909=1', CURLOPT_USERAGENT => 'Mozilla/5.0 (daily tools check)']);
    $b = (string)curl_exec($ch); $c = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
    // A real hit, not a "page not found" page that answers 200: look for what the file itself would start with.
    if (($c === 200 || $c === 206) && preg_match('/^(ref: refs\/|\[core\]|[A-Z_]{2,}=|\{\s*"|PK\x03\x04|-- |CREATE TABLE|[a-z0-9_.-]+:\$|<\?php|\x00\x00\x00\x01Bud1)/', $b)) $open[] = $p;
  }
  if ($open) $fail("Security: $host lets anyone download " . implode(', ', $open) . ' (block these at once)');
  else $pass("Security: $host hides its private files (.git, .env, backups)");
}
foreach ($PAGES as $name => $url) {
  $ch = curl_init($url);
  curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_HEADER => true, CURLOPT_TIMEOUT => 20, CURLOPT_FOLLOWLOCATION => true,
    CURLOPT_COOKIE => 'humans_21909=1', CURLOPT_USERAGENT => 'Mozilla/5.0 (daily tools check)']);
  $r = (string)curl_exec($ch); $hs = (int)curl_getinfo($ch, CURLINFO_HEADER_SIZE); $c = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
  if ($c !== 200) continue;
  $hdr = strtolower(substr($r, 0, $hs)); $body = substr($r, $hs);
  $issues = [];
  if (!str_contains($hdr, 'x-frame-options') && !preg_match('/content-security-policy:[^\n]*frame-ancestors/', $hdr)) $issues[] = 'can be hidden inside another site (no frame protection)';
  if (!str_contains($hdr, 'strict-transport-security')) $issues[] = 'no forced https (HSTS)';
  if (str_contains($body, 'sourceMappingURL=')) $issues[] = 'publishes source maps';
  // Outside scripts with no tamper check (a hacked CDN could inject malware). Payment and bot-check scripts are expected.
  preg_match_all('/<script[^>]+src=["\'](https?:)?\/\/([^\/"\']+)[^>]*>/i', $body, $m, PREG_SET_ORDER);
  $own = parse_url($url, PHP_URL_HOST); $ext = [];
  foreach ($m as $t) {
    $h = strtolower($t[2]);
    if ($h === $own || str_ends_with($h, '.' . $own) || stripos($t[0], 'integrity=') !== false) continue;
    if (preg_match('/(^|\.)(stripe\.com|helcim\.app|cloudflare\.com|challenges\.cloudflare\.com|google\.com|googletagmanager\.com|gstatic\.com|youtube\.com|appplanetusa\.com|sparkstudiosai\.com|doglovers\.space|clipnow\.vip|georgialea\.com)$/', $h)) continue;
    $ext[$h] = true;
  }
  if ($ext) $issues[] = 'loads scripts from ' . implode(', ', array_keys($ext)) . ' with no tamper check';
  if ($issues) $heads("Security: $name " . implode('; ', $issues));
}
$pass('Security: page headers and outside scripts checked on ' . count($PAGES) . ' pages');
// What the hourly security alerts saw (sec-watch.php): blocked attack tries since yesterday.
try { require_once __DIR__ . '/sec-watch.php'; [$sl, $sa] = sw_daily_line(); if ($sl !== '') ($sa !== '' ? $heads("$sl ($sa: check your email)") : $pass($sl)); else $heads('Security alerts have not run yet (they run every hour with the safety watch)'); } catch (Throwable $e) { $heads('Security alerts summary failed: ' . $e->getMessage()); }
// Secret settings files must not be readable by other accounts on the server (checks permissions only, never reads them).
$loose = [];
foreach (array_merge(glob(H_HOME . '/portal-data/*.json') ?: [], glob(H_HOME . '/studio-data/*.{json,txt,hex}', GLOB_BRACE) ?: [],
    glob(H_HOME . '/clipnow-data/config.json') ?: [], glob(H_HOME . '/movie-orders/*.{json,key}', GLOB_BRACE) ?: []) as $f) {
  if (preg_match('/(key|secret|token|config|stripe|vapid|youtube|upload-post|helcim|brevo)/i', basename($f)) && (fileperms($f) & 0004)) $loose[] = str_replace(H_HOME . '/', '', $f);
}
if ($loose) $heads('Security: secret files anyone on the server could read (set to 600): ' . implode(', ', array_slice($loose, 0, 12)));
else $pass('Security: secret settings files are private');
// Signs of a break-in: PHP files that appeared or changed in the web folders in the last day, and PHP inside upload folders.
$new = []; $inUploads = [];
$it = new RecursiveIteratorIterator(new RecursiveDirectoryIterator(H_HOME . '/public_html', FilesystemIterator::SKIP_DOTS), RecursiveIteratorIterator::LEAVES_ONLY);
foreach ($it as $fi) {
  if (strtolower($fi->getExtension()) !== 'php' && !preg_match('/\.(phtml|php\d|phar)$/i', $fi->getFilename())) continue;
  $p = str_replace(H_HOME . '/public_html/', '', $fi->getPathname());
  if (preg_match('#(^|/)(uploads?|m|media|files|tmp|cache|images?|img)/#i', $p) && !preg_match('#/(vendor|node_modules)/#', $p)) $inUploads[] = $p;
  if ($fi->getMTime() > time() - 86400 && !(str_starts_with($fi->getFilename(), 'ck-mk-') && $fi->getSize() < 64)) $new[] = $p;   // ck-mk- = spent one-off check scripts, already emptied
}
if ($inUploads) $fail('Security: PHP files inside picture or upload folders (a common sign of a break-in): ' . implode(', ', array_slice($inUploads, 0, 10)));
else $pass('Security: no PHP files hiding in picture or upload folders');
if ($new) $heads('Security: PHP files changed in the last day (fine if we uploaded them, check any you do not recognise): ' . implode(', ', array_slice($new, 0, 15)) . (count($new) > 15 ? ' and ' . (count($new) - 15) . ' more' : ''));
else $pass('Security: no PHP files changed in the last day');

/* 10. Domains and subdomains (2026-12-31): every site name must reach our server, and every name that points to an outside
 *  service must still exist there (a name pointing at a deleted service can be taken over by a stranger). Add new names here. */
$OUR_IP = '50.6.108.209';
$NAMES = ['appplanetusa.com', 'www.appplanetusa.com', 'sites.appplanetusa.com', 'clipnow.vip', 'www.clipnow.vip', 'doglovers.space',
  'www.doglovers.space', 'sparkstudiosai.com', 'www.sparkstudiosai.com', 'happycats.website', 'www.happycats.website',
  'mlslisting.store', 'www.mlslisting.store', 'ejspro.georgialea.com', 'tabzero.georgialea.com'];
$OUTSIDE = ['brevo1._domainkey.appplanetusa.com', 'brevo2._domainkey.appplanetusa.com', 'send.clipnow.vip', 'rsend.clipnow.vip',
  'mail.georgialea.com'];
$wrongDns = [];
foreach ($NAMES as $n) {
  $ips = array_column(@dns_get_record($n, DNS_A) ?: [], 'ip');
  if (!in_array($OUR_IP, $ips, true)) $wrongDns[] = "$n goes to " . ($ips ? implode(', ', $ips) : 'nowhere') . " (should be our server $OUR_IP)";
}
foreach ($OUTSIDE as $n) {
  $c = @dns_get_record($n, DNS_CNAME) ?: [];
  $t = $c ? (string)$c[0]['target'] : '';
  if ($t !== '' && !(@dns_get_record($t, DNS_A) ?: []) && !(@dns_get_record($t, DNS_TXT) ?: []) && !(@dns_get_record($t, DNS_MX) ?: []))
    $wrongDns[] = "$n points to $t, which no longer exists (remove it, or someone could take it over)";
}
if ($wrongDns) $heads('Domains: ' . implode('; ', $wrongDns) . '. Check the domain in Bluehost (Domains) or ask Claude.');
else $pass('Domains: all ' . count($NAMES) . ' site names reach our server, outside mail records still valid');

/* Report */
$n = count($ok) + count($bad) + count($warn);
$subject = $bad ? 'Daily tools check: ' . count($bad) . ' problem' . (count($bad) > 1 ? 's' : '') . ' found'
  : ($warn ? "Daily tools check: all working, " . count($warn) . ' to keep an eye on' : "Daily tools check: everything working ($n checks)");
$text = 'Daily tools check, ' . date('l j F Y, g:i a') . "\n\n";
if ($bad) $text .= "PROBLEMS (need fixing):\n- " . implode("\n- ", $bad) . "\n\n";
if ($warn) $text .= "Keep an eye on:\n- " . implode("\n- ", $warn) . "\n\n";
$text .= 'Working (' . count($ok) . "):\n- " . implode("\n- ", $ok) . "\n\n(Sent by the daily tools check, studio/health.php. It only reads and changes nothing.)";
@file_put_contents(ST_DATA . '/health.json', json_encode(['at' => date('c'), 'problems' => $bad, 'watch' => $warn, 'ok' => count($ok)], JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES));
@file_put_contents(ST_DATA . '/health.log', date('c') . ' ' . count($bad) . ' problems, ' . count($warn) . ' to watch, ' . count($ok) . " ok\n", FILE_APPEND);
if ($dry) { echo "$subject\n\n$text\n"; exit; }
foreach ((array)st_config()['admin_emails'] as $to) st_mail((string)$to, $subject, $text);
echo date('c') . " $subject\n";
