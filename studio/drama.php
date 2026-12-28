<?php
/* Mini Dramas (Joseph, 2026-12-25: "Why we can't go ahead and build mini drama while it's in coming soon just don't make
 * it live until I give you the ok").
 * PRIVATE BUILD: only accounts listed in the server config ("beta" => ["drama" => [user ids]]) or a signed-in admin can
 * open it. Everyone else keeps the coming-soon page. To open it to everyone: Joseph's OK, then make st_beta() return true
 * for 'drama' (or drop the check) and point the sidebar button at the tool.
 *
 * Steps (docs/spark-studio/minidrama/README.md):
 *   1. story  -> the AI writes the script (title, cast, places, shots with their lines)      free
 *   2. cast   -> each role is a saved Brand Vault character (with its natural voice)          the person's own vault
 *   3. shots  -> each shot is an ordinary creation (api.php 'create'): talking = Seedance 2.5, moving = Kling 3 Pro
 *                (top tools only, CLAUDE.md rule 12); the page asks this file for the settings, then links the job here
 *   4. check  -> every finished shot gets the cast check (right people, signature looks); a shot that fails is
 *                refunded once so it can be created again at no charge; a second failure is shown with "Create again"
 *   5. episode -> the finished shots go into the Episode builder (episode.php)
 * Data: ST_DATA/drama/<user id>/<drama id>.json (the person's own scripts). */
declare(strict_types=1);

const ST_DRAMA_MAX = 30;            // dramas kept per person
const ST_DRAMA_SHOTS = 24;          // shots per episode at most
const ST_DRAMA_CAST = 4;            // speaking roles at most
const ST_DRAMA_TALK = 'seed25';     // talking shots: Seedance 2.5 (the only talking model; rule 12)
const ST_DRAMA_MOVE = 'kling3pro';  // moving shots: Kling 3 Pro
const ST_DRAMA_LLM = 'google/gemini-2.5-pro';
const ST_DRAMA_LLM_FAST = 'google/gemini-2.5-flash';

/** Private-build switch: may this person use a feature that is not open to everyone yet? */
function st_beta(array $u, string $feature): bool {
  if (st_is_admin() || st_at_cost($u)) return true;   // the owner's own accounts (studio-data/at-cost.json)
  if ($feature === 'advideo') return !empty($u['id']);   // Ad Pack talking video: open to every signed-in account (Joseph, 2026-12-27: "ad pack ok")
  $ids = (array)((st_config()['beta'] ?? [])[$feature] ?? []);
  return !empty($u['id']) && in_array($u['id'], $ids, true);
}

const ST_DRAMA_LIPCHECK = false;   // see st_drama_lip_check()
function st_drama_dir(string $uid): string { return st_dir('drama/' . preg_replace('/[^A-Za-z0-9_-]/', '', $uid)); }
function st_drama_file(string $uid, string $id): string { return st_drama_dir($uid) . '/' . preg_replace('/[^A-Za-z0-9_-]/', '', $id) . '.json'; }
function st_drama_get(array $u, string $id): array { return $id === '' ? [] : st_read(st_drama_file($u['id'], $id), []); }
function st_drama_save(array $u, array $d): bool { $d['updated'] = date('c'); return st_write(st_drama_file($u['id'], $d['id']), $d); }

/** The person's dramas, newest first (title, shot count, how many shots are done). */
function st_drama_list(array $u): array {
  $out = [];
  foreach (glob(st_drama_dir($u['id']) . '/*.json') ?: [] as $f) {
    $d = st_read($f, []);
    if (!$d) continue;
    $out[] = ['id' => $d['id'], 'title' => $d['title'] ?? '', 'shots' => count($d['shots'] ?? []),
      'done' => count(array_filter($d['shots'] ?? [], fn($s) => ($s['check']['pass'] ?? false) === true)), 'updated' => $d['updated'] ?? ''];
  }
  usort($out, fn($a, $b) => strcmp($b['updated'], $a['updated']));
  return $out;
}

/** One line of plain text from the person or the AI: no newlines, no quotes that would break a prompt, capped. */
function st_drama_line($v, int $max): string {
  return mb_substr(trim(preg_replace('/\s+/', ' ', str_replace(['"', "\u{201C}", "\u{201D}"], "'", (string)$v))), 0, $max);
}

