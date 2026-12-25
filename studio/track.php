<?php
/* Visitor counter beacon (Joseph, 2026-12-21: "add site visitor tracking to the studio admin card"). Same cookie-free design as the
 * movie site and the App Planet stores: a visitor is counted once a day by a salted hash of day + IP + browser, so nothing stored can
 * name a person. Stores studio-data/stats/<YYYY-MM-DD>.json: u (visitor hashes), v (page views), src (where visitors came from),
 * host (which address they used). Read by the App Planet admin's Studio tab. Always answers 204. */
declare(strict_types=1);
http_response_code(204);
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') exit;
$ua = substr((string)($_SERVER['HTTP_USER_AGENT'] ?? ''), 0, 400);
if ($ua === '' || preg_match('/bot|crawl|spider|slurp|preview|fetch|monitor|headless|lighthouse|curl|wget|python|scrapy|httpclient|facebookexternalhit|whatsapp|telegram|discord|skype|embedly|uptime|pingdom/i', $ua)) exit;
$in = json_decode((string)file_get_contents('php://input', false, null, 0, 2000), true);
$ev = is_array($in) ? (string)($in['e'] ?? '') : '';
if (!in_array($ev, ['view', 'pview', 'pcopy'], true)) exit;   // pview / pcopy: the Claude plugin page (2026-12-25)

function sst_source(string $tag, string $ref): string {
  $tag = strtolower(preg_replace('/[^a-z0-9]/i', '', $tag));
  $alias = ['fb' => 'facebook', 'ig' => 'instagram', 'tt' => 'tiktok', 'yt' => 'youtube', 'twitter' => 'x', 'link' => 'direct'];
  $tag = $alias[$tag] ?? $tag;
  $known = ['google', 'bing', 'yahoo', 'duckduckgo', 'facebook', 'instagram', 'tiktok', 'youtube', 'x', 'linkedin', 'pinterest', 'snapchat', 'reddit', 'email', 'direct', 'claude', 'chatgpt'];
  if ($tag !== '' && in_array($tag, $known, true)) return $tag;
  $host = preg_replace('/^(www|m|l|lm|mobile)\./', '', strtolower((string)parse_url($ref, PHP_URL_HOST)));
  if ($host === '' || $host === 'sparkstudiosai.com') return 'direct';
  $map = ['google' => '/(^|\.)google\./', 'bing' => '/(^|\.)bing\.com$/', 'yahoo' => '/yahoo\./', 'duckduckgo' => '/duckduckgo\.com$/',
    'facebook' => '/facebook\.com$|fb\.me$|fb\.com$/', 'instagram' => '/instagram\.com$/', 'tiktok' => '/tiktok\.com$/', 'youtube' => '/youtube\.com$|youtu\.be$/',
    'x' => '/(^|\.)(x|twitter)\.com$|t\.co$/', 'linkedin' => '/linkedin\.com$|lnkd\.in$/', 'pinterest' => '/pinterest\./', 'snapchat' => '/snapchat\.com$/',
    'reddit' => '/reddit\.com$/', 'email' => '/mail\.|outlook\.|proton/', 'claude' => '/claude\.ai$/', 'chatgpt' => '/chatgpt\.com$|openai\.com$/'];
  foreach ($map as $k => $re) if (preg_match($re, $host)) return $k;
  return 'site:' . substr($host, 0, 60);
}

$dir = (getenv('STUDIO_HOME') ?: dirname(__DIR__, 3)) . '/studio-data/stats';
if (!is_dir($dir)) @mkdir($dir, 0750, true);
$sf = "$dir/salt.txt"; if (!is_file($sf)) { @file_put_contents($sf, bin2hex(random_bytes(16))); @chmod($sf, 0640); }
$day = gmdate('Y-m-d');
$who = substr(hash('sha256', $day . '|' . ($_SERVER['REMOTE_ADDR'] ?? '') . '|' . $ua . '|' . trim((string)@file_get_contents($sf))), 0, 16);
$h = @fopen("$dir/$day.json", 'c+'); if (!$h) exit;
flock($h, LOCK_EX);
$j = json_decode(stream_get_contents($h) ?: '{}', true); if (!is_array($j)) $j = [];
if ($ev !== 'view') {   // plugin page: views, unique visitors, where they came from, and clicks on "Copy" for the connector address
  $p = $j['plug'] ?? [];
  if ($ev === 'pcopy') $p['copy'] = ($p['copy'] ?? 0) + 1;
  else {
    $p['v'] = ($p['v'] ?? 0) + 1;
    if (empty($p['u'][$who]) && count($p['u'] ?? []) < 20000) { $p['u'][$who] = 1;
      $src = sst_source((string)($in['s'] ?? ''), (string)($in['r'] ?? '')); $p['src'][$src] = ($p['src'][$src] ?? 0) + 1; }
  }
  $j['plug'] = $p;
  ftruncate($h, 0); rewind($h); fwrite($h, json_encode($j, JSON_UNESCAPED_SLASHES)); fflush($h); flock($h, LOCK_UN); fclose($h); exit;
}
$j['v'] = ($j['v'] ?? 0) + 1;
if (empty($j['u'][$who]) && count($j['u'] ?? []) < 50000) {
  $j['u'][$who] = 1;
  $src = sst_source((string)($in['s'] ?? ''), (string)($in['r'] ?? '')); $j['src'][$src] = ($j['src'][$src] ?? 0) + 1;
  $ad = substr(preg_replace('/[^a-z0-9-]/', '', strtolower((string)($in['a'] ?? ''))), 0, 40);   // which ad/account (2026-12-22)
  if ($ad !== '' && (isset($j['ad'][$ad]) || count($j['ad'] ?? []) < 500)) $j['ad'][$ad] = ($j['ad'][$ad] ?? 0) + 1;
  $host = preg_match('/sparkstudiosai\.com$/i', $_SERVER['HTTP_HOST'] ?? '') ? 'sparkstudiosai.com' : 'appplanetusa.com/studio';
  $j['host'][$host] = ($j['host'][$host] ?? 0) + 1;
}
ftruncate($h, 0); rewind($h); fwrite($h, json_encode($j, JSON_UNESCAPED_SLASHES)); fflush($h); flock($h, LOCK_UN); fclose($h);
