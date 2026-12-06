<?php
// Streams a family video for a ticket issued by index.php in the same browser session.
// Refuses direct opening in a tab (Sec-Fetch-Dest: document), so the video URL can't be opened or saved on its own.
session_start();
$t = preg_replace('/[^a-f0-9]/', '', $_GET['t'] ?? '');
$tk = $_SESSION['fv'][$t] ?? null;
session_write_close();
$dest = $_SERVER['HTTP_SEC_FETCH_DEST'] ?? '';
if (!$tk || $tk['exp'] < time() || $dest === 'document' || $dest === 'iframe') { http_response_code(403); exit; }
$base = getenv('FV_BASE') ?: '/home1/thrypjmy/family-videos';
$links = json_decode(@file_get_contents("$base/links.json"), true) ?: [];
$e = $links[$tk['k']] ?? [];
$items = $e['items'] ?? [['file' => $e['file'] ?? '']];
$i = (int)($_GET['i'] ?? 0);
$f = $base . '/' . basename($items[$i]['file'] ?? '');
if (!is_file($f)) { http_response_code(404); exit; }
$size = filesize($f); $start = 0; $end = $size - 1;
header('Content-Type: video/mp4');
header('Content-Disposition: inline');
header('Cache-Control: no-store, private');
header('X-Robots-Tag: noindex, nofollow');
header('X-Content-Type-Options: nosniff');
header('Accept-Ranges: bytes');
if (isset($_SERVER['HTTP_RANGE']) && preg_match('/bytes=(\d*)-(\d*)/', $_SERVER['HTTP_RANGE'], $m)) {
    if ($m[1] === '' && $m[2] !== '') { $start = max(0, $size - (int)$m[2]); }
    else { $start = (int)$m[1]; if ($m[2] !== '') $end = min((int)$m[2], $size - 1); }
    if ($start > $end || $start >= $size) { http_response_code(416); header("Content-Range: bytes */$size"); exit; }
    http_response_code(206);
    header("Content-Range: bytes $start-$end/$size");
}
header('Content-Length: ' . ($end - $start + 1));
@set_time_limit(0);
while (ob_get_level()) ob_end_clean();
$h = fopen($f, 'rb'); fseek($h, $start); $left = $end - $start + 1;
while ($left > 0 && !feof($h) && !connection_aborted()) {
    $buf = fread($h, min(262144, $left)); echo $buf; flush(); $left -= strlen($buf);
}
fclose($h);