/** Cleans a script (from the AI or edited by the person) into the shape the tool uses. Returns the script or an error. */
function st_drama_clean(array $s): array|string {
  $d = ['title' => st_drama_line($s['title'] ?? '', 80), 'logline' => st_drama_line($s['logline'] ?? '', 300), 'cast' => [], 'places' => [], 'shots' => []];
  if (mb_strlen($d['title']) < 2) return 'The script needs a title.';
  $names = [];
  foreach (array_slice((array)($s['cast'] ?? []), 0, ST_DRAMA_CAST) as $c) {
    $n = st_drama_line($c['name'] ?? '', 40);
    if ($n === '' || isset($names[mb_strtolower($n)])) continue;
    $names[mb_strtolower($n)] = $n;
    $d['cast'][] = ['name' => $n, 'role' => st_drama_line($c['role'] ?? '', 120), 'look' => st_drama_line($c['look'] ?? '', 300),
      'voice' => st_drama_line($c['voice'] ?? '', 160), 'char' => preg_replace('/[^A-Za-z0-9_-]/', '', (string)($c['char'] ?? ''))];
  }
  if (!$d['cast']) return 'The script needs at least one actor.';
  foreach (array_slice((array)($s['places'] ?? []), 0, 6) as $p) {
    $n = st_drama_line($p['name'] ?? '', 60);
    if ($n !== '') $d['places'][] = ['name' => $n, 'look' => st_drama_line($p['look'] ?? '', 300), 'char' => preg_replace('/[^A-Za-z0-9_-]/', '', (string)($p['char'] ?? ''))];
  }
  $placeNames = array_column($d['places'], 'name');
  foreach (array_slice((array)($s['shots'] ?? []), 0, ST_DRAMA_SHOTS) as $x) {
    $who = [];
    foreach ((array)($x['who'] ?? []) as $w) if (isset($names[mb_strtolower(trim((string)$w))])) $who[] = $names[mb_strtolower(trim((string)$w))];
    $who = array_slice(array_values(array_unique($who)), 0, ST_MAX_CHARS);
    $line = st_drama_line($x['line'] ?? '', 160);
    $speaker = $names[mb_strtolower(trim((string)($x['speaker'] ?? '')))] ?? '';
    $kind = $line !== '' && $speaker !== '' ? 'talk' : 'move';
    if ($kind === 'talk' && !in_array($speaker, $who, true)) array_unshift($who, $speaker);
    $listener = '';
    if ($kind === 'talk' && count($who) === 1 && count($d['cast']) >= 2 && !isset($x['job'])) {
      // Whoever the line is said to: a cast name in the words or action, else the only other actor, else the last other speaker.
      foreach ($d['cast'] as $c) if ($c['name'] !== $speaker && preg_match('/(?<![\p{L}])' . preg_quote($c['name'], '/') . '(?![\p{L}])/iu', $line . ' ' . ($x['action'] ?? ''))) { $listener = $c['name']; break; }
      if ($listener === '' && count($d['cast']) === 2) $listener = $d['cast'][0]['name'] === $speaker ? $d['cast'][1]['name'] : $d['cast'][0]['name'];
      if ($listener === '') for ($k = count($d['shots']) - 1; $k >= 0; $k--) if (($d['shots'][$k]['speaker'] ?? '') !== '' && $d['shots'][$k]['speaker'] !== $speaker) { $listener = $d['shots'][$k]['speaker']; break; }
      if ($listener !== '') $who[] = $listener;
    } elseif ($kind === 'talk' && isset($x['listener']) && in_array($x['listener'], $who, true)) $listener = (string)$x['listener'];
    $who = array_slice($who, 0, ST_MAX_CHARS);
    $place = st_drama_line($x['place'] ?? '', 60);
    $shot = ['kind' => $kind, 'who' => $who, 'place' => in_array($place, $placeNames, true) ? $place : ($placeNames[0] ?? ''),
      'action' => st_drama_line($x['action'] ?? '', 300), 'line' => $kind === 'talk' ? $line : '', 'speaker' => $kind === 'talk' ? $speaker : '',
      'secs' => $kind === 'talk' && mb_strlen($line) > 90 ? 10 : 5] + ($listener !== '' ? ['listener' => $listener] : []);
    // Keep what the person already created for this shot when they edit the script.
    foreach (['job', 'check', 'redos', 'tries'] as $k) if (isset($x[$k])) $shot[$k] = $x[$k];
    if ($shot['action'] === '' && $shot['line'] === '') continue;
    $d['shots'][] = $shot;
  }
  if (count($d['shots']) < 3) return 'The script needs at least 3 shots.';
  return $d;
}

