<?php
// Posting agent for the AI creators (Joseph, 2026-11-30: "an agent dedicated to post all content at the right day and time").
// Every APPROVED post in Admin → Creators is sent to Upload-Post (api.upload-post.com), which publishes it to the creator's
// Instagram / TikTok at the post's date and time (America/New_York). The agent then checks the result and marks the post
// Posted (with the links) or "Needs attention" (with the reason, also shown on Today).
// Runs: from cron every 5 minutes (php creator-poster.php) and right after a post is approved. Web requests get a 404.
// Settings + log: portal-data/upload-post.json (API key pasted by Joseph in Admin → Creators → Posting Agent; never in chat).
// Each creator = one Upload-Post profile ("user"), where Joseph connects that creator's Instagram + TikTok himself.
require_once __DIR__ . '/lib.php';
require_once __DIR__ . '/creators.php';
require_once __DIR__ . '/youtube.php';
if (PHP_SAPI !== 'cli' && basename($_SERVER['SCRIPT_FILENAME'] ?? '') === 'creator-poster.php') { http_response_code(404); exit; }

function up_api(): string { return getenv('UPLOAD_POST_BASE') ?: 'https://api.upload-post.com/api'; }   // env override only for local tests
const UP_TZ = 'America/New_York';

/** Settings. With no key of its own, the agent uses ClipNow Studio's Upload-Post account (key in clipnow-data/config.json,
 *  read on the server only, never shown). Creator profiles are named creator_<id>; ClipNow members' profiles are cn_…. */
function up_cfg(): array {
  $c = store_read('upload-post') + ['key' => '', 'on' => false, 'profiles' => [], 'log' => []]; $c['key_from'] = $c['key'] !== '' ? 'own' : '';
  if ($c['key'] === '') { $cn = json_decode((string)@file_get_contents(clipnow_data_dir() . '/config.json'), true);
    if (!empty($cn['uploadpost_key'])) { $c['key'] = (string)$cn['uploadpost_key']; $c['key_from'] = 'clipnow'; } }
  return $c;
}
function up_log(string $what): void {
  store_update('upload-post', function (&$d) use ($what) { $d['log'] = array_slice(array_merge($d['log'] ?? [], [['at' => date('c'), 'what' => $what]]), -80); });
}
function up_profile(array $cfg, string $cid): string { $p = $cfg['profiles'][$cid] ?? ''; return $p !== '' ? $p : 'creator_' . $cid; }

/** One HTTP call. $fields: array of [name, value] pairs (value may be a CURLFile). Returns [status, decoded body or null, raw]. */
function up_http(string $method, string $path, string $key, array $fields = [], array $headers = [], ?array $json = null): array {
  if (!function_exists('curl_init')) return [0, null, 'curl missing'];
  $ch = curl_init(up_api() . $path);
  $h = array_merge(['Authorization: Apikey ' . $key, 'Accept: application/json'], $headers);
  curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 110, CURLOPT_CONNECTTIMEOUT => 15, CURLOPT_CUSTOMREQUEST => $method, CURLOPT_HTTPHEADER => $h]);
  if ($json !== null) { $h[] = 'Content-Type: application/json'; curl_setopt($ch, CURLOPT_HTTPHEADER, $h); curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($json)); }
  if ($fields) {   // multipart built by hand: the API needs repeated keys (platform[], photos[]), which curl's array form can't send
    $bd = '----apu' . bin2hex(random_bytes(8)); $body = '';
    foreach ($fields as [$k, $v]) {
      $body .= "--$bd\r\nContent-Disposition: form-data; name=\"$k\"";
      if ($v instanceof CURLFile) { $fn = $v->getFilename(); $ext = strtolower(pathinfo($fn, PATHINFO_EXTENSION));
        $mt = ['jpg' => 'image/jpeg', 'jpeg' => 'image/jpeg', 'png' => 'image/png', 'webp' => 'image/webp', 'mp4' => 'video/mp4', 'mov' => 'video/quicktime'][$ext] ?? 'application/octet-stream';
        $body .= '; filename="' . basename($fn) . "\"\r\nContent-Type: $mt\r\n\r\n" . file_get_contents($fn) . "\r\n"; }
      else $body .= "\r\n\r\n" . $v . "\r\n";
    }
    $body .= "--$bd--\r\n";
    $h[] = 'Content-Type: multipart/form-data; boundary=' . $bd;
    curl_setopt($ch, CURLOPT_HTTPHEADER, $h); curl_setopt($ch, CURLOPT_POSTFIELDS, $body);
  }
  $raw = curl_exec($ch); $st = (int)curl_getinfo($ch, CURLINFO_RESPONSE_CODE); $err = curl_error($ch); curl_close($ch);
  if ($raw === false) return [0, null, $err];
  return [$st, json_decode((string)$raw, true), (string)$raw];
}

/** A TikTok photo title that fits: TikTok counts an emoji (and other symbols outside the basic set) as 2 characters,
 *  so a plain character cut could still be refused (Joseph, 2026-12-01: 91 > 90). Cuts at a word, never mid-emoji. */
