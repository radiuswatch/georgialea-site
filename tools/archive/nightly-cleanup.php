<?php
/* Nightly cleanup with a saved copy of everything (Joseph, 2026-12-26: "I want to save a copy of everything not just delete
 * it and a nightly clean up would be great"). Runs from cPanel cron at 3:17 am, after the 2:37 backup:
 *   php nightly-cleanup.php          (add --dry to print what it would do and change nothing)
 * 1. Posting library (portal-data/creators): a video or picture whose posts have all gone out (or failed/were removed) and
 *    whose last post date is 14+ days ago, and files no post or library entry uses that are 14+ days old, are copied to
 *    the private cloud archive, checked, then removed. archived.json lists them; the poster brings one back by itself if
 *    it is booked again.
 * 2. Nightly backup zips (site-backups/nightly): every zip is copied to the archive, so nights older than 14 that the
 *    backup job removes are still kept.
 * 3. Older one-off backups (site-backups/<name>, 30+ days since their newest file): copied, checked, removed.
 * A file is only removed after the archive holds a copy of the same size. Emails the owner if anything fails.
 * Source: tools/archive/ in the repo (deployed to /home1/thrypjmy/backup-jobs/). */
declare(strict_types=1);
if (PHP_SAPI !== 'cli' && !defined('AR_RUN_NOW')) { http_response_code(404); exit; }
require __DIR__ . '/archive-lib.php';
const H = '/home1/thrypjmy';
const MEDIA_DIR = H . '/portal-data/creators';
const POSTS = H . '/portal-data/creators.json';
const INDEX = H . '/portal-data/archived.json';
const DAYS_MEDIA = 2;     // posted files: 2 days after their last post (was 14; Joseph 2026-12-31: the plan kept filling)
const DAYS_UNUSED = 3;    // files no post or library entry uses
const DAYS_BACKUP = 30;
const DONE_STATUSES = ['posted', 'failed', 'rejected', 'deleted', 'cancelled'];

$dry = in_array('--dry', $argv, true);
$log = []; $bad = []; $freed = 0; $saved = 0;
$say = function (string $s) use (&$log) { $log[] = $s; };

/** Files the posting library still needs, and the last post date of files only used by finished posts. */
function media_use(): array {
  $D = json_decode((string)file_get_contents(POSTS), true);
  if (!is_array($D) || !isset($D['posts'], $D['media'])) throw new RuntimeException('could not read the posts list');
  $need = []; $last = []; $known = []; $handed = [];
  foreach ($D['media'] as $m) if (!empty($m['stored'])) $known[basename($m['stored'])] = 1;
  foreach ($D['posts'] as $p) {
    $final = in_array($p['status'] ?? '', DONE_STATUSES, true);
    foreach ((array)($p['media'] ?? []) as $mid) {
      $st = basename((string)($D['media'][$mid]['stored'] ?? '')); if ($st === '') continue;
      // a booked post the posting service already holds a copy of does not need ours (the poster restores it if it must resend)
      if (!$final && (!empty($p['up_job']) || !empty($p['yt_id']))) $handed[$st] = 1;
      elseif (!$final) $need[$st] = 1;
      else $last[$st] = max($last[$st] ?? '', (string)($p['date'] ?? ''));
    }
  }
  return [$need, $last, $known, $handed];
}

// 1. Posting library
try {
  [$need, $last, $known, $handed] = media_use();
  $cut = date('Y-m-d', time() - DAYS_MEDIA * 86400);
  $index = json_decode((string)@file_get_contents(INDEX), true) ?: [];
  foreach (scandir(MEDIA_DIR) as $f) {
    $path = MEDIA_DIR . "/$f";
    if ($f[0] === '.' || !is_file($path) || isset($need[$f])) continue;
    if (isset($handed[$f])) $why = 'booked, the posting service holds a copy';
    elseif (isset($last[$f])) { if ($last[$f] === '' || $last[$f] > $cut) continue; $why = 'posted ' . $last[$f]; }
    elseif (!isset($known[$f]) && filemtime($path) < time() - DAYS_UNUSED * 86400) $why = 'unused';
    else continue;
    $n = filesize($path); $key = "portal-creators/$f";
    if ($dry) { $say("would archive $f (" . round($n / 1048576, 1) . " MB, $why)"); $freed += $n; continue; }
    if (!ar_save($path, $key)) { $bad[] = "could not archive $f"; continue; }
    [$need2] = media_use();                       // a post may have been booked while we copied
    if (isset($need2[$f])) continue;
    $index[$f] = ['key' => $key, 'size' => $n, 'archived' => date('c'), 'why' => $why];
    file_put_contents(INDEX . '.tmp', json_encode($index, JSON_PRETTY_PRINT)); rename(INDEX . '.tmp', INDEX);
    if (unlink($path)) { $freed += $n; $saved++; }
  }
} catch (Throwable $e) { $bad[] = 'posting library: ' . $e->getMessage(); }

// 2. Nightly backup zips: keep a copy of every night
foreach (glob(H . '/site-backups/nightly/backup-*.zip') ?: [] as $z) {
  if ($dry) { $say('would copy ' . basename($z)); continue; }
  if (!ar_save($z, 'nightly/' . basename($z))) $bad[] = 'could not archive ' . basename($z);
}

// 3. Older one-off backups
foreach (glob(H . '/site-backups/*', GLOB_ONLYDIR) ?: [] as $dir) {
  $name = basename($dir); if ($name === 'nightly') continue;
  $files = []; $newest = 0;
  foreach (new RecursiveIteratorIterator(new RecursiveDirectoryIterator($dir, FilesystemIterator::SKIP_DOTS)) as $x)
    if ($x->isFile() && !$x->isLink()) { $files[] = $x->getPathname(); $newest = max($newest, $x->getMTime()); }
  if (!$files || $newest > time() - DAYS_BACKUP * 86400) continue;
  $sz = array_sum(array_map('filesize', $files));
  if ($dry) { $say("would archive backup $name (" . count($files) . ' files, ' . round($sz / 1048576, 1) . ' MB)'); $freed += $sz; continue; }
  $ok = true;
  foreach ($files as $p) if (!ar_save($p, "site-backups/$name/" . substr($p, strlen($dir) + 1))) { $ok = false; $bad[] = "could not archive backup $name"; break; }
  if (!$ok) continue;
  foreach ($files as $p) { $freed += filesize($p); unlink($p); }
  $dirs = iterator_to_array(new RecursiveIteratorIterator(new RecursiveDirectoryIterator($dir, FilesystemIterator::SKIP_DOTS), RecursiveIteratorIterator::CHILD_FIRST));
  foreach ($dirs as $x) if ($x->isDir()) @rmdir($x->getPathname());
  @rmdir($dir); $saved += count($files);
}

$sum = date('c') . ($dry ? ' DRY' : '') . ' freed ' . round($freed / 1048576) . " MB, archived $saved files" . ($bad ? ', problems: ' . implode('; ', array_slice($bad, 0, 5)) : '');
foreach ($log as $l) echo $l, "\n";
echo $sum, "\n";
if ($bad && !$dry) {
  $cfg = ar_keys();
  @include_once H . '/public_html/appplanetusa/studio/lib.php';
  if (function_exists('st_mail')) foreach ((array)($cfg['admin_emails'] ?? []) as $to)
    st_mail((string)$to, 'Nightly cleanup: some files were not archived', "Last night's cleanup could not save a copy of some files, so it left them on the server (nothing was lost).\n\n" . implode("\n", array_slice($bad, 0, 20)));
}