/** Asks the AI for a script. Returns the cleaned script or an error message. */
function st_drama_write(string $idea, int $minutes, string $tone, array $vault, array $avoid = []): array|string {
  if (st_demo()) return st_drama_clean([   // test mode (no AI service): a fixed sample script
    'title' => 'The Shoeshine Boy', 'logline' => 'A billionaire learns the young man who shines his shoes is his long-lost son.',
    'cast' => [['name' => 'Marcus', 'role' => 'billionaire, 60s', 'look' => 'Black man, 62, silver beard, navy three-piece suit', 'voice' => 'deep, calm Atlanta voice'],
               ['name' => 'Eli', 'role' => 'shoeshine man, 20', 'look' => 'Black man, 20, short dark twists, gray hoodie, tan canvas apron', 'voice' => 'warm, gentle young voice']],
    'places' => [['name' => 'Lobby', 'look' => 'marble office tower lobby, morning light']],
    'shots' => [['who' => ['Eli'], 'place' => 'Lobby', 'action' => 'Eli sets up his shoeshine box by the window.'],
                ['who' => ['Marcus', 'Eli'], 'place' => 'Lobby', 'action' => 'Marcus sits in the chair.', 'speaker' => 'Marcus', 'line' => 'Morning, Eli. Same as always.'],
                ['who' => ['Marcus', 'Eli'], 'place' => 'Lobby', 'action' => 'Eli smiles up at him.', 'speaker' => 'Eli', 'line' => 'Best shine in Atlanta, Mr. Hale.']]]);
  $shots = $minutes >= 2 ? '18 to 22' : '9 to 12';
  $rules = "You write vertical mini drama episodes (the short, emotional, twist-filled kind people binge on phones), for an AI video studio.\n"
    . "Write one episode of about $minutes minute" . ($minutes > 1 ? 's' : '') . " as $shots shots of about 5 seconds each.\n"
    . "Rules:\n- 2 to " . ST_DRAMA_CAST . " characters, all original: never real or famous people, never characters from films, shows, books or games.\n"
    . "- Each character: name, role in the story, look (age, build, skin tone, hair, the exact outfit they keep all episode) and voice (age, accent, warmth).\n"
    . "- 1 to 4 places, each with a look (what the camera sees, light, time of day).\n"
    . "- Each shot: who is in it (1 to 3 of the characters), place, action (what the camera sees, in one sentence), and either one spoken line"
    . " (speaker + line, at most 14 words, natural and easy to say) or no line (a silent, moving shot).\n"
    . "- Hook in the first shot, a twist near the end, end on a cliffhanger. Family-friendly: no violence, no gore, no sexual content.\n"
    . "- Only the characters who are in a shot appear in it. When someone speaks to another character, put that character in 'who' too (they can be seen from behind).\n"
    . "Reply with JSON only, no other text, exactly this shape:\n"
    . '{"title":"","logline":"","cast":[{"name":"","role":"","look":"","voice":""}],"places":[{"name":"","look":""}],'
    . '"shots":[{"who":[""],"place":"","action":"","speaker":"","line":""}]}';
  $prompt = "Story idea: $idea\nTone: " . ($tone !== '' ? $tone : 'heartfelt drama') . ($vault ? "\nThe creator asked for these saved characters: keep their names exactly: " . implode('; ', $vault) : '')
    . ($avoid ? "\nEvery other character gets a new name, never one of these: " . implode(', ', $avoid) : '');
  foreach ([ST_DRAMA_LLM, ST_DRAMA_LLM_FAST] as $model) {
    $r = st_fal('POST', 'https://fal.run/fal-ai/any-llm', ['model' => $model, 'system_prompt' => $rules, 'prompt' => $prompt] + ($model === ST_DRAMA_LLM ? ['reasoning' => true] : []));   // the main model refuses reasoning=false (422)
    $out = (string)($r['body']['output'] ?? '');
    if ($r['code'] === 200 && preg_match('/\{.*\}/s', $out, $m) && is_array($j = json_decode($m[0], true))) {
      $d = st_drama_clean($j);
      if (is_array($d)) return $d;
      st_log('drama script unusable', ['model' => $model, 'why' => $d]);
    } else st_log('drama script failed', ['model' => $model, 'code' => $r['code']]);
  }
  return 'Sorry, the script did not come out right. Please try again.';
}