function up_tt_title(string $s, int $max): string {
  $w = fn($ch) => (($o = mb_ord($ch)) > 0xFFFF || ($o >= 0x2190 && $o <= 0x2BFF) || $o === 0xFE0F || $o === 0x200D) ? 2 : 1;
  $total = 0; foreach (mb_str_split($s) as $ch) $total += $w($ch);
  if ($total <= $max) return $s;
  $out = ''; $n = 0;
  foreach (mb_str_split($s) as $ch) { if ($n + $w($ch) > $max - 1) break; $out .= $ch; $n += $w($ch); }
  $cut = preg_replace('/\s+\S*$/u', '', $out);   // back to the last whole word
  return rtrim(($cut !== '' ? $cut : $out), " ,.;:-") . '…';
}

/** A library file the nightly cleanup moved to the private archive is brought back when a post needs it again. */
function cr_unarchive(string $path): bool {
  $lib = '/home1/thrypjmy/backup-jobs/archive-lib.php';
  $idx = json_decode((string)@file_get_contents('/home1/thrypjmy/portal-data/archived.json'), true) ?: [];
  $f = basename($path); if (!isset($idx[$f]) || !is_file($lib)) return false;
  require_once $lib;
  return ar_restore($idx[$f]['key'], $path);
}

/** Send one approved post. Returns ['ok' => bool, 'job' => ..., 'req' => ..., 'msg' => ...]. */
function up_send(array $cfg, array $p, array $D, bool $now): array {
  $files = []; $video = null;
  foreach ($p['media'] ?? [] as $mid) { $m = $D['media'][$mid] ?? null; if (!$m) continue;
    $path = cr_dir() . '/' . basename($m['stored']); if (!is_file($path) && !cr_unarchive($path)) continue;
    if ($m['kind'] === 'video' && !$video) $video = $path; elseif ($m['kind'] === 'image') $files[] = $path; }
  if (!$video && !$files) return ['ok' => false, 'msg' => 'No photo or video file found for this post.'];
  $cap = (string)$p['caption']; $first = trim(strtok($cap, "\n")) ?: $cap;
  $f = [['user', up_profile($cfg, $p['creator'])]];
  if (in_array('yt', $p['platforms'], true) && !$video) return ['ok' => false, 'msg' => 'YouTube takes videos only: add a video or untick YouTube.'];
  foreach ($p['platforms'] as $pl) $f[] = ['platform[]', ['ig' => 'instagram', 'tt' => 'tiktok', 'yt' => 'youtube', 'fb' => 'facebook', 'x' => 'x'][$pl] ?? $pl];
  if (in_array('fb', $p['platforms'], true)) {   // Facebook Page (Joseph, 2026-12-07: "add facebook to the creators connections")
    $pg = up_fb_page($cfg, $p['creator']); if ($pg === '') return ['ok' => false, 'msg' => 'Facebook: no Page is connected for this creator in Upload-Post. Use Connect Accounts, or untick Facebook.'];
    $f[] = ['facebook_page_id', $pg];   // photos: the full caption goes out as the post text (title)
    if ($video) { $f[] = ['facebook_media_type', 'VIDEO'];   // normal Page video: any shape and length (Reels must be 9:16 and under 90 s)
      $f[] = ['facebook_title', up_tt_title(trim(preg_replace('/#\S+/u', '', $first)) ?: $first, 100)]; $f[] = ['facebook_description', cut($cap, 5000)]; }
  }
  $f[] = ['title', $cap]; $f[] = ['external_id', 'apu-creator-' . $p['id']];
  if (in_array('x', $p['platforms'], true)) {   // X (Spark Studios, 2026-12-26): one post up to 280 characters. Upload-Post strips links on X
    // (and bills a post with a link at about 13x), so links are taken out here; the X profile carries the website. Long text would
    // otherwise become a thread, so the text is cut to fit one post: the first paragraph, then hashtags while they fit.
    $plain = trim(preg_replace(['~https?://\S+~u', '~\bwww\.\S+~u', '~\b[a-z0-9-]+\.(com|vip|ai|net|org|io|co)(/\S*)?~iu', '/[ \t]+/u'], ['', '', '', ' '], $cap));
    $paras = array_values(array_filter(array_map('trim', preg_split('/\n\s*\n/u', $plain)), fn($x) => $x !== ''));
    $tags = []; preg_match_all('/#[\p{L}\p{N}_]+/u', $plain, $m); foreach ($m[0] as $t) $tags[strtolower($t)] = $t;
    $body = trim(preg_replace('/(\s*#[\p{L}\p{N}_]+)+\s*$/u', '', $paras[0] ?? $plain));
    if (!preg_match('/^#ad\b/i', $body) && isset($tags['#ad'])) $body = '#ad ' . $body;   // the ad label stays first
    if (mb_strlen($body) > 270) $body = rtrim(mb_substr($body, 0, 268)) . '…';
    foreach ($tags as $k => $t) { if ($k === '#ad' && preg_match('/^#ad\b/i', $body)) continue; if (mb_strlen($body . ' ' . $t) <= 270) $body .= ' ' . $t; }
    $f[] = ['x_title', $body]; $f[] = ['x_long_text_as_post', 'true'];
  }
  if (empty($p['yt_no_ai'])) $f[] = ['is_ai_generated', 'true'];   // yt_no_ai: animated kids' Shorts, no AI label (Joseph 2026-12-10). AI label on Instagram ("AI info") and TikTok ("AI-generated")
  if (in_array($p['type'], ['clipnow', 'product'], true)) { $f[] = ['brand_organic_toggle', 'true']; }   // promoting our own business (ClipNow / own product)
  if (in_array('tt', $p['platforms'], true)) {   // TikTok (2026-12-04, 15 posts restricted): its own AI label, and "Disclose post content" on for every ad
    $f[] = ['tiktok_is_ai_generated', 'true'];
    if ($p['type'] !== 'content') {   // Upload-Post docs: with disclose_commercial send your_brand and/or branded_content too, or TikTok doesn't publish
      $f[] = ['disclose_commercial', 'true'];
      $f[] = $p['type'] === 'affiliate' ? ['branded_content', 'true'] : ['your_brand', 'true'];
    }
  }
  if ($p['type'] === 'affiliate') { $f[] = ['paid_partnership', 'true']; }
  if (!$now) { $f[] = ['scheduled_date', $p['date'] . 'T' . ($p['time'] ?: '09:00') . ':00']; $f[] = ['timezone', UP_TZ]; }
  if ($video) { $f[] = ['video', new CURLFile($video)]; $f[] = ['privacy_level', 'PUBLIC_TO_EVERYONE']; $path = '/upload'; }
  else {
    foreach (array_slice($files, 0, 10) as $x) $f[] = ['photos[]', new CURLFile($x)];
    if (in_array('tt', $p['platforms'], true)) { $f[] = ['tiktok_title', up_tt_title($first, 90)]; $f[] = ['tiktok_description', cut($cap, 4000)]; $f[] = ['auto_add_music', 'true']; }
    $path = '/upload_photos';
  }
  if ($video && in_array('yt', $p['platforms'], true)) {   // YouTube (2026-12-04): short title from the first line, full caption as description, public, AI disclosure on
    $f[] = ['youtube_title', up_tt_title(trim(preg_replace('/#\S+/u', '', $first)) ?: $first, 100)]; $f[] = ['youtube_description', cut($cap, 4900)];
    $f[] = ['privacyStatus', !empty($p['yt_private']) ? 'private' : 'public']; if (empty($p['yt_no_ai'])) $f[] = ['containsSyntheticMedia', 'true'];   // YouTube's label is for realistic content; cartoons skip it. yt_private: uploaded Private (Joseph 2026-12-10, Episode 1 waits for Amazon)
    if (!empty($p['yt_thumb'])) $f[] = ['thumbnail_url', (string)$p['yt_thumb']];
    if (!empty($p['yt_playlist'])) $f[] = ['youtube_playlist_id', (string)$p['yt_playlist']];
    if (!empty($p['yt_kids'])) $f[] = ['selfDeclaredMadeForKids', 'true'];   // kids' Shorts (Joseph 2026-12-10: "Made for kids", COPPA)
  }
  // A post that timed out keeps the key of its first try, so Upload-Post can't schedule it twice (2026-12-02).
  $sig = md5($p['caption'] . $p['date'] . $p['time'] . implode(',', $p['media']) . implode(',', $p['platforms']));   // the post's content; an edit gets a fresh key
  $idem = !empty($p['up_idem']) && ($p['up_sig'] ?? '') === $sig ? (string)$p['up_idem'] : 'apu-' . $p['id'] . '-' . substr(md5($p['caption'] . $p['date'] . $p['time'] . implode(',', $p['media']) . implode(',', $p['platforms']) . count($p['log'] ?? [])), 0, 12);
  [$st, $j, $raw] = up_http('POST', $path, $cfg['key'], $f, ['Idempotency-Key: ' . $idem]);
  if ($st >= 200 && $st < 300 && is_array($j) && ($j['success'] ?? true) !== false)
    return ['ok' => true, 'job' => (string)($j['job_id'] ?? ''), 'req' => (string)($j['request_id'] ?? ''), 'msg' => $now ? 'Sent to post now' : 'Scheduled with Upload-Post for ' . $p['date'] . ' ' . ($p['time'] ?: '09:00')];
  $why = is_array($j) ? (string)($j['message'] ?? $j['error'] ?? '') : '';
  return ['ok' => false, 'st' => $st, 'idem' => $idem, 'sig' => $sig, 'msg' => 'Upload-Post refused it (' . $st . ')' . ($why ? ': ' . cut($why, 200) : ($st === 0 ? ': ' . cut($raw, 120) : ''))];
}

