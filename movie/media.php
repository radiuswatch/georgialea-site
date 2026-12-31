<?php
// Serves an order's preview or delivered movie from the private data folder (supports video seeking).
declare(strict_types=1);
require __DIR__ . '/lib.php';
$key = clean_key($_GET['k'] ?? '');
$kind = in_array($_GET['f'] ?? '', ['movie', 'preview_real', 'coloring', 'poster'], true) ? $_GET['f'] : 'preview';
$paidKind = in_array($kind, ['movie', 'coloring', 'poster'], true); // the movie and its free gifts
$o = load_order($key);
// The movie is public to its link once delivered; before that only the owner's review link (t=) can play it.
if (!$o || ($paidKind && $o['status'] !== 'delivered' && !review_ok($o, (string)($_GET['t'] ?? '')))) { http_response_code(404); exit; }
$f = media_file($key, $kind);
if (!$f) { http_response_code(404); exit; }
$ext = pathinfo($f, PATHINFO_EXTENSION);
$type = ['jpg' => 'image/jpeg', 'png' => 'image/png', 'mp4' => 'video/mp4', 'pdf' => 'application/pdf'][$ext];
$size = filesize($f); $start = 0; $end = $size - 1;
header('X-Robots-Tag: noindex'); header('Cache-Control: private, max-age=3600'); header("Content-Type: $type");
$fn = preg_replace('/[^A-Za-z0-9-]/', '', implode('-', array_column(kids($o), 'name'))) . "-emma-and-bailey-$kind.$ext";
header('Content-Disposition: ' . (isset($_GET['dl']) ? 'attachment' : 'inline') . "; filename=\"$fn\"");
header('Accept-Ranges: bytes');
if (preg_match('/bytes=(\d*)-(\d*)/', $_SERVER['HTTP_RANGE'] ?? '', $m)) {
  if ($m[1] !== '') { $start = (int)$m[1]; if ($m[2] !== '') $end = min((int)$m[2], $size - 1); }
  elseif ($m[2] !== '') $start = max(0, $size - (int)$m[2]);
  if ($start > $end) { http_response_code(416); header("Content-Range: bytes */$size"); exit; }
  http_response_code(206); header("Content-Range: bytes $start-$end/$size");
}
header('Content-Length: ' . ($end - $start + 1));
$fp = fopen($f, 'rb'); fseek($fp, $start); $left = $end - $start + 1;
while ($left > 0 && !feof($fp)) { $chunk = fread($fp, min(1 << 16, $left)); echo $chunk; $left -= strlen($chunk); flush(); }
fclose($fp);
