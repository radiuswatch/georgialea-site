<?php
// Family watch page (doglovers.space/watch/?k=KEY): plays an episode, no download, no share.
// Videos and the key list live OUTSIDE the web root in /home1/thrypjmy/family-videos (links.json + mp4s),
// so the files have no public URL. Each page view gets a session-bound stream ticket (v.php).
session_start();
header('X-Robots-Tag: noindex, nofollow, noarchive');
header('Cache-Control: no-store');
header('Referrer-Policy: no-referrer');
$base = getenv('FV_BASE') ?: '/home1/thrypjmy/family-videos';
$links = json_decode(@file_get_contents("$base/links.json"), true) ?: [];
$k = preg_replace('/[^A-Za-z0-9]/', '', $_GET['k'] ?? '');
if ($k === '' || !isset($links[$k])) { http_response_code(404); echo 'Not found'; exit; }
$t = bin2hex(random_bytes(16));
foreach (($_SESSION['fv'] ?? []) as $x => $v) if ($v['exp'] < time()) unset($_SESSION['fv'][$x]);
$_SESSION['fv'][$t] = ['k' => $k, 'exp' => time() + 6 * 3600];
session_write_close();
$title = htmlspecialchars($links[$k]['title'] ?? 'Emma & Bailey');
?><!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow,noarchive">
<title><?= $title ?></title>
<style>
:root{color-scheme:dark}
body{margin:0;background:#0d1a12;color:#fff;font:16px/1.4 system-ui,-apple-system,sans-serif;
 -webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
main{max-width:480px;margin:0 auto;padding:16px}
h1{font-size:20px;margin:8px 0 14px;text-align:center;color:#ffd65a}
.wrap{position:relative;border-radius:14px;overflow:hidden;background:#000}
video{display:block;width:100%;height:auto;max-height:82vh;-webkit-touch-callout:none}
p{opacity:.75;font-size:14px;text-align:center}
</style></head>
<body oncontextmenu="return false">
<main>
<h1><?= $title ?></h1>
<div class="wrap">
<video src="v.php?t=<?= $t ?>" controls playsinline preload="metadata"
 controlsList="nodownload noremoteplayback noplaybackrate" disablePictureInPicture disableRemotePlayback
 oncontextmenu="return false" ondragstart="return false"></video>
</div>
<p>Made with love for our family. Enjoy watching! 💛</p>
</main>
<script>document.addEventListener('contextmenu',e=>e.preventDefault());document.addEventListener('dragstart',e=>e.preventDefault());</script>
</body></html>