/** Read Upload-Post's status for a sent post. Returns null while still waiting, or ['done' => bool, 'urls' => [...], 'msg' => ...]. */
function up_result(array $cfg, array $p): ?array {
  $q = !empty($p['up_job']) ? 'job_id=' . rawurlencode($p['up_job']) : (!empty($p['up_req']) ? 'request_id=' . rawurlencode($p['up_req']) : '');
  if ($q === '') return ['done' => false, 'urls' => [], 'msg' => 'Upload-Post gave no tracking id; check the post on the accounts.'];
  [$st, $j] = up_http('GET', '/uploadposts/status?' . $q, $cfg['key']);
  if (!is_array($j)) return null;
  $s = $j['status'] ?? ''; if (in_array($s, ['pending', 'queued', 'processing', 'in_progress'], true)) return null;
  $urls = []; $bad = [];
  foreach (($j['results'] ?? []) as $r) {
    $pl = $r['platform'] ?? '?';
    if (!empty($r['post_url'])) $urls[$pl] = (string)$r['post_url'];
    if (!empty($r['skipped'])) $bad[] = ucfirst($pl) . ' is not connected for this creator in Upload-Post';
    elseif (in_array($r['status'] ?? '', ['failed'], true) || ($r['success'] ?? true) === false) $bad[] = ucfirst($pl) . ': ' . cut((string)($r['message'] ?? $r['error'] ?? 'failed'), 160);
    if (!empty($r['fallback_to_inbox'])) $bad[] = 'TikTok put it in the drafts inbox (daily limit): open TikTok and post it from drafts';
  }
  if ($s === 'not_found') $bad[] = 'Upload-Post has no record of this post';
  if ($s === 'completed' && !$bad) return ['done' => true, 'urls' => $urls, 'msg' => 'Posted'];
  return ['done' => false, 'urls' => $urls, 'msg' => implode('. ', $bad ?: [cut((string)($j['message'] ?? 'Posting failed'), 200)])];
}

