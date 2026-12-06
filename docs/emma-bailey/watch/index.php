<?php
// Family watch page (doglovers.space/watch/?k=KEY): plays episodes, no download, no share.
// Videos and the key list live OUTSIDE the web root in /home1/thrypjmy/family-videos (links.json + mp4s),
// so the files have no public URL. Each page view gets a session-bound stream ticket (v.php).
// links.json: {"KEY": {"title": "...", "file": "x.mp4"}}  or  {"KEY": {"title": "...", "items": [{"file","title"}, ...]}}
session_start();
header('X-Robots-Tag: noindex, nofollow, noarchive');
header('Cache-Control: no-store');
header('Referrer-Policy: no-referrer');
$base = getenv('FV_BASE') ?: '/home1/thrypjmy/family-videos';
$links = json_decode(@file_get_contents("$base/links.json"), true) ?: [];
$k = preg_replace('/[^A-Za-z0-9]/', '', $_GET['k'] ?? '');
if ($k === '' || !isset($links[$k])) { http_response_code(404); echo 'Not found'; exit; }
$e = $links[$k];
$items = $e['items'] ?? [['file' => $e['file'] ?? '', 'title' => $e['title'] ?? '']];
$t = bin2hex(random_bytes(16));
foreach (($_SESSION['fv'] ?? []) as $x => $v) if ($v['exp'] < time()) unset($_SESSION['fv'][$x]);
$_SESSION['fv'][$t] = ['k' => $k, 'exp' => time() + 8 * 3600];
session_write_close();
$h = fn($s) => htmlspecialchars((string)$s, ENT_QUOTES);
$title = $h($e['title'] ?? 'Emma & Bailey');
$list = array_map(fn($i, $it) => ['src' => "v.php?t=$t&i=$i", 'title' => (string)($it['title'] ?? 'Episode ' . ($i + 1))],
    array_keys($items), $items);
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
h1{font-size:20px;margin:8px 0 4px;text-align:center;color:#ffd65a}
#now{text-align:center;margin:0 0 12px;font-size:15px;opacity:.9;min-height:1.4em}
.wrap{position:relative;border-radius:14px;overflow:hidden;background:#000}
video{display:block;width:100%;height:auto;max-height:78vh;-webkit-touch-callout:none}
.list{display:flex;flex-direction:column;gap:8px;margin-top:14px}
button{font:inherit;color:#fff;background:#1d3325;border:1px solid #2f5a3e;border-radius:12px;padding:12px 14px;text-align:left;cursor:pointer}
button.on{background:#2f5a3e;border-color:#ffd65a}
button.all{background:#ffd65a;color:#1a1300;font-weight:700;text-align:center;border-color:#ffd65a}
p{opacity:.75;font-size:14px;text-align:center}
</style></head>
<body oncontextmenu="return false">
<main>
<h1><?= $title ?></h1>
<div id="now"></div>
<div class="wrap">
<video id="v" controls playsinline preload="metadata"
 controlsList="nodownload noremoteplayback noplaybackrate" disablePictureInPicture disableRemotePlayback
 oncontextmenu="return false" ondragstart="return false"></video>
</div>
<div class="list" id="list"></div>
<p>Made with love for our family. Enjoy watching! 💛</p>
</main>
<script>
const L=<?= json_encode($list, JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT) ?>;
const v=document.getElementById('v'),now=document.getElementById('now'),box=document.getElementById('list');
let cur=0,all=false;const btns=[];
function load(i,play){cur=i;v.src=L[i].src;now.textContent=(all&&L.length>1?'Full show · ':'')+L[i].title;
 btns.forEach((b,j)=>b.classList.toggle('on',j===i));if(play)v.play().catch(()=>{});}
if(L.length>1){const a=document.createElement('button');a.className='all';a.textContent='▶ Play the full show (all '+L.length+' episodes)';
 a.onclick=()=>{all=true;load(0,true);window.scrollTo({top:0,behavior:'smooth'});};box.appendChild(a);}
L.forEach((it,i)=>{const b=document.createElement('button');b.textContent='▶ '+it.title;
 b.onclick=()=>{all=false;load(i,true);window.scrollTo({top:0,behavior:'smooth'});};box.appendChild(b);btns.push(b);});
if(L.length<2)box.style.display='none';
v.addEventListener('ended',()=>{if(all&&cur<L.length-1)load(cur+1,true);});
load(0,false);
document.addEventListener('contextmenu',e=>e.preventDefault());document.addEventListener('dragstart',e=>e.preventDefault());
</script>
</body></html>
