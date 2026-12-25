<?php
// Spark Studios YouTube: put each new upload into its playlists (Joseph, 2026-12-25: "Add the Spark videos to the playlists
// after they post"). Spark posts reach YouTube through Upload-Post, which can't add playlists, so this runs from the
// creator-poster cron (every 5 min) and does real work at most once an hour. Playlists are found by title on the channel.
// Each video is handled once (state in portal-data/yt-spark-sorted.json); a failed add is retried next hour.
// Run by hand: php yt-spark-sort.php [--now] [--dry]
require_once __DIR__ . '/lib.php';
require_once __DIR__ . '/youtube.php';

const YSS_CHANNEL = 'UCgWdUnhN2YEkRqNn964Jrwg';   // Spark Studios Creator
const YSS_ALL = 'Created with Spark Studios';       // every video goes here too
const YSS_RULES = [                                  // playlist title => pattern on title + description
  'Spark Studios in Claude and ChatGPT' => '/\b(claude|chatgpt|plugin|connector)\b/i',
  'Mini Dramas by Spark Studios' => '/mini[\s-]?drama/i',
  'How to Create with Spark Studios' => '/\b(how to|step[\s-]by[\s-]step|tutorial|help center|lesson)\b/i',
  'Spark Studios for Small Business' => '/\b(small business|business owners?|product (photos?|ads?)|brand vault|logo|business cards?|letterhead)\b/i',
  'Spark Studios: Start Here' => '/(show you this|listen up|price (first|before)|no subscription|one sentence)/i',
];

function yss_run(bool $force = false, bool $dry = false): string {
  $sf = pd_dir() . '/yt-spark-sorted.json';
  $S = json_decode((string)@file_get_contents($sf), true) ?: ['done' => [], 'last' => 0];
  if (!$force && time() - (int)$S['last'] < 3600) return 'Spark playlists: not due.';
  $key = null; foreach (yt_channels() as $k => $ch) { yt_use((string)$k); [$s, $c] = yt_api('GET', 'channels', ['part' => 'id,contentDetails', 'mine' => 'true']);
    if (($c['items'][0]['id'] ?? '') === YSS_CHANNEL) { $key = (string)$k; $up = $c['items'][0]['contentDetails']['relatedPlaylists']['uploads'] ?? ''; break; } }
  if ($key === null) { yt_use(''); return 'Spark playlists: channel not connected.'; }
  $S['last'] = time();
  [$s, $pls] = yt_api('GET', 'playlists', ['part' => 'snippet', 'mine' => 'true', 'maxResults' => 50]);
  $pid = []; foreach ($pls['items'] ?? [] as $p) $pid[$p['snippet']['title']] = $p['id'];
  [$s, $ups] = $up !== '' ? yt_api('GET', 'playlistItems', ['part' => 'snippet', 'playlistId' => $up, 'maxResults' => 50]) : [0, []];
  $added = 0; $fails = 0; $new = 0;
  foreach ($ups['items'] ?? [] as $it) {
    $vid = $it['snippet']['resourceId']['videoId'] ?? ''; if ($vid === '' || isset($S['done'][$vid])) continue;
    $new++; $text = ($it['snippet']['title'] ?? '') . "\n" . ($it['snippet']['description'] ?? '');
    $want = [YSS_ALL]; foreach (YSS_RULES as $t => $re) if (preg_match($re, $text)) $want[] = $t;
    $ok = true;
    foreach ($want as $t) { if (!isset($pid[$t])) continue;
      if ($dry) { echo "$vid -> $t\n"; continue; }
      [$r, $m] = yt_playlist_add($pid[$t], $vid);
      if (!$r) { [$r, $m] = yt_playlist_add($pid[$t], $vid); }   // the first add can fail on a fresh playlist; once more
      if ($r) $added++; else { $ok = false; $fails++; }
    }
    if ($ok && !$dry) $S['done'][$vid] = date('c');
  }
  if (!$dry) file_put_contents($sf, json_encode($S), LOCK_EX);
  yt_use('');
  return "Spark playlists: $new new video(s), $added playlist add(s)" . ($fails ? ", $fails failed (retry next hour)" : '') . '.';
}

if (PHP_SAPI === 'cli' && basename($_SERVER['SCRIPT_FILENAME'] ?? '') === 'yt-spark-sort.php') {
  echo date('c') . ' ' . yss_run(in_array('--now', $argv, true), in_array('--dry', $argv, true)) . "\n";
}
