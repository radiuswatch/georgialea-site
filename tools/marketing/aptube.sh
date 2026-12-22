#!/bin/bash
# Upload approved Spark Studios daily ads to the App Planet USA YouTube channel (direct API), once each.
# Only ads Joseph approved (any "spark-daily:" post no longer a draft). Not made for kids, AI label on.
#   aptube.sh            (checks every spark-daily ad not yet on App Planet YouTube; at most 2 uploads per run)
D=$(cd "$(dirname "$0")" && pwd); B=$(mktemp)
cat > "$B" <<'PHP'
require_once __DIR__ . '/creator-poster.php';
$APT = 'UCUK7TWrXxx9jX8-LYiNf-aQ'; $D = cr_data(); $done = []; $todo = [];
foreach ($D['posts'] as $p) { if (!preg_match('/^spark-daily:([a-z0-9-]+) /', $p['note'] ?? '', $m)) continue;
  if (!empty($p['aptube'])) $done[$m[1]] = 1; elseif (in_array($p['status'], ['approved', 'scheduled', 'posted'], true)) $todo[$m[1]] = $p; }
$n = 0;
foreach ($todo as $slug => $p) {
  if (isset($done[$slug])) continue; if (++$n > 2) break;
  $file = pd_dir() . '/creators/' . ($D['media'][$p['media'][0]]['stored'] ?? '');
  $lines = explode("\n", trim($p['caption'])); $title = mb_substr(trim(preg_replace('/^#ad\s*/i', '', trim($lines[0]))), 0, 95);
  yt_use($APT); [$vid, $msg] = yt_upload($file, ['title' => $title, 'description' => $p['caption'] . "\n\nsparkstudiosai.com", 'kids' => false, 'ai' => true, 'tags' => ['Spark Studios', 'AI video', 'AI pictures']]); yt_use('');
  if ($vid === '') { echo "$slug: $msg\n"; continue; }
  store_update('creators', function (&$d) use ($slug, $vid) { foreach ($d['posts'] as &$q) if (str_starts_with($q['note'] ?? '', "spark-daily:$slug ")) $q['aptube'] = $vid; });
  echo "$slug: https://youtube.com/shorts/$vid\n";
}
if (!$todo) echo "nothing approved to upload\n";
PHP
bash "$D/ck.sh" /home1/thrypjmy/public_html/appplanetusa/portal "$B"; rm -f "$B"