/** The settings the page sends to api.php 'create' for one shot (top tools only). */
function st_drama_shot_plan(array $u, array $d, int $i): array|string {
  $s = $d['shots'][$i] ?? null;
  if (!$s) return 'That shot is not in the script.';
  $byName = array_column($d['cast'], null, 'name');
  $mine = array_column($u['chars'] ?? [], null, 'id');
  $missing = array_values(array_map(fn($c) => $c['name'], array_filter($d['cast'], fn($c) => $c['char'] === '' || !isset($mine[$c['char']]))));
  if ($missing) return 'Create and save your whole cast first (step 2): ' . implode(', ', $missing) . '.';
  $chars = [];
  foreach ($s['who'] as $n) {
    $cid = $byName[$n]['char'] ?? '';
    if ($cid === '' || !isset($mine[$cid])) return "Pick a saved character for $n first (step 2).";
    $chars[] = $cid;
  }
  $place = null;
  foreach ($d['places'] as $p) if ($p['name'] === $s['place']) $place = $p;
  if ($place && $place['char'] !== '' && isset($mine[$place['char']]) && count($chars) < ST_MAX_CHARS) $chars[] = $place['char'];
  $where = $place ? ($place['look'] !== '' ? $place['look'] : $place['name']) : '';
  $looks = implode(' ', array_map(fn($n) => $n . ': ' . ($byName[$n]['look'] ?? '') . '.', $s['who']));
  if ($s['kind'] === 'talk') {
    $voice = $byName[$s['speaker']]['voice'] ?? '';
    $prompt = 'Realistic vertical drama scene, static camera. ' . ($where !== '' ? "Setting: $where. " : '') . $s['action'] . ' '
      . $s['speaker'] . ' says' . ($voice !== '' ? ", in the voice of $voice" : '') . ': "' . $s['line'] . '" '
      . (($s['listener'] ?? '') !== '' ? $s['listener'] . ' is in the shot too, listening, seen over the shoulder or from behind, and does not speak. ' : '')
      . ST_LOOK_RULE . ' ' . $looks . ' Only these people are in the shot. Natural room sound, no music.';
    return ['tool' => 'video', 'model' => ST_DRAMA_TALK, 'prompt' => mb_substr($prompt, 0, 1400), 'chars' => implode(',', $chars), 'secs' => $s['secs'], 'shape' => 'tall', 'check' => 1, 'voice' => ''];
  }
  $prompt = 'Realistic cinematic vertical shot. ' . ($where !== '' ? "Setting: $where. " : '') . $s['action']
    . ' Natural, realistic movement. ' . $looks . ' Same faces and clothes throughout; only these people are in the shot, no one else enters. No text, no music.';
  return ['tool' => 'video', 'model' => ST_DRAMA_MOVE, 'prompt' => mb_substr($prompt, 0, 1400), 'chars' => implode(',', $chars), 'secs' => 5, 'shape' => 'tall'];
}

/** Price of every shot that is not done yet, at the person's prices (so the page can show the total before creating). */
function st_drama_quote(array $u, array $d): int {
  $atCost = st_at_cost($u); $sum = 0;
  foreach ($d['shots'] as $s) {
    if (($s['check']['pass'] ?? false) === true) continue;
    $m = st_model('video', $s['kind'] === 'talk' ? ST_DRAMA_TALK : ST_DRAMA_MOVE);
    [$price, $cost] = st_price($m, st_secs($m, (int)$s['secs']));
    $sum += $atCost ? $cost + ($s['kind'] === 'talk' ? ST_CHECK_COST : ST_FRAME_COST) : $price + ($s['kind'] === 'talk' ? ST_CHECK_PRICE : ST_FRAME_PRICE);
  }
  return $sum;
}

/** Cast check of one finished shot: 6 frames in one picture, compared with the saved pictures of everyone in the shot.
 *  Returns ['pass' => bool, 'problems' => [...], 'notes' => [...]] or null when the check could not run (not counted as a fail). */