/** Cancel a post that Upload-Post is holding (when it is edited, sent back to Draft or deleted). */
function up_cancel(array $p): bool {
  if (!empty($p['yt_direct']) && ($p['status'] ?? '') === 'scheduled') {   // direct YouTube: remove the upload only while it's still private (not live yet)
    $v = yt_video_status((string)($p['yt_id'] ?? '')); if (!$v) return true;
    if (($v['privacy'] ?? '') === 'private' && yt_video_delete((string)$p['yt_id'])) { up_log('Removed the scheduled YouTube upload of ' . $p['id']); return true; }
    up_log('Could not remove the YouTube upload of ' . $p['id']); return false;
  }
  $cfg = up_cfg(); if (empty($p['up_job']) || $cfg['key'] === '' || ($p['status'] ?? '') !== 'scheduled') return false;
  [$st] = up_http('DELETE', '/uploadposts/schedule/' . rawurlencode($p['up_job']), $cfg['key']);
  up_log(($st >= 200 && $st < 300 ? 'Cancelled' : 'Could not cancel (' . $st . ')') . ' the scheduled post ' . $p['id'] . ' (' . ($p['creator'] ?? '') . ')');
  return $st >= 200 && $st < 300;
}

function up_set(string $pid, array $chg, string $expect): void {
  store_update('creators', function (&$d) use ($pid, $chg, $expect) {
    if (!isset($d['posts'][$pid]) || $d['posts'][$pid]['status'] !== $expect) return;   // changed meanwhile: leave it
    $d['posts'][$pid] = array_merge($d['posts'][$pid], $chg);
    $d['posts'][$pid]['log'][] = ['at' => date('c'), 'what' => 'Agent: ' . ($chg['agent_msg'] ?? ($chg['status'] ?? ''))];
  });
}

/** Add a posted YouTube video to a playlist after it goes live (2026-12-16, Joseph: "create a playlist for the 12 days of Christmas").
 *  For posts already booked at Upload-Post (yt_playlist only works when sending): set 'yt_playlist_add' => playlist id on the post.
 *  Marks 'yt_pl_done' once added; gives up after 5 tries. */
function up_pl_add(array $cfg, array $p): void {
  $pl = (string)($p['yt_playlist_add'] ?? ''); $u = (string)($p['urls']['youtube'] ?? '');
  if ($pl === '' || !empty($p['yt_pl_done']) || !preg_match('~(?:v=|youtu\.be/|shorts/)([A-Za-z0-9_-]{11})~', $u, $m)) return;
  [$st, $j] = up_http('POST', '/uploadposts/youtube/playlists/' . rawurlencode($pl) . '/items', $cfg['key'], [], [], ['user' => up_profile($cfg, $p['creator']), 'video_id' => $m[1]]);
  $ok = $st >= 200 && $st < 300; $n = (int)($p['yt_pl_tries'] ?? 0) + 1;
  store_update('creators', function (&$d) use ($p, $ok, $n, $st) {
    if (!isset($d['posts'][$p['id']])) return;
    $d['posts'][$p['id']]['yt_pl_tries'] = $n;
    if ($ok || $n >= 5) $d['posts'][$p['id']]['yt_pl_done'] = $ok ? date('c') : 'gave up (' . $st . ')';
    $d['posts'][$p['id']]['log'][] = ['at' => date('c'), 'what' => 'Agent: ' . ($ok ? 'added to playlist ' : 'could not add to playlist (' . $st . ') ') . ($p['yt_playlist_add'] ?? '')];
  });
  up_log(($ok ? 'Added to playlist: ' : 'Playlist add failed (' . $st . '): ') . $p['creator'] . ' ' . $p['id']);
}

// ---- YouTube direct (Joseph 2026-12-18: "From now on make a rule that all YouTube content is posted directly not through the
// posting service" / "leave what's there just start from today"). Posts already booked at Upload-Post stay there. Every post sent from
// now on: YouTube goes straight to the channel with the YouTube Data API (youtube.php); IG/TT/FB still go through Upload-Post.
// A post with YouTube + other platforms is split: a YouTube-only copy (same caption, media, time) and the rest.
// Only the channel connected in Admin → YouTube (Emma and Bailey = creator doglovers) can post; never falls back to Upload-Post.
const YT_DIRECT_CREATOR = 'doglovers';

