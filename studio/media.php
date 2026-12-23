<?php
/* A finished creation. The job id is long and random, so only people who have the link can open it.
   ?dl=1 downloads it instead of showing it. */
declare(strict_types=1);
require __DIR__ . '/lib.php';
$j = st_job((string)($_GET['id'] ?? ''));
$path = '';
if ($j && $j['status'] === 'done' && empty($j['takedown'])) {   // taken down after a report: the link stops working
  $f = basename((string)$j['file']);
  if (!is_file(ST_PUB . "/$f") && !is_file(st_dir('media') . "/$f")) st_has($f);   // moved to cloud storage: bring it back
  $path = is_file(ST_PUB . "/$f") ? ST_PUB . "/$f" : st_dir('media') . "/$f";   // older creations are in studio-data/media
  if (($j['tool'] ?? '') === 'book' && !empty($_GET['dl']) && st_has($j['id'] . '.zip')) $path = ST_PUB . '/' . basename($j['id']) . '.zip';   // a book downloads as its zip
}
if ($path === '' || !is_file($path)) { http_response_code(404); exit('Not found'); }
$ext = strtolower(pathinfo($path, PATHINFO_EXTENSION));
$type = ['png' => 'image/png', 'jpg' => 'image/jpeg', 'webp' => 'image/webp', 'mp4' => 'video/mp4', 'mp3' => 'audio/mpeg', 'wav' => 'audio/wav', 'zip' => 'application/zip', 'pdf' => 'application/pdf'][$ext] ?? 'application/octet-stream';
$size = filesize($path);
header('Content-Type: ' . $type);
header('Cache-Control: private, max-age=86400');
header('X-Content-Type-Options: nosniff');
header('Accept-Ranges: bytes');
if (!empty($_GET['dl'])) header('Content-Disposition: attachment; filename="spark-' . $j['tool'] . '-' . substr($j['id'], 0, 6) . '.' . $ext . '"');
// Byte ranges, so videos play and seek on iPhone and iPad.
$start = 0; $end = $size - 1;
if (preg_match('/bytes=(\d*)-(\d*)/', (string)($_SERVER['HTTP_RANGE'] ?? ''), $m)) {
  if ($m[1] !== '') { $start = (int)$m[1]; if ($m[2] !== '') $end = min((int)$m[2], $size - 1); }
  elseif ($m[2] !== '') { $start = max(0, $size - (int)$m[2]); }
  if ($start > $end) { http_response_code(416); header("Content-Range: bytes */$size"); exit; }
  http_response_code(206);
  header("Content-Range: bytes $start-$end/$size");
}
header('Content-Length: ' . ($end - $start + 1));
$fh = fopen($path, 'rb'); fseek($fh, $start);
$left = $end - $start + 1;
while ($left > 0 && !feof($fh)) { $chunk = fread($fh, (int)min(65536, $left)); echo $chunk; $left -= strlen($chunk); flush(); }
fclose($fh);