function st_drama_cast_check(array $u, array $d, int $i): ?array {
  require_once __DIR__ . '/episode.php';   // st_ffmpeg()
  if (st_demo()) return ['pass' => true, 'problems' => [], 'notes' => ['Test mode: no real check.'], 'at' => date('c')];
  $s = $d['shots'][$i];
  $j = st_job((string)($s['job'] ?? ''));
  if (!$j || $j['uid'] !== $u['id'] || $j['status'] !== 'done' || empty($j['file'])) return null;
  $src = ST_PUB . '/' . basename($j['file']);
  if (!is_file($src)) return null;
  $tmp = st_dir('ep/chk_' . st_id(6));
  $sheet = st_pub_dir() . '/dchk_' . st_id(10) . '.jpg';
  try {
    $dur = (float)shell_exec(escapeshellarg(st_ffprobe()) . ' -v error -show_entries format=duration -of csv=p=0 ' . escapeshellarg($src));
    $dur = $dur > 0.5 ? $dur : 5.0;
    $frames = [];
    for ($k = 0; $k < 6; $k++) {
      $f = "$tmp/f$k.jpg";
      exec(escapeshellarg(st_ffmpeg()) . ' -v error -y -ss ' . sprintf('%.2f', $dur * ($k + 0.5) / 6) . ' -i ' . escapeshellarg($src) . ' -frames:v 1 -vf scale=360:-2 ' . escapeshellarg($f));
      if (is_file($f)) $frames[] = $f;
    }
    if (count($frames) < 3) return null;
    $m = new Imagick();
    foreach ($frames as $f) $m->readImage($f);
    $tile = $m->montageImage(new ImagickDraw(), '3x2+0+0', '360x640+4+4', Imagick::MONTAGEMODE_CONCATENATE, '0');
    $tile->setImageFormat('jpeg'); $tile->setImageCompressionQuality(82); $tile->writeImage($sheet);
    $byName = array_column($d['cast'], null, 'name');
    $mine = array_column($u['chars'] ?? [], null, 'id');
    $urls = [ST_SITE . '/m/' . basename($sheet)]; $who = [];
    foreach ($s['who'] as $n) {
      $c = $mine[$byName[$n]['char'] ?? ''] ?? null;
      if (!$c) continue;
      $urls[] = ST_SITE . '/m/' . $c['file'];
      $who[] = 'Picture ' . count($urls) . " is $n: " . ($byName[$n]['look'] ?? '');
    }
    // The rest of the cast too, marked as NOT in this shot, so a look-alike or a back view is compared, not guessed (test 2026-12-27).
    $others = [];
    foreach ($d['cast'] as $c) {
      if (in_array($c['name'], $s['who'], true) || !isset($mine[$c['char']]) || count($urls) >= 6) continue;
      $urls[] = ST_SITE . '/m/' . $mine[$c['char']]['file'];
      $others[] = 'Picture ' . count($urls) . ' is ' . $c['name'] . ' (NOT in this shot): ' . $c['look'];
    }
    $rules = 'You check one shot of an AI-made drama for casting mistakes. Picture 1 is 6 frames of the shot in order. '
      . 'The other pictures are the saved portraits of the people who should be in it. Reply with JSON only: '
      . '{"pass":true or false,"problems":["..."],"notes":["..."]}. PROBLEMS (pass false): a person who is clearly a different person '
      . 'from their portrait (face, skin tone, age, hair), a missing signature feature of their look, or an extra prominent person who is not '
      . 'in the cast list (people far in the background are fine). NOTES (still pass): small clothing differences, a person turned away. '
      . 'Someone seen only from behind or from the side passes ONLY if their hair color, hairstyle, build and clothes all clearly match '
      . 'their portrait; a different hair color or hairstyle (for example blonde instead of dark hair, loose hair instead of a ponytail) '
      . 'means a different person: that is a PROBLEM. Check every visible person, including anyone in the foreground or at the edge. '
      . 'Any clearly visible person who is not listed for this shot is a PROBLEM, even seen from behind, even if they might be another '
      . 'cast member: never assume who they are.';
    $prompt = "Who should be in this shot: " . implode(' | ', $who) . ($others ? "\nOther cast, who must NOT appear in this shot: " . implode(' | ', $others) : '') . "\nWhat happens: " . $s['action'] . ($s['line'] !== '' ? "\n{$s['speaker']} says: {$s['line']}" : '');
    $r = st_fal('POST', 'https://fal.run/fal-ai/any-llm/vision', ['model' => ST_DRAMA_LLM, 'system_prompt' => $rules, 'prompt' => $prompt, 'image_urls' => $urls, 'reasoning' => true]);   // required by this model (422 without it)
    $out = (string)($r['body']['output'] ?? '');
    if ($r['code'] !== 200 || !preg_match('/\{.*\}/s', $out, $mm) || !is_array($v = json_decode($mm[0], true)) || !isset($v['pass'])) {
      st_log('drama cast check unavailable', ['code' => $r['code']]);
      return null;
    }
    $clean = fn($a) => array_values(array_slice(array_map(fn($x) => st_drama_line($x, 200), array_filter((array)$a, 'is_string')), 0, 5));
    $res = ['pass' => (bool)$v['pass'], 'problems' => $clean($v['problems'] ?? []), 'notes' => $clean($v['notes'] ?? []), 'at' => date('c')];
    // Lip sync (re-test 2026-12-27: a shot passed the cast check with the speaker's mouth barely moving).
    // Off: in testing (2026-12-28) the vision model's verdicts disagreed with a frame-by-frame look (passed a bad shot, failed a good one).
    if (ST_DRAMA_LIPCHECK && $res['pass'] && $s['line'] !== '') {
      $l = st_drama_lip_check($src, $dur, $s + ['speakerLook' => (string)($byName[$s['speaker']]['look'] ?? '')], $tmp);
      if ($l === null) $res['notes'][] = 'The lip-sync check could not run for this shot.';
      elseif (!$l['pass']) { $res['pass'] = false; $res['problems'][] = 'Lip sync: ' . $l['problem']; }
      else $res['lips'] = true;
    }
    return $res;
  } catch (Throwable $e) {
    st_log('drama cast check error', ['err' => $e->getMessage()]);
    return null;
  } finally {
    @unlink($sheet);
    foreach (glob("$tmp/*") ?: [] as $f) @unlink($f);
    @rmdir($tmp);
  }
}

