<?php
/* Instant free movie previews (Joseph, 2026-12-31: "each order needs to start the time it comes in", "Make it fire as soon as
 * possible"). A server cron runs this every minute. For each new movie order it puts the child's photo in the owner's Brand
 * Vault, describes the child, creates the Cartoon and Real key pictures (GPT Image 2), brings both to life (Kling 3 Pro, 5 s),
 * adds the music, puts both on a private review page and emails the owner the link. Nothing goes to the customer: Joseph
 * approves every preview (tools/movie/auto.sh post). The hourly movie run then checks quality (movie/RUNBOOK.md).
 * Cap: 130 credits ($1.30) per order (Joseph's standing OK). State: studio-data/tmp/mvauto_KEY.json. Log: studio-data/movie-preview.log
 * Prompts: movie-previews.json (made by tools/movie/preview_templates.py from the movie stories). CLI only. */
declare(strict_types=1);
if (PHP_SAPI !== 'cli') { http_response_code(404); exit; }
require_once __DIR__ . '/lib.php';
require_once __DIR__ . '/drama.php';
require_once __DIR__ . '/movie-kids.php';
set_time_limit(280);
// One run at a time: the every-minute cron and the instant start from movie/start.php can overlap (Joseph, 2026-12-31:
// "Make it start as soon as it possibly can"). A second run waits up to 50 s for the first, then leaves it to the next minute.
$mvLock = fopen(sys_get_temp_dir() . '/movie-preview-' . getmyuid() . '.lock', 'c');
for ($i = 0; !flock($mvLock, LOCK_EX | LOCK_NB); $i++) { if ($i >= 25) exit(0); sleep(2); }

const MV_OWNER = 'loTjysFyvVtY';
const MV_ORDERS = '/home1/thrypjmy/movie-orders/orders';
const MV_CAP = 130;
// Daily safety cap on free previews (Joseph, 2026-12-31: "Yes add both"): at most 40 started per day (about 4,960 credits ($49.60)).
// Past it, new orders wait (listed in MV_HELD) and start the next day; Joseph gets one email a day about it.
const MV_DAY_CAP = 40;
const MV_HELD = ST_DATA . '/movie-preview-held.json';
const MV_MUSIC = ST_DATA . '/movie-music.mp3';   // first 5 s of docs/emma-bailey/music/5-magic-book-reveal.mp3
const MV_CONCEPTS = '/home1/thrypjmy/public_html/appplanetusa/concepts';
const ADV_TITLES = ['dinosaur' => 'The Lost Baby Dinosaur', 'berry-woods' => 'The Berry Woods Adventure', 'christmas' => 'Christmas in Berry Woods',
  'birthday' => "Bailey's Big Birthday Party", 'superhero' => 'The Super Hero Adventure', 'race' => 'The Big Race Adventure'];
$TMP = ST_DATA . '/tmp'; @mkdir($TMP, 0700, true);
$lock = fopen("$TMP/mvauto.lock", 'c'); if (!$lock || !flock($lock, LOCK_EX | LOCK_NB)) exit;   // one run at a time
function mv_log(string $m): void { echo gmdate('c'), " $m\n"; }
function mv_state_file(string $k): string { return ST_DATA . "/tmp/mvauto_$k.json"; }
function mv_save(array $s): void { st_write(mv_state_file($s['key']), $s); }
function mv_started_today(): int {
  $n = 0; $today = date('Y-m-d');
  foreach (glob(ST_DATA . '/tmp/mvauto_*.json') ?: [] as $f) if (filemtime($f) > time() - 2 * 86400) {
    $x = json_decode((string)@file_get_contents($f), true) ?: [];
    if (substr((string)($x['t_start'] ?? ''), 0, 10) === $today) $n++;
  }
  return $n;
}
function mv_mail(string $subject, string $text): void { foreach ((array)st_config()['admin_emails'] as $to) st_mail((string)$to, $subject, $text); }
function mv_vault(string $k): string { return 'Movie hero ' . substr($k, 0, 5); }