/** Upload one YouTube-only post. Future time: uploaded Private with publishAt (YouTube publishes it then). Returns like up_send. */
function yt_direct_send(array $p, array $D, int $t, int $now): array {
  if ($p['creator'] !== YT_DIRECT_CREATOR) return ['ok' => false, 'msg' => 'YouTube posts go straight to the channel now, and only the Emma and Bailey channel is connected (Admin → YouTube). Untick YouTube for this creator.'];
  if (!yt_ready()) return ['ok' => false, 'msg' => 'YouTube direct is not connected (Admin → YouTube → Connect).'];
  $video = null;
  foreach ($p['media'] ?? [] as $mid) { $m = $D['media'][$mid] ?? null; if ($m && $m['kind'] === 'video') { $path = cr_dir() . '/' . basename($m['stored']); if (is_file($path) || cr_unarchive($path)) { $video = $path; break; } } }
  if (!$video) return ['ok' => false, 'msg' => 'YouTube takes videos only: add a video or untick YouTube.'];
  $cap = (string)$p['caption']; $first = trim(strtok($cap, "\n")) ?: $cap;
  $meta = ['title' => up_tt_title(trim(preg_replace('/#\S+/u', '', $first)) ?: $first, 100), 'description' => cut($cap, 4900),
    'privacy' => !empty($p['yt_private']) ? 'private' : 'public', 'kids' => !empty($p['yt_kids']), 'ai' => empty($p['yt_no_ai'])];
  if (empty($p['yt_private']) && $t > $now + 120) $meta['publish_at'] = (new DateTime('@' . $t))->format('Y-m-d\TH:i:s\Z');
  [$vid, $msg] = yt_upload($video, $meta);
  if ($vid === '') return ['ok' => false, 'quota' => yt_quota_hit($msg), 'msg' => 'YouTube: ' . $msg];
  $notes = [];
  $pl = (string)($p['yt_playlist'] ?? '') ?: (string)($p['yt_playlist_add'] ?? '');
  if ($pl !== '') { [$ok, $m2] = yt_playlist_add($pl, $vid); $notes[] = $ok ? 'added to the playlist' : 'playlist not added (' . $m2 . ')'; }
  if (!empty($p['yt_thumb'])) { [$ok, $m2] = yt_thumb_set($vid, (string)$p['yt_thumb']); $notes[] = $ok ? 'thumbnail set' : 'thumbnail not set (' . $m2 . ')'; }
  $when = isset($meta['publish_at']) ? 'scheduled on YouTube for ' . $p['date'] . ' ' . ($p['time'] ?: '09:00') : (!empty($p['yt_private']) ? 'uploaded to YouTube as Private' : 'posted on YouTube');
  return ['ok' => true, 'vid' => $vid, 'pl_done' => $pl !== '', 'msg' => 'Direct: ' . $when . ($notes ? ' (' . implode(', ', $notes) . ')' : '')];
}

/** Split a post with YouTube + other platforms: the copy keeps YouTube only, the original keeps the rest. Returns the original without yt. */
function yt_split(array $p): array {
  $nid = bin2hex(random_bytes(5));
  store_update('creators', function (&$d) use ($p, $nid) {
    if (!isset($d['posts'][$p['id']]) || $d['posts'][$p['id']]['status'] !== 'approved') return;
    $o = $d['posts'][$p['id']];
    $c = $o; $c['id'] = $nid; $c['platforms'] = ['yt']; $c['split_from'] = $p['id'];
    foreach (['up_job', 'up_req', 'up_at', 'up_idem', 'up_sig', 'up_tries', 'agent_msg'] as $k) unset($c[$k]);
    $c['log'] = [['at' => date('c'), 'what' => 'Agent: YouTube copy of ' . $p['id'] . ' (YouTube posts go direct)']];
    $d['posts'][$nid] = $c;
    $d['posts'][$p['id']]['platforms'] = array_values(array_diff($o['platforms'], ['yt']));
    $d['posts'][$p['id']]['log'][] = ['at' => date('c'), 'what' => 'Agent: YouTube moved to its own post ' . $nid . ' (posted direct)'];
  });
  $p['platforms'] = array_values(array_diff($p['platforms'], ['yt'])); return $p;
}