/** Does the speaker's mouth move with the voice? Close-ups of the mouth area across the shot, each with the voice level under it,
    judged by the vision model. Returns ['pass','problem'] or null when it cannot run (no face found, no tools). */
function st_drama_lip_check(string $src, float $dur, array $s, string $tmp): ?array {
  // 1. Where is the speaker's face? One full frame from the middle of the line, with a grid so the model can say where.
  $mid = "$tmp/mid.jpg";
  exec(escapeshellarg(st_ffmpeg()) . ' -v error -y -ss ' . sprintf('%.2f', $dur * 0.55) . ' -i ' . escapeshellarg($src)
    . ' -frames:v 1 -vf ' . escapeshellarg('scale=540:-2,drawgrid=w=iw/10:h=ih/10:t=1:c=yellow@0.5') . ' ' . escapeshellarg($mid));
  if (!is_file($mid)) return null;
  $midPub = st_pub_dir() . '/dlpf_' . st_id(10) . '.jpg'; copy($mid, $midPub);
  $r = st_fal('POST', 'https://fal.run/fal-ai/any-llm/vision', ['model' => ST_DRAMA_LLM, 'reasoning' => true,
    'system_prompt' => 'Find the face of the person who is speaking in this video frame. The yellow grid splits it into 10 columns and 10 rows. '
      . 'Reply with JSON only: {"x":0-1,"y":0-1,"w":0-1,"h":0-1} = the box around their face (forehead to chin) as fractions of the whole '
      . 'picture width and height (x,y = top-left corner), or {"none":true} if their face and mouth cannot be seen.',
    'prompt' => "The speaker is {$s['speaker']} (" . ($s['speakerLook'] ?? '') . "), who says: {$s['line']}. Other people in the frame are listening.",
    'image_urls' => [ST_SITE . '/m/' . basename($midPub)]]);
  @unlink($midPub);
  $face = preg_match('/\{.*\}/s', (string)($r['body']['output'] ?? ''), $mm) ? (array)json_decode($mm[0], true) : [];
  if ($r['code'] !== 200 || !$face) { st_log('drama lip face unavailable', ['code' => $r['code']]); return null; }
  if (!empty($face['none'])) return ['pass' => false, 'problem' => "{$s['speaker']}'s face is not visible while they speak."];
  $x = (float)($face['x'] ?? -1); $y = (float)($face['y'] ?? -1); $w = (float)($face['w'] ?? 0); $h = (float)($face['h'] ?? 0);
  if ($x < 0 || $y < 0 || $w <= 0.02 || $h <= 0.02 || $x + $w > 1.05 || $y + $h > 1.05) return null;
  // Square crop around the face, a little larger so a moving head stays in.
  $cx = $x + $w / 2; $cy = $y + $h / 2; $bw = min(1.0, $w * 1.6); $bh = min(1.0, $h * 1.4);
  $n = 16; $tiles = []; $levels = [];
  for ($k = 0; $k < $n; $k++) {
    $t = $dur * ($k + 0.5) / $n;
    $f = "$tmp/l$k.jpg";
    $vf = "crop='iw*$bw':'ih*$bh':'max(0,min(iw-out_w,iw*$cx-out_w/2))':'max(0,min(ih-out_h,ih*$cy-out_h/2))',scale=200:200:force_original_aspect_ratio=decrease,pad=200:200:(ow-iw)/2:(oh-ih)/2";
    exec(escapeshellarg(st_ffmpeg()) . ' -v error -y -ss ' . sprintf('%.2f', $t) . ' -i ' . escapeshellarg($src) . ' -frames:v 1 -vf ' . escapeshellarg($vf) . ' ' . escapeshellarg($f));
    $o = (string)shell_exec(escapeshellarg(st_ffmpeg()) . ' -v info -ss ' . sprintf('%.2f', max(0, $t - 0.15)) . ' -t 0.3 -i ' . escapeshellarg($src) . ' -vn -af volumedetect -f null - 2>&1');
    $db = preg_match('/mean_volume:\s*(-?[\d.]+) dB/', $o, $m) ? (float)$m[1] : -91.0;
    if (!is_file($f)) return null;
    $tiles[] = $f; $levels[] = max(0, min(1, ($db + 50) / 35));   // -50 dB = silent, -15 dB = loud speech
  }
  $sheet = st_pub_dir() . '/dlip_' . st_id(10) . '.jpg';
  try {
    $m = new Imagick();
    foreach ($tiles as $k => $f) {
      $im = new Imagick($f); $im->extentImage(200, 236, 0, 0);
      $dr = new ImagickDraw(); $dr->setFillColor('#ffffff'); $dr->rectangle(0, 200, 199, 235);
      $dr->setFillColor('#2563eb'); $dr->rectangle(2, 206, 2 + (int)(196 * $levels[$k]), 229); $im->drawImage($dr);
      $m->addImage($im);
    }
    $tile = $m->montageImage(new ImagickDraw(), '8x2+0+0', '200x236+3+3', Imagick::MONTAGEMODE_CONCATENATE, '0');
    $tile->setImageFormat('jpeg'); $tile->setImageCompressionQuality(85); $tile->writeImage($sheet);
    $rules = 'You check lip sync in one shot of an AI-made drama. The picture is 16 close-ups of the speaker\'s face in time order '
      . '(left to right, top row first), each with the voice level as a blue bar under it (long bar = speaking, no bar = silence). '
      . 'Reply with JSON only: {"pass":true or false,"problem":"..."}. FAIL when the mouth stays nearly still while the bars show speech, '
      . 'when the mouth keeps talking during clear silence, or when the close-ups do not show the speaker\'s mouth at all. '
      . 'Small timing differences and natural pauses are fine: pass.';
    $r = st_fal('POST', 'https://fal.run/fal-ai/any-llm/vision', ['model' => ST_DRAMA_LLM, 'system_prompt' => $rules,
      'prompt' => "The speaker is {$s['speaker']}, who says: {$s['line']}", 'image_urls' => [ST_SITE . '/m/' . basename($sheet)], 'reasoning' => true]);
    $out = (string)($r['body']['output'] ?? '');
    if ($r['code'] !== 200 || !preg_match('/\{.*\}/s', $out, $mm) || !is_array($v = json_decode($mm[0], true)) || !isset($v['pass'])) {
      st_log('drama lip check unavailable', ['code' => $r['code']]);
      return null;
    }
    return ['pass' => (bool)$v['pass'], 'problem' => st_drama_line($v['problem'] ?? 'the mouth does not follow the voice', 200)];
  } catch (Throwable $e) {
    st_log('drama lip check error', ['err' => $e->getMessage()]);
    return null;
  } finally {
    @unlink($sheet);
  }
}

