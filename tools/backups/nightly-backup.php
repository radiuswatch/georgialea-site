<?php
/* Nightly backup of the server's data folders (runs from cPanel cron, lives outside public_html).
   studio-data is copied whole; the other folders keep their records (orders, accounts, posts, settings)
   and skip big media files that can be made again. Keeps the last 14 nights in site-backups/nightly/.
   Emails the studio admins if a backup fails or looks wrong. Source: tools/backups/ in the repo. */
declare(strict_types=1);
const H = '/home1/thrypjmy';
const OUT = H . '/site-backups/nightly';
const KEEP = 14;
// folder => [copy everything?, skip files bigger than (bytes)]
const SETS = [
  'studio-data'    => [true, 0],
  'portal-data'    => [false, 5 << 20],
  'clipnow-data'   => [false, 5 << 20],
  'design-uploads' => [false, 5 << 20],
  'security-watch' => [true, 0],
];
const MEDIA = '/\.(mp4|mov|webm|m4a|mp3|wav|png|jpe?g|webp|gif|pdf|zip|tar|gz)$/i';

function fail(string $why): void {
  echo date('c'), " FAILED: $why\n";
  @include_once H . '/public_html/appplanetusa/studio/lib.php';
  if (function_exists('st_mail')) foreach ((array)st_config()['admin_emails'] as $to)
    st_mail($to, 'Server backup failed', "Last night's server backup did not finish.\n\nReason: $why\n\nNothing was lost; the earlier backups are still in site-backups/nightly.");
  exit(1);
}

if (!is_dir(OUT) && !mkdir(OUT, 0700, true)) fail('could not make the backup folder');
$day = date('Y-m-d');
$zipPath = OUT . "/backup-$day.zip"; $tmp = $zipPath . '.part';
@unlink($tmp);
$z = new ZipArchive();
if ($z->open($tmp, ZipArchive::CREATE | ZipArchive::OVERWRITE) !== true) fail('could not start the zip file');
$count = []; $skipped = 0; $bytes = 0;
foreach (SETS as $dir => [$all, $max]) {
  $base = H . "/$dir"; $count[$dir] = 0;
  if (!is_dir($base)) continue;
  $it = new RecursiveIteratorIterator(new RecursiveDirectoryIterator($base, FilesystemIterator::SKIP_DOTS));
  foreach ($it as $f) {
    if (!$f->isFile() || $f->isLink()) continue;
    $p = $f->getPathname(); $sz = $f->getSize();
    if (!$all && ($sz > $max || preg_match(MEDIA, $p))) { $skipped++; continue; }
    if (!$z->addFile($p, $dir . '/' . substr($p, strlen($base) + 1))) fail("could not add $dir file");
    $count[$dir]++; $bytes += $sz;
  }
}
$z->setArchiveComment("Server backup $day: " . json_encode($count) . " skipped media $skipped");
if (!$z->close()) fail('could not finish the zip file');
// Sanity check: the studio's accounts and credit records must be in it.
$chk = new ZipArchive();
if ($chk->open($tmp) !== true || $chk->locateName('studio-data/ledger.jsonl') === false || ($count['studio-data'] ?? 0) < 10) fail('the backup was missing the studio records');
$chk->close();
chmod($tmp, 0600);
rename($tmp, $zipPath);
// Keep the newest KEEP nights.
$all = glob(OUT . '/backup-*.zip') ?: []; sort($all);
foreach (array_slice($all, 0, max(0, count($all) - KEEP)) as $old) unlink($old);
echo date('c'), ' ok ', basename($zipPath), ' ', round(filesize($zipPath) / 1048576, 1), 'MB ', json_encode($count), " skipped $skipped\n";