/** Start one creation on the owner's account (at cost). Returns the job id, or '' if it was not accepted. */
function mv_submit(array &$s, string $tool, string $model, string $prompt, array $charNames, string $photo): string {
  $u = st_user(MV_OWNER); $m = st_model($tool, $model); $secs = st_secs($m, 5);
  [$price, $cost] = st_price($m, $secs); $price = max(1, $cost);
  if ($s['spent'] + $price > MV_CAP) { mv_log("{$s['key']} cap: would spend " . ($s['spent'] + $price)); return ''; }
  $chars = [];
  foreach ($charNames as $n) foreach ($u['chars'] ?? [] as $c) if (mb_strtolower($c['name']) === mb_strtolower($n) && is_file(ST_PUB . '/' . $c['file'])) $chars[] = st_char_ref($c);
  $j = ['id' => st_id(12), 'uid' => MV_OWNER, 'tool' => $tool, 'model' => $model, 'kind' => ST_TOOLS[$tool]['kind'], 'prompt' => mb_substr($prompt, 0, 3000),   // 2-3 children make longer picture prompts (up to about 2,100)
    'style' => 'none', 'shape' => 'tall', 'photo' => $photo, 'cost' => $price, 'wholesale' => $cost, 'secs' => $secs, 'after' => '', 'ext_url' => '', 'shots' => [],
    'chars' => $chars, 'check' => false, 'voice' => '', 'voice_url' => '', 'speed' => 'normal', 'status' => 'new', 'demo' => false, 'created' => date('c'),
    'ip' => 'movie-preview', 'free' => false, 'via' => 'Movie previews'];
  if (!st_credit(MV_OWNER, -$price, "$tool with {$m['name']} via Movie previews", 'job:' . $j['id'])) { mv_log("{$s['key']} credit refused"); return ''; }
  $j = st_submit($j); $j['photo'] = '';
  if ($j['status'] === 'failed') { st_credit(MV_OWNER, $price, "refund: $tool not accepted", 'refund:' . $j['id']); $j['refunded'] = true; st_save_job($j); return ''; }
  st_save_job($j);
  st_locked('credits', function () use ($j) { $x = st_user(MV_OWNER); $x['jobs'][] = $j['id']; $x['jobs'] = array_slice($x['jobs'], -1000); st_save_user($x); });
  $s['spent'] += $price; $s['jobs'][] = $j['id'];
  return $j['id'];
}
function mv_status(string $id): array { $j = st_job($id); if (($j['status'] ?? '') === 'running') $j = st_advance($id); return $j; }
function mv_unhero(string $k): void {
  $name = mv_vault($k);
  st_locked('credits', function () use ($name) { $x = st_user(MV_OWNER);
    foreach ($x['chars'] ?? [] as $c) if ($c['name'] === $name) @unlink(ST_PUB . '/' . basename($c['file']));
    $x['chars'] = array_values(array_filter($x['chars'] ?? [], fn($c) => $c['name'] !== $name)); st_save_user($x); });
}
function mv_fail(array &$s, string $why): void {
  $s['stage'] = 'failed'; $s['error'] = $why; mv_save($s); mv_unhero($s['key']); mv_log("{$s['key']} FAILED: $why");
  mv_mail('Movie preview needs a look', "The automatic preview for movie order " . substr($s['key'], 0, 6) . " ({$s['adventure']}) stopped: $why\n\n"
    . "Credits used so far: {$s['spent']} (\$" . number_format($s['spent'] / 100, 2) . "). The hourly movie run will pick it up.");
}