/** One run of the agent. $max = most posts sent per run. Returns a one-line summary. */
function up_tick(int $max = 6): string {
  $cfg = up_cfg(); if ($cfg['key'] === '' || empty($cfg['on'])) return 'Posting agent is off.';
  $lk = fopen(pd_dir() . '/creator-agent.lock', 'c'); if (!$lk || !flock($lk, LOCK_EX | LOCK_NB)) return 'Agent already running.';
  $D = cr_data(); $now = time(); $tz = new DateTimeZone(UP_TZ); $sent = 0; $done = 0; $probs = 0;
  $due = function ($p) use ($tz) { try { return (new DateTime($p['date'] . ' ' . ($p['time'] ?: '09:00'), $tz))->getTimestamp(); } catch (Throwable $e) { return 0; } };
  $posts = $D['posts']; uasort($posts, fn($a, $b) => $due($a) <=> $due($b));
  foreach ($posts as $p) {
    $t = $due($p);
    // Move a scheduled post to a new time (2026-12-03): 'move_to' => 'YYYY-MM-DD HH:MM' (ET). Cancel the old time at Upload-Post first,
    // then approve it again for the new time (the next run sends it). If the cancel fails it keeps the old time, so it never posts twice.
    if ($p['status'] === 'scheduled' && !empty($p['move_to'])) {
      $mv = (string)$p['move_to'];
      if (preg_match('/^(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})$/', $mv, $mm) && up_cancel($p))
        up_set($p['id'], ['status' => 'approved', 'date' => $mm[1], 'time' => $mm[2], 'move_to' => '', 'up_job' => '', 'up_req' => '', 'up_at' => '', 'up_idem' => '', 'up_sig' => '', 'agent_msg' => 'Moved to ' . $mv], 'scheduled');
      else up_set($p['id'], ['move_to' => '', 'agent_msg' => 'Could not move it to ' . $mv . ': Upload-Post did not cancel the old time, so it still posts then.'], 'scheduled');
      continue;
    }
    if ($p['status'] === 'approved' && $sent < $max) {
      if ($bad = cr_check($p)) { up_set($p['id'], ['status' => 'problem', 'agent_msg' => 'Fails the rules check: ' . implode(' ', $bad)], 'approved'); $probs++; continue; }
      if (up_has_price($p)) { up_set($p['id'], ['status' => 'draft', 'no_price' => 1, 'agent_msg' => UP_NO_PRICE_MSG], 'approved'); continue; }
      if ($t < $now - 6 * 3600) { up_set($p['id'], ['status' => 'problem', 'agent_msg' => 'Its time passed more than 6 hours ago. Change the date/time, then approve again.'], 'approved'); $probs++; continue; }
      // YouTube straight to the channel only for the Emma and Bailey channel; other creators (Spark Studios, 2026-12-25) post to
      // the YouTube channel connected to their own Upload-Post profile, together with their other accounts, in up_send below.
      if (in_array('yt', $p['platforms'], true) && $p['creator'] === YT_DIRECT_CREATOR) {
        if (count($p['platforms']) > 1) $p = yt_split($p);   // the YouTube copy goes on the next run
        else {
          $r = yt_direct_send($p, $D, $t, $now); $sent++;
          if ($r['ok']) { up_set($p['id'], ['status' => 'scheduled', 'yt_direct' => 1, 'yt_id' => $r['vid'], 'urls' => ['youtube' => 'https://youtube.com/shorts/' . $r['vid']], 'up_at' => date('c'), 'yt_pl_done' => $r['pl_done'] ? date('c') : '', 'agent_msg' => $r['msg']], 'approved'); up_log($r['msg'] . ': ' . $p['creator'] . ' ' . $p['id']); }
          elseif (!empty($r['quota'])) { up_set($p['id'], ['agent_msg' => 'YouTube\'s daily upload limit is used up; it tries again on the next run after midnight Pacific.'], 'approved'); up_log('YouTube quota: ' . $p['id']); }
          else { up_set($p['id'], ['status' => 'problem', 'agent_msg' => $r['msg']], 'approved'); up_log('Problem: ' . $r['msg'] . ' (' . $p['creator'] . ' ' . $p['id'] . ')'); $probs++; }
          continue;
        }
      }
      $r = up_send($cfg, $p, $D, $t <= $now + 120); $sent++;
      if ($r['ok']) { up_set($p['id'], ['status' => 'scheduled', 'up_v' => 2, 'up_job' => $r['job'], 'up_req' => $r['req'], 'up_at' => date('c'), 'agent_msg' => $r['msg']], 'approved'); up_log($r['msg'] . ': ' . $p['creator'] . ' ' . $p['id']); }
      elseif (($r['st'] ?? -1) === 0 && (int)($p['up_tries'] ?? 0) < 3) {   // timed out (no answer): try again next run with the SAME key, so no double post
        up_set($p['id'], ['up_idem' => $r['idem'], 'up_sig' => $r['sig'], 'up_tries' => (int)($p['up_tries'] ?? 0) + 1, 'agent_msg' => 'Upload-Post was slow to answer; trying again with the same request (it can\'t post twice).'], 'approved');
        up_log('Timeout, will retry (' . $p['creator'] . ' ' . $p['id'] . ')');
      }
      else { up_set($p['id'], ['status' => 'problem', 'agent_msg' => $r['msg']], 'approved'); up_log('Problem: ' . $r['msg'] . ' (' . $p['creator'] . ' ' . $p['id'] . ')'); $probs++; }
    } elseif ($p['status'] === 'scheduled' && !empty($p['yt_direct']) && $now > $t + 60) {   // direct YouTube: live once YouTube shows it public
      $v = yt_video_status((string)$p['yt_id']);
      if (isset($v['error'])) continue;
      if (!$v) { up_set($p['id'], ['status' => 'problem', 'agent_msg' => 'The video is no longer on YouTube.'], 'scheduled'); $probs++; }
      elseif (in_array($v['upload'], ['failed', 'rejected', 'deleted'], true)) { up_set($p['id'], ['status' => 'problem', 'agent_msg' => 'YouTube ' . $v['upload'] . ' the video' . ($v['why'] ? ' (' . $v['why'] . ')' : '') . '.'], 'scheduled'); $probs++; }
      elseif ($v['privacy'] === 'public' || !empty($p['yt_private'])) { up_set($p['id'], ['status' => 'posted', 'url' => $p['urls']['youtube'] ?? '', 'agent_msg' => 'Posted'], 'scheduled'); up_log('Posted (direct): ' . $p['creator'] . ' ' . $p['id']); $done++; }
      elseif ($now > $t + 24 * 3600) { up_set($p['id'], ['status' => 'problem', 'agent_msg' => 'Still private on YouTube a day after its time. Check YouTube Studio.'], 'scheduled'); $probs++; }
    } elseif ($p['status'] === 'posted' && !empty($p['yt_playlist_add']) && empty($p['yt_pl_done'])) { up_pl_add($cfg, $p);
    } elseif ($p['status'] === 'scheduled' && !empty($p['up_at']) && $now > $t + 60) {
      $r = up_result($cfg, $p);
      if ($r === null) { if ($now > $t + 24 * 3600) { up_set($p['id'], ['status' => 'problem', 'agent_msg' => 'Still not published a day after its time. Check Upload-Post.'], 'scheduled'); $probs++; } continue; }
      if ($r['done']) { up_set($p['id'], ['status' => 'posted', 'urls' => $r['urls'], 'url' => reset($r['urls']) ?: '', 'agent_msg' => 'Posted'], 'scheduled'); up_log('Posted: ' . $p['creator'] . ' ' . $p['id']); $done++;
        $p['status'] = 'posted'; $p['urls'] = $r['urls']; up_pl_add($cfg, $p); }
      else { up_set($p['id'], ['status' => 'problem', 'urls' => $r['urls'], 'agent_msg' => $r['msg']], 'scheduled'); up_log('Problem: ' . $r['msg'] . ' (' . $p['creator'] . ' ' . $p['id'] . ')'); $probs++; }
    }
  }
  flock($lk, LOCK_UN);
  return "Sent $sent, confirmed $done posted, $probs need attention.";
}