/** What the page sees of a drama: the script plus each shot's job status and check result. */
function st_drama_public(array $u, array $d): array {
  foreach ($d['shots'] as $k => $s) {
    $j = !empty($s['job']) ? st_job($s['job']) : [];
    $d['shots'][$k]['status'] = $j ? (string)$j['status'] : '';
    $d['shots'][$k]['stage'] = $j ? (string)($j['stage'] ?? '') : '';
  }
  $d['quote'] = st_drama_quote($u, $d);
  return $d;
}

/** The 'drama' action of api.php. $in['do']: list, get, write, save, plan, link, check, delete. */
function st_drama_api(array $u, array $in): array {
  if (!st_beta($u, 'drama')) return ['ok' => false, 'error' => 'Mini Dramas is coming soon.', 'code' => 403];
  $do = (string)($in['do'] ?? '');
  if ($do === 'list') return ['ok' => true, 'dramas' => st_drama_list($u)];
  if ($do === 'write') {
    if (!st_rate_ok('drama-write:' . $u['id'], 20, 3600)) return ['ok' => false, 'error' => 'Please wait a few minutes and try again.', 'code' => 429];
    $idea = st_drama_line($in['idea'] ?? '', 1200);
    if (mb_strlen($idea) < 10) return ['ok' => false, 'error' => 'Tell us the story idea in a sentence or two.', 'code' => 422];
    if (($bad = st_safety($u, $idea, [], 'drama')) !== null) return ['ok' => false, 'error' => $bad, 'code' => 422];
    if (count(st_drama_list($u)) >= ST_DRAMA_MAX) return ['ok' => false, 'error' => 'You have ' . ST_DRAMA_MAX . ' Mini Dramas. Delete one first.', 'code' => 422];
    // Saved characters are reused only when the idea names them (Joseph, 2026-12-27: a name match alone put the
    // cartoon Emma in as a grown-up office cleaner). Every other role gets a new name, so it gets its own portrait.
    $all = array_values(array_unique(array_map(fn($c) => (string)$c['name'], array_filter($u['chars'] ?? [], fn($c) => st_vault_kind((string)($c['kind'] ?? '')) === 'char' && trim((string)$c['name']) !== ''))));
    $named = array_values(array_filter($all, fn($n) => preg_match('/(?<![\p{L}\p{N}])' . preg_quote($n, '/') . '(?![\p{L}\p{N}])/iu', $idea)));
    $avoid = array_values(array_diff($all, $named));
    $d = st_drama_write($idea, (int)($in['minutes'] ?? 1) >= 2 ? 2 : 1, st_drama_line($in['tone'] ?? '', 60), array_slice($named, 0, 6), array_slice($avoid, 0, 40));
    if (is_string($d)) return ['ok' => false, 'error' => $d, 'code' => 502];
    // Roles whose name matches a saved character use that character.
    $vaultIds = [];
    foreach ($u['chars'] ?? [] as $c) if (in_array($c['name'], $named, true) || st_vault_kind((string)($c['kind'] ?? '')) !== 'char') $vaultIds[mb_strtolower($c['name'])] = $c['id'];
    foreach ($d['cast'] as $k => $c) $d['cast'][$k]['char'] = $vaultIds[mb_strtolower($c['name'])] ?? '';
    foreach ($d['places'] as $k => $p) $d['places'][$k]['char'] = $vaultIds[mb_strtolower($p['name'])] ?? '';
    $d = ['id' => st_id(9), 'idea' => $idea, 'created' => date('c')] + $d;
    st_drama_save($u, $d);
    return ['ok' => true, 'drama' => st_drama_public($u, $d)];
  }
  $d = st_drama_get($u, (string)($in['id'] ?? ''));
  if (!$d) return ['ok' => false, 'error' => 'That Mini Drama was not found.', 'code' => 404];
  if ($do === 'get') return ['ok' => true, 'drama' => st_drama_public($u, $d)];
  if ($do === 'delete') { @unlink(st_drama_file($u['id'], $d['id'])); return ['ok' => true, 'dramas' => st_drama_list($u)]; }
  if ($do === 'save') {
    $s = json_decode((string)($in['script'] ?? ''), true);
    if (!is_array($s)) return ['ok' => false, 'error' => 'Bad request.', 'code' => 400];
    // Created shots stay linked to their place in the list (the page sends them back unchanged).
    $c = st_drama_clean($s);
    if (is_string($c)) return ['ok' => false, 'error' => $c, 'code' => 422];
    $text = $c['title'] . ' ' . implode(' ', array_map(fn($x) => $x['action'] . ' ' . $x['line'], $c['shots']));
    if (($bad = st_safety($u, mb_substr($text, 0, 3000), [], 'drama')) !== null) return ['ok' => false, 'error' => $bad, 'code' => 422];
    $d = ['id' => $d['id'], 'idea' => $d['idea'] ?? '', 'created' => $d['created'] ?? date('c')] + $c;
    st_drama_save($u, $d);
    return ['ok' => true, 'drama' => st_drama_public($u, $d)];
  }
  $i = (int)($in['shot'] ?? -1);
  if (!isset($d['shots'][$i])) return ['ok' => false, 'error' => 'That shot is not in the script.', 'code' => 422];
  if ($do === 'plan') {
    $p = st_drama_shot_plan($u, $d, $i);
    return is_string($p) ? ['ok' => false, 'error' => $p, 'code' => 422] : ['ok' => true, 'plan' => $p];
  }
  if ($do === 'link') {   // the page created this shot with api.php 'create': remember its job
    $jid = (string)($in['job'] ?? '');
    $j = st_job($jid);
    if (!$j || $j['uid'] !== $u['id'] || !in_array($jid, $u['jobs'] ?? [], true)) return ['ok' => false, 'error' => 'Not found.', 'code' => 404];
    $d['shots'][$i]['job'] = $jid;
    $d['shots'][$i]['tries'] = (int)($d['shots'][$i]['tries'] ?? 0) + 1;
    unset($d['shots'][$i]['check']);
    st_drama_save($u, $d);
    return ['ok' => true, 'drama' => st_drama_public($u, $d)];
  }
  if ($do === 'check') {   // the cast check of a finished shot
    if (!st_rate_ok('drama-check:' . $u['id'], 120, 3600)) return ['ok' => false, 'error' => 'Please wait a few minutes and try again.', 'code' => 429];
    $c = st_drama_cast_check($u, $d, $i);
    if ($c === null) return ['ok' => false, 'error' => 'The cast check could not run right now. Please try again in a minute.', 'code' => 503];
    $d['shots'][$i]['check'] = $c;
    $redo = false;
    // First failure of this shot: its credits come back so it can be created again at no charge.
    if (!$c['pass'] && (int)($d['shots'][$i]['redos'] ?? 0) < 1) {
      $j = st_job((string)$d['shots'][$i]['job']);
      if ($j && empty($j['refunded']) && (int)($j['cost'] ?? 0) > 0) {
        st_credit($u['id'], (int)$j['cost'], 'refund: Mini Drama shot failed the cast check', 'refund:' . $j['id']);
        $j['refunded'] = true; st_save_job($j);
      }
      $d['shots'][$i]['redos'] = 1;
      $redo = true;
    }
    st_drama_save($u, $d);
    return ['ok' => true, 'drama' => st_drama_public($u, $d), 'redo' => $redo, 'credits' => st_user($u['id'])['credits']];
  }
  return ['ok' => false, 'error' => 'Bad request.', 'code' => 400];
}