$T = json_decode((string)@file_get_contents(__DIR__ . '/movie-previews.json'), true) ?: [];
// --follow (used by movie/start.php when an order comes in): keep going every 20 s until no preview is in progress, up to 14 min,
// so a preview is ready in minutes. The every-minute cron is the backup (it waits for this run's lock).
$follow = in_array('--follow', $argv ?? [], true); if ($follow) set_time_limit(900);
$mvUntil = time() + 840;
do {
foreach (glob(MV_ORDERS . '/*/order.json') ?: [] as $f) {
  $k = basename(dirname($f)); $d = dirname($f);
  if (!preg_match('/^[A-Za-z0-9]{10,40}$/', $k)) continue;
  $o = json_decode((string)file_get_contents($f), true) ?: [];
  $s = st_read(mv_state_file($k), []);
  if (!$s) {
    if (($o['status'] ?? '') !== 'new' || glob("$d/preview*.*") || is_file("$TMP/mv_{$k}_page.txt")) continue;
    $held = st_read(MV_HELD, []);
    if (time() - strtotime((string)($o['created'] ?? '2000-01-01')) > 6 * 3600 && !isset($held[$k])) continue;      // older orders stay with the hourly run (held ones start here)
    if (preg_match('/^MOVIETEST/i', (string)($o['code'] ?? ''))) continue;
    foreach (st_user(MV_OWNER)['chars'] ?? [] as $c) if ($c['name'] === mv_vault($k)) continue 2;   // the hourly run is already making this one
    if (!isset($T[$o['adventure'] ?? ''])) continue;
    if (mv_started_today() >= MV_DAY_CAP) {   // daily safety cap: hold it for tomorrow and tell Joseph once a day
      if (!isset($held[$k])) { $held[$k] = date('c'); st_write(MV_HELD, $held); mv_log("$k held: daily cap of " . MV_DAY_CAP . " reached"); }
      $flag = ST_DATA . '/tmp/mv_capmail_' . date('Ymd');
      if (!is_file($flag)) { @touch($flag); mv_mail('Movie previews: daily limit reached', 'Today ' . MV_DAY_CAP . ' free movie previews have been created, the daily safety limit (about '
        . number_format(MV_DAY_CAP * 124) . ' credits ($' . number_format(MV_DAY_CAP * 1.24, 2) . ')). New orders are saved and will start tomorrow automatically. '
        . 'If this is real demand, reply and we can raise the limit.'); }
      continue;
    }
    if (isset($held[$k])) { unset($held[$k]); st_write(MV_HELD, $held); }
    $s = ['key' => $k, 'adventure' => $o['adventure'], 'stage' => 'start', 'spent' => 0, 'jobs' => [], 't_order' => (string)($o['created'] ?? ''), 't_start' => date('c')];
    mv_save($s); mv_log("$k started ({$o['adventure']})");
  }
  if (in_array($s['stage'], ['done', 'failed'], true)) continue;
  try {
    if ($s['stage'] === 'start') {
      if ((int)st_user(MV_OWNER)['credits'] < 300) { mv_fail($s, 'the studio balance is under 300 credits'); continue; }
      // one picture with every child's photo side by side (movie-kids.php), so a scene still uses 3 saved references or fewer
      $t = ST_DATA . '/tmp/mvhero_' . bin2hex(random_bytes(4)) . '.jpg';
      $nk = mvk_sheet($d, $t); if (!$nk) { mv_fail($s, 'no child photo on the order'); continue; }
      $r = st_char_add(MV_OWNER, mv_vault($k), $t, 'jpg', 'char'); @unlink($t);
      if (empty($r['ok'])) { mv_fail($s, 'could not add the photo to the Brand Vault: ' . ($r['error'] ?? '?')); continue; }
      $url = ''; foreach (st_user(MV_OWNER)['chars'] ?? [] as $c) if ($c['name'] === mv_vault($k)) $url = ST_SITE . '/m/' . $c['file'];
      $h = (string)($o['child']['hero'] ?? $o['hero'] ?? ''); $kid = in_array($h, ['boy', 'girl'], true) ? $h : 'child';
      $kl = array_slice(mvk_kids($o), 0, $nk);
      $look = '';
      if ($nk > 1) {   // several children: one look per child, left to right
        $gs = array_map(fn($x) => in_array($x['hero'] ?? '', ['boy', 'girl'], true) ? $x['hero'] : 'child', $kl);
        $v = st_fal('POST', 'https://fal.run/fal-ai/any-llm/vision', ['model' => ST_DRAMA_LLM, 'reasoning' => true, 'image_urls' => [$url],
          'prompt' => "This picture shows $nk children's photos side by side. Left to right the order says: " . implode(', ', $gs) . '.',
          'system_prompt' => 'Describe each child in this picture, left to right, for a film costume and casting sheet. Reply JSON only: {"looks":["one line per child: about N years old, skin tone, hair color, length and style, eye color if clear, and a simple plain outfit in the colors they wear (no logos, no writing)"],"adult":true if any person is an adult}. Give exactly one line per child.']);
        $vj = preg_match('/\{.*\}/s', (string)($v['body']['output'] ?? ''), $mm) ? json_decode($mm[0], true) : null;
        $s['adult'] = !empty($vj['adult']); $s['kids'] = [];
        foreach ($gs as $i => $g) {
          $lk = trim((string)($vj['looks'][$i] ?? '')); if ($lk === '') $lk = "a $g with the same face, hair and skin tone as their photo, in a simple plain outfit";
          $s['kids'][] = ['kid' => $g, 'look' => $lk, 'suit' => (string)($kl[$i]['suit'] ?? ''), 'name' => (string)($kl[$i]['name'] ?? '')];
        }
        if (!empty($s['adult'])) foreach ($s['kids'] as &$kk) $kk['look'] = 'a CHILD (NO facial hair) with the same face shape, skin tone and hair as their photo; ' . $kk['look'];
        unset($kk); $s['kid'] = $kid; $s['look'] = ''; $s['pics'] = [];
      } else {
      $v = st_fal('POST', 'https://fal.run/fal-ai/any-llm/vision', ['model' => ST_DRAMA_LLM, 'reasoning' => true, 'image_urls' => [$url], 'prompt' => "The order says this is a $kid.",
        'system_prompt' => 'Describe the child in this photo for a film costume and casting sheet. Reply JSON only: {"look":"one line: about N years old, skin tone, hair color, length and style, eye color if clear, and a simple plain outfit in the colors they wear (no logos, no writing)","adult":true if the person is an adult}. Never mention brands.']);
      if (preg_match('/\{.*\}/s', (string)($v['body']['output'] ?? ''), $mm) && is_array($vj = json_decode($mm[0], true))) { $look = trim((string)($vj['look'] ?? '')); $s['adult'] = !empty($vj['adult']); }
      if ($look === '') $look = "a $kid of about " . (int)($o['child']['age'] ?? 6) . ' with the same face, hair and skin tone as the photo, in a simple plain outfit';
      if (!empty($s['adult'])) $look = 'a CHILD about 6 years old (NO facial hair) with the same face shape, skin tone and hair as the photo; ' . $look;
      $s['kid'] = $kid; $s['look'] = $look; $s['kids'] = [['kid' => $kid, 'look' => $look, 'suit' => (string)($o['child']['suit'] ?? ''), 'name' => (string)($o['child']['name'] ?? '')]]; $s['pics'] = [];
      }
      foreach (['cartoon', 'real'] as $st) {
        $p = mvk_fill($T[$o['adventure']][$st]['pic'], $s['kids'], mv_vault($k));
        $chars = array_map(fn($n) => $n === 'Movie hero VAULT' ? mv_vault($k) : $n, $T[$o['adventure']][$st]['chars']);
        $id = mv_submit($s, 'image', 'gptimg', $p, $chars, '');
        if ($id === '') { mv_fail($s, "the $st picture was not accepted"); continue 2; }
        $s['pics'][$st] = $id;
      }
      $s['stage'] = 'pics'; mv_save($s);
    }
    if ($s['stage'] === 'pics') {
      $ready = true;
      foreach ($s['pics'] as $st => $id) {
        $j = mv_status($id);
        if (($j['status'] ?? '') === 'failed') {
          if (!empty($s['pic_retry'][$st])) { mv_fail($s, "the $st picture failed twice"); continue 2; }
          $s['pic_retry'][$st] = 1;
          $p = mvk_fill($T[$s['adventure']][$st]['pic'], $s['kids'] ?? [['kid' => $s['kid'], 'look' => $s['look']]], mv_vault($k));
          $chars = array_map(fn($n) => $n === 'Movie hero VAULT' ? mv_vault($k) : $n, $T[$s['adventure']][$st]['chars']);
          $nid = mv_submit($s, 'image', 'gptimg', $p, $chars, ''); if ($nid === '') { mv_fail($s, "the $st picture could not be made again"); continue 2; }
          $s['pics'][$st] = $nid; $ready = false; continue;
        }
        if (($j['status'] ?? '') !== 'done') $ready = false;
      }
      mv_save($s);
      if ($ready) {
        $s['t_pics'] = date('c'); $s['clips'] = [];
        foreach (['cartoon', 'real'] as $st) {
          $file = (string)st_job($s['pics'][$st])['file'];
          $prompt = mvk_fill($T[$s['adventure']][$st]['clip'], $s['kids'] ?? [['kid' => $s['kid'], 'look' => '']], mv_vault($k));
          $id = mv_submit($s, 'video', 'kling3pro', $prompt, [], ST_SITE . '/m/' . basename($file));
          if ($id === '') { mv_fail($s, "the $st clip was not accepted"); continue 2; }
          $s['clips'][$st] = $id;
        }
        $s['stage'] = 'clips'; mv_save($s);
      }
    }
    if ($s['stage'] === 'clips') {
      $ready = true;
      foreach ($s['clips'] as $st => $id) {
        $j = mv_status($id);
        if (($j['status'] ?? '') === 'failed') { mv_fail($s, "the $st clip failed (the credits came back)"); continue 2; }
        if (($j['status'] ?? '') !== 'done') $ready = false;
      }
      if (!$ready) { mv_save($s); continue; }
      mv_unhero($k); $s['t_clips'] = date('c');
      // label strip + music, then the private review page (same layout and file names as tools/movie/auto.sh review)
      $page = 'movie-review-' . bin2hex(random_bytes(6)); $dir = MV_CONCEPTS . "/$page"; @mkdir($dir, 0755, true);
      foreach ($s['clips'] as $st => $id) {
        $in = ST_PUB . '/' . basename((string)st_job($id)['file']); $out = "$TMP/mv_{$k}_$st.mp4";
        $cmd = escapeshellarg(st_ffmpeg()) . ' -y -v error -i ' . escapeshellarg($in) . (is_file(MV_MUSIC) ? ' -i ' . escapeshellarg(MV_MUSIC)
          . ' -filter_complex ' . escapeshellarg('[1:a]atrim=0:5,asetpts=N/SR/TB,afade=t=in:st=0:d=0.4,afade=t=out:st=3.8:d=1.2,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]')
          . ' -map 0:v -map "[a]" -c:a aac -b:a 160k -shortest' : ' -an')
          // copy the picture (a re-encode is killed on this server: exit 137); drop the SEI units and tags that carry the supplier name
          . ' -c:v copy -bsf:v filter_units=remove_types=6 -map_metadata -1 -map_metadata:s:v -1 -fflags +bitexact -flags:v +bitexact -movflags +faststart ' . escapeshellarg($out);
        st_ep_sh($cmd);
        if (!is_file($out) || filesize($out) < 10000) { mv_fail($s, "could not add the music to the $st clip"); continue 2; }
        copy($out, "$dir/$st.mp4");
      }
      file_put_contents("$dir/.htaccess", "Header set X-Robots-Tag \"noindex, nofollow\"\nOptions -Indexes\n");
      $s['token'] = $s['token'] ?? bin2hex(random_bytes(16));
      $u = 'https://appplanetusa.com/studio/movie-review.php?k=' . $k . '&amp;t=' . $s['token'] . '&amp;a=';
      $btns = '<div class="btns"><a class="ok" href="' . $u . 'approve">Approve and send</a><a class="re" href="' . $u . 'redo">Create again</a><a class="no" href="' . $u . 'decline">Decline</a></div>';
      file_put_contents("$dir/index.html", '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        . '<meta name="robots" content="noindex,nofollow"><title>Movie preview for review</title><style>body{font-family:-apple-system,system-ui,sans-serif;background:#111;color:#fff;margin:0;padding:16px;text-align:center}'
        . 'h1{font-size:20px}.row{display:flex;flex-wrap:wrap;gap:16px;justify-content:center}figure{margin:0;max-width:340px;width:100%}video{width:100%;border-radius:14px;background:#000}figcaption{margin:8px 0 18px;font-weight:600}</style></head><body>'
        . '<style>.btns{margin:22px 0 8px}.btns a{display:inline-block;margin:6px;padding:14px 24px;border-radius:999px;font-size:18px;font-weight:700;text-decoration:none}.ok{background:#2f9e5b;color:#fff}.re{background:#f7c948;color:#1b1f3a}.no{background:#c0392b;color:#fff}</style>'
        . '<h1>Free preview, waiting for your OK</h1><p>Nothing has been sent to the customer yet.</p>' . $btns . '<div class="row">'
        . '<figure><video src="real.mp4#t=0.1" controls playsinline preload="metadata"></video><figcaption>Real movie</figcaption></figure>'
        . '<figure><video src="cartoon.mp4#t=0.1" controls playsinline preload="metadata"></video><figcaption>Cartoon</figcaption></figure></div>' . $btns . '</body></html>');
      file_put_contents("$TMP/mv_{$k}_page.txt", "$page\n");
      $s['page'] = "https://appplanetusa.com/concepts/$page/"; $s['t_done'] = date('c'); $s['stage'] = 'done'; mv_save($s);
      $mins = fn($a, $b) => round((strtotime($b) - strtotime($a)) / 60, 1);
      $o['history'][] = ['at' => gmdate('c'), 'status' => $o['status'], 'note' => 'free previews made automatically, waiting for the owner OK'];
      @file_put_contents($f, json_encode($o, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE));
      $title = ADV_TITLES[$s['adventure']] ?? $s['adventure'];
      mv_mail('Movie preview ready for your OK', "A new free movie preview is ready ($title).\n\nReview it here:\n{$s['page']}\n\n"
        . "Time: order to start " . $mins($s['t_order'], $s['t_start']) . " min, pictures " . $mins($s['t_start'], $s['t_pics']) . " min, clips "
        . $mins($s['t_pics'], $s['t_clips']) . " min, total " . $mins($s['t_order'], $s['t_done']) . " min.\nCredits: {$s['spent']} (\$" . number_format($s['spent'] / 100, 2) . ").\n\n"
        . "Nothing has been sent to the customer. Reply OK in the master session to send it.");
      mv_log("$k done in " . $mins($s['t_order'], $s['t_done']) . " min, {$s['spent']} credits: {$s['page']}");
    }
  } catch (Throwable $e) { mv_log("$k error: " . substr($e->getMessage(), 0, 300)); }
}
$busy = false;
foreach (glob(ST_DATA . '/tmp/mvauto_*.json') ?: [] as $sf) { $x = st_read($sf, []); if (!in_array($x['stage'] ?? 'done', ['done', 'failed'], true)) $busy = true; }
if (!$follow || !$busy || time() > $mvUntil) break;
sleep(20);
} while (true);