/** The creator's Facebook Page id at Upload-Post (first connected Page), or '' if none. */
// One Facebook login manages several Pages (Spark Studios, Dog Lovers, Zuri Vale), and every creator's Upload-Post profile sees
// all of them, so pick the Page whose name matches the creator's name (2026-12-26: taking the first Page sent everyone's posts
// to the newest Page). With no name match, only a profile with exactly one Page uses it; otherwise the post waits with a message.
function up_fb_page(array $cfg, string $cid): string {
  [$st, $j] = up_http('GET', '/uploadposts/facebook/pages?profile=' . rawurlencode(up_profile($cfg, $cid)), $cfg['key']);
  $pages = $st === 200 && is_array($j) ? (array)($j['pages'] ?? []) : [];
  $D = store_read('creators'); $want = strtolower(trim((string)($D['creators'][$cid]['name'] ?? '')));
  $norm = fn($x) => preg_replace('/[^a-z0-9]/', '', strtolower((string)$x));
  foreach ($pages as $pg) if ($want !== '' && $norm($pg['name'] ?? '') === $norm($want)) return (string)$pg['id'];
  return count($pages) === 1 ? (string)($pages[0]['id'] ?? '') : '';
}

/** Make sure the creator's profile exists, then return Upload-Post's page for connecting Instagram, TikTok, YouTube, Facebook and X to it. */
function up_connect_url(array $cfg, string $cid, string $name): array {
  $u = up_profile($cfg, $cid);
  [$st, $j] = up_http('GET', '/uploadposts/users', $cfg['key']);
  $have = false; foreach ((is_array($j) ? ($j['profiles'] ?? []) : []) as $p) if (($p['username'] ?? '') === $u) $have = true;
  if (!$have) { [$st, $j] = up_http('POST', '/uploadposts/users', $cfg['key'], [], [], ['username' => $u]);
    if ($st < 200 || $st >= 300) return ['', 'Could not create the Upload-Post profile "' . $u . '" (' . $st . (is_array($j) && !empty($j['message']) ? ': ' . cut((string)$j['message'], 160) : '') . '). The plan may be out of profiles.']; }
  [$st, $j] = up_http('POST', '/uploadposts/users/generate-jwt', $cfg['key'], [], [], ['username' => $u, 'platforms' => ['instagram', 'tiktok', 'youtube', 'facebook', 'x'], 'show_calendar' => false,
    'redirect_url' => 'https://appplanetusa.com/portal/admin.php?tab=creators&v=agent&check=1', 'redirect_button_text' => 'Back to App Planet Admin',
    'connect_title' => "Connect $name's accounts", 'connect_description' => "Tap Instagram, sign in to $name's account and allow access. Then do the same for TikTok, YouTube (pick the We love Dogs channel) and Facebook (pick $name's Facebook Page). Then tap Back to App Planet Admin."]);
  $url = is_array($j) ? (string)($j['access_url'] ?? '') : '';
  return $url !== '' ? [$url, ''] : ['', 'Upload-Post did not return a connect link (' . $st . '). Try again.'];
}

/** Settings page check: which profiles exist in Upload-Post and which accounts are connected. */
function up_profiles(string $key): array {
  [$st, $j] = up_http('GET', '/uploadposts/users', $key);
  if ($st !== 200 || !is_array($j)) return ['ok' => false, 'msg' => $st === 401 ? 'Upload-Post says the API key is not valid.' : 'Could not reach Upload-Post (' . $st . ').'];
  $out = []; foreach (($j['profiles'] ?? []) as $p) {
    $acc = []; foreach (($p['social_accounts'] ?? []) as $pl => $a) if (in_array($pl, ['instagram', 'tiktok', 'youtube', 'facebook', 'x'], true)) $acc[$pl] = is_array($a) ? (($a['handle'] ?? $a['display_name'] ?? 'connected') . (!empty($a['reauth_required']) ? ' (reconnect needed)' : '')) : '';
    $out[$p['username']] = $acc; }
  return ['ok' => true, 'plan' => (string)($j['plan'] ?? ''), 'limit' => (int)($j['limit'] ?? 0), 'used' => count($j['profiles'] ?? []), 'profiles' => $out];
}

