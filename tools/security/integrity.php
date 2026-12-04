<?php
// Daily file-change alarm (Joseph 2026-12-04: "Go security", item 5).
// Hashes every code file under public_html (php, html, js, css, .htaccess, ini ...) and compares the list with
// yesterday's. New, changed or deleted code files, PHP in upload folders and known malware patterns are emailed.
// The site was infected before (quarantine-2026-11-14, frontdesk-widget.js 2026-11-27), so this catches the next one fast.
//
// Lives OUTSIDE public_html: /home1/thrypjmy/security-watch/integrity.php, data beside it.
//   php integrity.php            nightly run (cron): compare, email if anything changed, save today's list
//   php integrity.php --accept   after our own deploys: save the current files as the new good list, no email
//   php integrity.php --report   print what changed since the good list, no email, nothing saved
//   php integrity.php --scan     like --report, plus the malware check of every unchanged file
// Recipients come from notify.txt beside the script (one address per line; not in this public repo).
// Read-only on the sites: it never changes, moves or deletes a site file.

const ROOT = '/home1/thrypjmy/public_html';
const EXT = ['php', 'phtml', 'php5', 'php7', 'phar', 'inc', 'html', 'htm', 'js', 'mjs', 'css', 'htaccess', 'ini', 'pl', 'py', 'cgi', 'sh', 'svg'];
const SKIP_DIRS = ['.tmb', 'node_modules', '.git', 'cache'];
const UPLOAD_DIRS = ['uploads', 'upload', 'images', 'img', 'media', 'files'];   // PHP here is always reported
const BAD = '/eval\s*\(\s*(base64_decode|gzinflate|gzuncompress|str_rot13|rawurldecode)|assert\s*\(\s*\$_(POST|GET|REQUEST|COOKIE)|' .
            'preg_replace\s*\(\s*[\'"].*\/e[\'"]|\$_(POST|GET|REQUEST|COOKIE)\s*\[[^\]]*\]\s*\(|create_function\s*\(|' .
            '\\\\x[0-9a-f]{2}\\\\x[0-9a-f]{2}\\\\x[0-9a-f]{2}\\\\x[0-9a-f]{2}\\\\x[0-9a-f]{2}|fromCharCode\((\d+,){30}|' .
            'document\.write\(unescape\(|atob\([\'"][A-Za-z0-9+\/=]{200,}/i';

$dir = __DIR__; $mode = $argv[1] ?? '';
if (PHP_SAPI !== 'cli') { http_response_code(404); exit; }

function scan(): array {
  $out = [];
  $it = new RecursiveIteratorIterator(new RecursiveCallbackFilterIterator(
    new RecursiveDirectoryIterator(ROOT, FilesystemIterator::SKIP_DOTS),
    fn($f) => !($f->isDir() && in_array($f->getFilename(), SKIP_DIRS, true)) && !$f->isLink()));
  foreach ($it as $f) {
    if (!$f->isFile()) continue;
    $name = $f->getFilename(); $ext = strtolower(pathinfo($name, PATHINFO_EXTENSION));
    if ($name === '.htaccess' || $name === '.user.ini') $ext = $name === '.htaccess' ? 'htaccess' : 'ini';
    if (!in_array($ext, EXT, true) || $f->getSize() > 8 * 1024 * 1024) continue;
    $p = substr($f->getPathname(), strlen(ROOT) + 1);
    $out[$p] = [hash_file('sha256', $f->getPathname()), $f->getSize(), $f->getMTime()];
  }
  ksort($out); return $out;
}

function flags(string $p): array {
  $f = []; $full = ROOT . '/' . $p; $ext = strtolower(pathinfo($p, PATHINFO_EXTENSION));
  if (in_array($ext, ['php', 'phtml', 'php5', 'php7', 'phar', 'inc'], true))
    foreach (explode('/', strtolower(dirname($p))) as $seg) if (in_array($seg, UPLOAD_DIRS, true)) { $f[] = 'PHP inside an upload folder'; break; }
  $s = @file_get_contents($full, false, null, 0, 2 * 1024 * 1024);
  if ($s !== false && preg_match(BAD, $s, $m)) $f[] = 'looks like malware: "' . substr($m[0], 0, 60) . '"';
  return $f;
}

$base = is_file("$dir/baseline.json") ? json_decode(file_get_contents("$dir/baseline.json"), true) : null;
$now = scan();
if ($mode === '--accept' || $base === null) {
  file_put_contents("$dir/baseline.json", json_encode($now));
  echo date('c') . ' good list saved: ' . count($now) . " code files\n"; exit;
}

$new = array_diff_key($now, $base); $gone = array_diff_key($base, $now); $chg = [];
foreach (array_intersect_key($now, $base) as $p => $v) if ($v[0] !== $base[$p][0]) $chg[$p] = $v;
$lines = []; $danger = 0;
foreach (['NEW' => $new, 'CHANGED' => $chg] as $k => $set) foreach ($set as $p => $v) {
  $fl = flags($p); if ($fl) $danger++;
  $lines[] = ($fl ? '!! ' : '   ') . "$k  $p  (" . date('Y-m-d H:i', $v[2]) . ', ' . $v[1] . ' bytes)' . ($fl ? '  <- ' . implode('; ', $fl) : '');
}
foreach ($gone as $p => $v) $lines[] = "   DELETED  $p";
// Known-bad patterns anywhere, even in files that did not change (catches what was there before the list was made).
if ($mode !== '--report') foreach ($now as $p => $v) if (!isset($new[$p]) && !isset($chg[$p]) && ($fl = flags($p))) { $danger++; $lines[] = "!! UNCHANGED  $p  <- " . implode('; ', $fl); }

$summary = count($new) . ' new, ' . count($chg) . ' changed, ' . count($gone) . ' deleted, ' . $danger . ' look dangerous';
echo date('c') . " $summary\n" . implode("\n", $lines) . "\n";
if ($mode === '--report' || $mode === '--scan') exit;

if ($lines) {
  $to = array_filter(array_map('trim', @file("$dir/notify.txt") ?: []), fn($e) => filter_var($e, FILTER_VALIDATE_EMAIL));
  $subj = ($danger ? 'WARNING: possible hack on your sites' : 'Site files changed') . " ($summary)";
  $body = "The nightly check found code files on the server that changed since yesterday.\n\n" .
    ($danger ? "Lines marked !! look dangerous. Do not edit them; send this email to Claude and the file will be checked and quarantined.\n\n"
             : "If you or Claude changed the sites yesterday, this is expected and nothing needs doing.\nIf nobody changed them, send this email to Claude to check.\n\n") .
    implode("\n", array_slice($lines, 0, 400)) . (count($lines) > 400 ? "\n... and " . (count($lines) - 400) . " more" : '') . "\n";
  if ($to) mail(implode(', ', $to), $subj, $body, "From: Site Watch <info@georgialea.com>\r\nContent-Type: text/plain; charset=utf-8", '-finfo@georgialea.com');
  file_put_contents("$dir/history.log", date('c') . " $summary\n" . implode("\n", $lines) . "\n\n", FILE_APPEND);
}
// Today's files become tomorrow's comparison (dangerous ones are reported again every night until removed).
file_put_contents("$dir/baseline.json", json_encode($now));