/** No prices in any ad (Joseph 2026-12-04: "make a rule no more price showing in any ads ... just cancel those").
 *  A post shows a price when its caption has one ($6.66, 9.99 dollars) or it uses a video/picture listed in
 *  portal-data/no-price.json {"media":[ids]} (videos with a price card on screen, checked by eye). Such posts are never sent,
 *  and every upcoming one already booked at Upload-Post is cancelled and put back to Draft with the reason. */
const UP_NO_PRICE_MSG = 'Cancelled: it shows a price. Rule (Joseph, 2026-12-04): no prices in any ad. Use a version without the price.';
function up_has_price(array $p): bool {
  static $media = null; if ($media === null) $media = (store_read('no-price')['media'] ?? []);
  if (preg_match('/\$\s?\d|\b\d+(\.\d\d)?\s*(dollars|bucks)\b/i', (string)($p['caption'] ?? ''))) return true;
  return (bool)array_intersect($p['media'] ?? [], $media);
}
/** Each run: cancel upcoming posts that show a price, then re-book ads that went out before TikTok's "Disclose post content"
 *  switch was sent (up_v < 2), so every booked ad carries it. At most 30 cancels per run (Upload-Post rate limit), soonest first. */
function up_rules_sweep(int $max = 30): string {
  $D = cr_data(); $tz = new DateTimeZone(UP_TZ); $soon = time() + 600; $c = 0; $np = 0; $rb = 0; $fail = 0;
  $due = function ($p) use ($tz) { try { return (new DateTime($p['date'] . ' ' . ($p['time'] ?: '09:00'), $tz))->getTimestamp(); } catch (Throwable $e) { return 0; } };
  $posts = array_filter($D['posts'], fn($p) => in_array($p['status'], ['scheduled', 'approved', 'problem'], true) && $due($p) > $soon);
  uasort($posts, fn($a, $b) => $due($a) <=> $due($b));
  foreach ([true, false] as $pricePass) foreach ($posts as $p) {
    $price = up_has_price($p);
    if ($pricePass !== $price) continue;
    $booked = $p['status'] === 'scheduled' && !empty($p['up_job']);
    if (!$price) {   // disclosure re-book: only booked TikTok ads from before the switch
      if (!$booked || !in_array('tt', $p['platforms'] ?? [], true) || ($p['type'] ?? 'content') === 'content' || (int)($p['up_v'] ?? 0) >= 2) continue;
    } elseif ($p['status'] === 'scheduled' && !$booked) continue;   // marked scheduled by hand, never sent: nothing to cancel, the agent never sends it
    if ($booked) { if ($c >= $max) break 2; $c++; if (!up_cancel($p)) { $fail++; continue; } }
    $pid = $p['id']; $was = $p['status'];
    store_update('creators', function (&$d) use ($pid, $was, $booked, $price) {
      if (!isset($d['posts'][$pid]) || $d['posts'][$pid]['status'] !== $was) return;
      $q = &$d['posts'][$pid];
      if ($booked) foreach (['up_job', 'up_req', 'up_at', 'up_idem', 'up_sig'] as $k) $q[$k] = '';
      if ($price) { $q['status'] = 'draft'; $q['no_price'] = 1; $q['agent_msg'] = UP_NO_PRICE_MSG; $q['log'][] = ['at' => date('c'), 'what' => 'Agent: ' . UP_NO_PRICE_MSG]; }
      else { $q['status'] = 'approved'; $q['up_v'] = 2; $q['agent_msg'] = ''; $q['log'][] = ['at' => date('c'), 'what' => 'Agent: re-booking with TikTok\'s "Disclose post content" switch on']; }
      unset($q);
    });
    if ($price) $np++; else $rb++;
  }
  if ($np || $rb || $fail) up_log("Rules sweep: $np cancelled (price shown), $rb re-booked with TikTok disclosure" . ($fail ? ", $fail could not be cancelled yet" : ''));
  return "Rules sweep: $np cancelled for price, $rb re-booked, $fail cancel failures.";
}

if (PHP_SAPI === 'cli' && basename($_SERVER['SCRIPT_FILENAME'] ?? '') === 'creator-poster.php') {
  try { echo date('c') . ' ' . up_rules_sweep() . "\n"; } catch (Throwable $e) { echo 'rules sweep: ' . $e->getMessage() . "\n"; }
  echo date('c') . ' ' . up_tick() . "\n";
  try { require_once __DIR__ . '/creator-shop.php'; echo date('c') . ' ' . cs_sweep() . "\n"; } catch (Throwable $e) { echo 'shop sweep: ' . $e->getMessage() . "\n"; }   // creator product safety net
  try { require_once __DIR__ . '/yt-spark-sort.php'; echo date('c') . ' ' . yss_run() . "\n"; echo date('c') . ' ' . yss_queue() . "\n"; } catch (Throwable $e) { echo 'spark playlists: ' . $e->getMessage() . "\n"; }   // hourly
}
