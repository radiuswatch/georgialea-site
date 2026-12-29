<?php
/* Rocket Ads (Joseph, 2026-12-28): "a Content Ads bundle that only creates UGC and voiceover ads on the fly they can choose music or
 * not"; "they will generate anywhere from 10 to 20 to 30 ads ... a drop down box"; "Use same pricing as studio all credits are pulled
 * from their [account] ... it's the ad pack on steroids"; "Name it (Rocket Ads) this is the tab for the studio sidebar once they open
 * it it can be saved to their Home Screen". Page: rocket.html (a home-screen web app, same sign-in and credits as the studio).
 *
 * One product (Brand Vault, or a new photo saved there) + a line about it -> 10, 20 or 30 finished tall video ads:
 *  - 'ugc': a saved person films a casual selfie video holding the product and talks about it (Seedance 2.5 with the person's saved
 *    natural voice), 15 seconds. The presenter speaks for the brand, never as a customer (no fake reviews).
 *  - 'vo' : an ad picture of the product (GPT Image 2) brought to life (Kling 3 Pro, 10 s), a voiceover (a studio voice or a saved
 *    person's voice) and the headline on screen.
 *  - optional music under every ad (its own track per ad) and an optional last line on screen (website or "Order today").
 * Each ad is one job (tool 'rocket', model 'ugc' or 'vo') whose parts run as hidden child jobs (cost 0; the ad was paid for once).
 * When the parts are ready the ad is put together on our server with ffmpeg in the background (episode-run.php <id> rocket).
 * Price: the studio's normal price of every part, shown before anything is created. A failed ad gives its credits back. */
declare(strict_types=1);

const ST_RK_BUILDS = 1;   // ads put together at the same time on our server
const ST_RK_COUNTS = [10, 20, 30];
/* Where the ads will be posted (Joseph, 2026-12-28: "Allow them to choose what platform it's for so the size is correct for posting there").
 * id => [label, final width, final height, shape the parts are created in, word for the picture prompt]. The parts are created in the
 * closest shape the tools offer and the builder fits them to the exact size (4:5 comes from square: only the sides are trimmed). */
const ST_RK_SIZES = [
  'tall'    => ['TikTok, Reels, Shorts and Stories', 1080, 1920, 'tall', 'vertical'],   // the page offers tall, feed, square and youtube
  'tiktok'  => ['TikTok', 1080, 1920, 'tall', 'vertical'],
  'reels'   => ['Instagram or Facebook Reels', 1080, 1920, 'tall', 'vertical'],
  'shorts'  => ['YouTube Shorts', 1080, 1920, 'tall', 'vertical'],
  'stories' => ['Instagram or Facebook Stories', 1080, 1920, 'tall', 'vertical'],
  'feed'    => ['Facebook or Instagram feed post', 1080, 1350, 'square', 'square'],
  'square'  => ['Square post (Facebook, LinkedIn, X)', 1080, 1080, 'square', 'square'],
  'youtube' => ['YouTube, X or website (wide)', 1920, 1080, 'wide', 'wide'],
];
const ST_RK_TYPES = ['ugc', 'vo', 'mix'];
const ST_RK_VO_SECS = 10;
const ST_RK_UGC_SECS = 15;
const ST_RK_MUSIC_SECS = 30;   // the music tool's shortest track; trimmed to the ad
const ST_RK_MOODS = ['upbeat' => 'upbeat, bright modern pop', 'chill' => 'calm, warm lo-fi', 'inspiring' => 'inspiring, uplifting cinematic', 'fun' => 'playful, bouncy and fun',
  'acoustic' => 'warm acoustic guitar, cozy and homey', 'elegant' => 'elegant, luxurious piano and soft strings', 'energetic' => 'high-energy electronic dance with a driving beat',
  'hiphop' => 'smooth, confident hip-hop beat', 'jazz' => 'smooth, relaxed and classy jazz', 'country' => 'light, friendly country with acoustic guitar',
  'latin' => 'sunny, lively Latin pop', 'dreamy' => 'soft, dreamy ambient pads', 'pro' => 'clean, modern and professional corporate'];
/* Where the UGC presenter films (each ad takes the next one). */
const ST_RK_PLACES = [
  'at home in a bright, cozy living room with soft daylight', 'in a clean, sunny kitchen', 'outdoors on a sunny sidewalk with a blurred street behind',
  'sitting in a parked car, daylight through the windows', 'at a tidy desk in a bright home office', 'in a park with soft green trees behind, golden light',
  'in a cozy bedroom with warm lamp light', 'in a bright, modern shop or studio space'];
/* Spoken-word fallbacks when the writing AI is not available ({p} = product name). */
const ST_RK_FALLBACK = ['Looking for something new? Meet {p}. {a}', 'Here is a quick one for you. {p}. {a}', 'You have to see this. {p}. {a}',
  'Little upgrade, big difference. {p}. {a}', 'This is {p}. {a}', 'Say hello to {p}. {a}'];

/** [price, our cost] in credits for one ad. $extra: the same ad in another platform size reuses the first one's voiceover and music
 * (Joseph: "Same ad each platform no mixing"), so only the picture and video parts are created and charged again. */
function st_rk_parts(string $type, bool $music, bool $extra = false): array {
  $add = fn(array $a, array $b) => [$a[0] + $b[0], $a[1] + $b[1]];
  $t = $type === 'ugc' ? st_price(st_model('video', 'seed25'), ST_RK_UGC_SECS)
    : $add(st_price(st_model('image', 'gptimg'), 0), st_price(st_model('video', 'kling3pro'), ST_RK_VO_SECS));
  if ($extra) return $t;
  if ($type !== 'ugc') $t = $add($t, st_price(st_model('voice', 'speech'), 0));
  return $music ? $add($t, st_price(st_model('voice', 'music'), ST_RK_MUSIC_SECS)) : $t;
}
function st_rk_price(array $u, string $type, bool $music, bool $extra = false): array {
  [$p, $c] = st_rk_parts($type, $music, $extra);
  return [st_at_cost($u) ? max(1, (int)$c) : (int)$p, (int)$c];
}
/** The ad types of a run, in order: 'mix' takes turns (UGC first). */
function st_rk_plan(string $type, int $n): array {
  $o = []; for ($i = 0; $i < $n; $i++) $o[] = $type === 'mix' ? ($i % 2 ? 'vo' : 'ugc') : $type; return $o;
}
/** Headline + spoken words for every ad of the run, from only what the person wrote. Returns [['h' => ..., 's' => ...], ...]. */
function st_rk_scripts(string $name, string $about, string $offer, array $kinds, string $style = ''): array {
  $out = []; $n = count($kinds);
  if (!st_demo()) {
    $want = implode(',', array_map(fn($k) => $k === 'ugc' ? 'U' : 'V', $kinds));
    $rules = 'You write short social media video ads. Reply with JSON only: {"ads":[{"h":"...","s":"..."}]} with exactly ' . $n . ' items, in the order of this '
      . 'list of kinds: ' . $want . '. "h" is an on-screen headline, 2 to 7 words. "s" is the spoken words. Kind U: a casual selfie video by the brand\'s presenter, '
      . '28 to 36 words, warm and natural, like telling a friend a quick tip. Kind V: a voiceover over the product, 18 to 24 words, clear and upbeat. '
      . 'Every ad must use a different hook (a question, a problem solved, a benefit, a feeling, curiosity, a simple invitation) and different words. '
      . 'Start with the hook, say what it is and who it is for, end with a short invitation to try it. The presenter speaks for the brand: never say they '
      . 'bought, used or reviewed it as a customer; no testimonials. Use only facts the person gave. Never invent prices, discounts, ratings, reviews, awards, '
      . 'health claims or numbers; mention the offer only if one is given, copied exactly. Never use the word "make"; say "create" instead. '
      . 'Plain everyday words, no hashtags, no emoji, no quotation marks. Kind U lines are spoken by an AI presenter that mispronounces hard words, so in '
      . 'kind U never use: other brand or app names, website addresses, hyphenated words, abbreviations or letters read one by one, or numbers written '
      . 'as digits (write them as words). The product name itself is fine.';
    $r = st_fal('POST', 'https://fal.run/fal-ai/any-llm', ['model' => 'google/gemini-2.5-flash', 'system_prompt' => $rules,
      'prompt' => "Product: $name\nAbout it: $about\nOffer: " . ($offer !== '' ? $offer : '(none)')
        . ($style !== '' ? "\nHow the owner wants the ads (follow it, but the rules above always come first): $style" : '')]);
    $txt = (string)($r['body']['output'] ?? '');
    if ($r['code'] === 200 && preg_match('/\{.*\}/s', $txt, $mm) && is_array($v = json_decode($mm[0], true)) && is_array($v['ads'] ?? null))
      foreach (array_values($v['ads']) as $i => $a) {
        if ($i >= $n) break;
        $h = trim(preg_replace('/["\x{201C}\x{201D}#]/u', '', (string)($a['h'] ?? ''))); $s = trim(preg_replace('/["\x{201C}\x{201D}#]/u', '', (string)($a['s'] ?? '')));
        $s = preg_replace('/\bmak(e|es|ing)\b/i', 'creat$1', $s); $w = str_word_count($s);
        [$lo, $hi] = $kinds[$i] === 'ugc' ? [15, 45] : [10, 30];
        $out[$i] = $h !== '' && mb_strlen($h) <= 60 && $w >= $lo && $w <= $hi ? ['h' => $h, 's' => $s] : null;
      }
  }
  // Check 1 (Joseph, 2026-12-28: "add them"): spoken lines with words the talking tool says wrong are written again once, then softened.
  $bad = [];
  foreach ($out as $i => $a) if ($a && $kinds[$i] === 'ugc' && st_rk_hard_words($a['s'], $name)) $bad[$i] = $a['s'];
  if ($bad && !st_demo()) {
    $r = st_fal('POST', 'https://fal.run/fal-ai/any-llm', ['model' => 'google/gemini-2.5-flash', 'system_prompt' => 'Rewrite each line so an AI presenter can '
      . 'say it clearly: same meaning and about the same length, plain everyday words. Remove other brand or app names (say "your chat", "your favorite '
      . 'apps"), website addresses, hyphens, abbreviations and digits (write numbers as words). Keep the product name "' . $name . '" as it is. Never use the '
      . 'word "make". Reply with JSON only: {"lines":["...", ...]} in the same order.', 'prompt' => json_encode(array_values($bad))]);
    $txt = (string)($r['body']['output'] ?? '');
    if ($r['code'] === 200 && preg_match('/\{.*\}/s', $txt, $mm) && is_array($v = json_decode($mm[0], true)) && is_array($v['lines'] ?? null)) {
      $new = array_values($v['lines']);
      foreach (array_keys($bad) as $k => $i) { $t = trim(preg_replace('/["\x{201C}\x{201D}#]/u', '', (string)($new[$k] ?? '')));
        $t = preg_replace('/\bmak(e|es|ing)\b/i', 'creat$1', $t);
        if ($t !== '' && str_word_count($t) >= 15 && str_word_count($t) <= 45 && count(st_rk_hard_words($t, $name)) < count(st_rk_hard_words($out[$i]['s'], $name))) $out[$i]['s'] = $t; }
    }
  }
  foreach ($out as $i => $a) if ($a && $kinds[$i] === 'ugc') $out[$i]['s'] = st_rk_soften($a['s'], $name);
  $a = rtrim($about, '. ') . '.';
  for ($i = 0; $i < $n; $i++) if (empty($out[$i])) {
    $s = str_replace(['{p}', '{a}'], [$name, $a], ST_RK_FALLBACK[$i % count(ST_RK_FALLBACK)]) . ($offer !== '' ? " $offer." : '') . ' Take a look today.';
    $out[$i] = ['h' => str_replace('{p}', $name, ST_AD_FALLBACK[$i % count(ST_AD_FALLBACK)]), 's' => $s];
  }
  ksort($out); return array_values($out);
}
/** Words an AI presenter tends to say wrong ("ChatGPTE", "voice posts"); words of the product name are allowed. */
function st_rk_hard_words(string $s, string $name): array {
  $ok = array_map('mb_strtolower', preg_split('/[^\p{L}\p{N}.\-]+/u', $name) ?: []);
  preg_match_all('/\b[\w.]+\.(?:com|net|org|ai|io|co|app|vip|shop|store)\b|\b\w+(?:-\w+)+\b|\b[a-z]*[A-Z][a-z]+[A-Z]\w*\b|\b[a-z]+[A-Z]\w*\b|\b[A-Z]{2,}s?\b|\S*\d\S*|[&%$\/+@]/u', $s, $m);
  return array_values(array_unique(array_filter($m[0], fn($w) => !in_array(mb_strtolower($w), $ok, true))));
}
/** Last safety net for spoken lines: web addresses become "our website", hyphens become spaces. */
function st_rk_soften(string $s, string $name): string {
  $s = preg_replace('/\b[\w.]+\.(?:com|net|org|ai|io|co|app|vip|shop|store)\b/i', 'our website', $s);
  return preg_replace_callback('/\b\w+(?:-\w+)+\b/u', fn($m) => mb_stripos($name, $m[0]) !== false ? $m[0] : str_replace('-', ' ', $m[0]), $s);
}
/** Check 2: look at the ad picture before paying for the moving shot. Returns '' when it looks right (or the check is unavailable), else why not. */
function st_rk_pic_problem(string $name, string $file, string $url = ''): string {
  if (st_demo() || st_config()['fal_key'] === '') return '';
  $r = st_fal('POST', 'https://fal.run/fal-ai/any-llm/vision', ['model' => 'google/gemini-2.5-flash', 'image_urls' => [$url !== '' ? $url : ST_SITE . '/m/' . $file],
    'system_prompt' => 'You check advertising photos before they are animated. Fail the photo if any of these is true: the product appears more than once '
      . '(for an app or phone screen: more than one phone or screen); there is a large body mistake anyone would see at a glance (three or more hands, a hand melted into the product, a twisted face); never count fingers and never fail normal-looking hands; there are large letters, words or logos '
      . 'anywhere except on the product itself; large, easy-to-read words on the product are clearly misspelled or nonsense; the product is cut off or '
      . 'hard to see. Small text on a screen or label that is too small to read when the photo is shown on a phone is normal: never fail a photo for that. Reply with JSON only: {"ok":true} or {"ok":false,"why":"short reason"}.',
    'prompt' => "The product is: $name"]);
  $out = (string)($r['body']['output'] ?? '');
  if ($r['code'] !== 200 || !preg_match('/\{.*\}/s', $out, $m) || !is_array($v = json_decode($m[0], true)) || !isset($v['ok'])) { st_log('rocket picture check unavailable', ['code' => $r['code']]); return ''; }
  return $v['ok'] ? '' : mb_substr((string)($v['why'] ?? 'looks wrong'), 0, 120);
}
function st_rk_ugc_prompt(string $who, string $name, string $script, string $place): string {
  return "$who films a casual selfie video for social media $place, holding the phone at arm's length with one hand and the product $name in the "
    . "other hand, showing it to the camera for a moment while talking. Slightly high angle, close, head and upper body, tiny natural handheld movement. "
    . "The product looks exactly like its picture and appears only once: exactly one of it, in one hand (if the product is an app or a phone screen, "
    . "that is the only phone you see; the filming phone is never in the shot). Eyes fully open, looking into the lens, quick natural blinks. Nobody else is in the scene; only $who "
    . "speaks, warm, upbeat and genuine, at a relaxed natural pace: \"$script\" After the last word, a warm closed-mouth smile and holding still. "
    . 'No music, no text, no camera cuts.';
}
function st_rk_pic_prompt(string $name, array $brand, string $scene, string $style = '', string $orient = 'vertical'): string {
  $cols = $brand['colors'] ? ' Accents in the brand colors ' . implode(', ', $brand['colors']) . '.' : '';
  if ($style !== '') $scene .= '. The owner\'s wishes for the look: ' . mb_substr($style, 0, 300);
  return "A premium $orient advertising photo of $name. Scene: $scene. The product $name is the hero, large and sharp, exactly like its picture.$cols "
    . 'Leave calm empty space in the top fifth of the picture. No words, no letters, no logos, no watermark anywhere.';
}

/** A hidden part of an ad (a normal job that is not listed in Your creations and costs nothing on its own). */
function st_rk_child(array $p, string $k): array {
  $x = $p['spec'][$k];
  if ($k === 'vid') $x['photo'] = ST_SITE . '/m/' . $p['pic_file'];
  $j = $x + ['id' => st_id(12), 'uid' => $p['uid'], 'cost' => 0, 'style' => 'none', 'shape' => 'tall', 'photo' => '', 'secs' => 0, 'after' => '',
    'shots' => [], 'chars' => [], 'endpic' => '', 'ext_url' => '', 'check' => false, 'status' => 'new', 'demo' => $p['demo'], 'created' => date('c'),
    'ip' => $p['ip'] ?? '', 'free' => false, 'child' => $p['id'], 'label' => 'Rocket Ads part'];
  $j = st_submit($j); unset($j['photo']);
  st_save_job($j);
  return $j;
}
/** One Rocket ad: start its parts. */
function st_rk_start(array $j): array {
  foreach (array_keys($j['spec']) as $k) {
    if ($k === 'vid') { $j['parts'][$k] = ['id' => '', 'tries' => 0]; continue; }   // waits for the picture
    $c = st_rk_child($j, $k); $j['parts'][$k] = ['id' => $c['id'], 'tries' => 1];
  }
  $j['status'] = 'running'; $j['stage'] = 'parts'; $j['progress'] = 'Creating the parts';
  return $j;
}
/** Called by st_advance for tool 'rocket'. */
function st_rk_step(array $j): array {
  if (time() - strtotime($j['created']) > 90 * 60) { $j['status'] = 'failed'; $j['error'] = 'Took longer than 90 minutes.'; return $j; }
  if (time() - (int)($j['checked'] ?? 0) < 3) return $j;
  $j['checked'] = time();
  if (($j['stage'] ?? '') === 'mix') return st_rk_mix_poll($j);
  $ready = true; $files = [];
  foreach ($j['parts'] as $k => $x) {
    if ($x['id'] === '') { $ready = false; continue; }
    $c = st_job($x['id']);
    if ($c && $c['status'] === 'running') $c = st_advance($x['id']);
    if (!$c || $c['status'] === 'failed') {
      if (!isset($j['spec'][$k])) { $j['status'] = 'failed'; $j['error'] = 'The shared ' . $k . ' failed.'; return $j; }   // made by the first platform set
      if ($x['tries'] >= 2) { $j['status'] = 'failed'; $j['error'] = 'Part ' . $k . ' failed: ' . (string)($c['error'] ?? '?'); return $j; }
      $n = st_rk_child($j, $k); $j['parts'][$k] = ['id' => $n['id'], 'tries' => $x['tries'] + 1]; $ready = false;   // one more try
    } elseif ($c['status'] !== 'done') $ready = false;
    else $files[$k] = (string)$c['file'];
  }
  if (isset($j['parts']['vid']) && $j['parts']['vid']['id'] === '' && isset($files['pic'])) {
    if ((int)($j['pic_redos'] ?? 0) < 2 && ($why = st_rk_pic_problem((string)($j['form']['name'] ?? ''), $files['pic'])) !== '') {
      st_log('rocket picture redone', ['job' => $j['id'], 'why' => $why]);   // a new picture costs us 6 credits; the moving shot about 140
      @unlink(ST_PUB . '/' . basename($files['pic']));
      $j['pic_redos'] = (int)($j['pic_redos'] ?? 0) + 1;
      $c = st_rk_child($j, 'pic'); $j['parts']['pic'] = ['id' => $c['id'], 'tries' => 1]; $j['progress'] = 'Creating a better picture';
      return $j;
    }
    $j['pic_file'] = $files['pic'];
    $c = st_rk_child($j, 'vid'); $j['parts']['vid'] = ['id' => $c['id'], 'tries' => 1]; $j['progress'] = 'Bringing the picture to life';
    return $j;
  }
  if (!$ready) return $j;
  $j['files'] = $files;
  if ($j['demo']) { $src = $files['vid'] ?? $files['talk'] ?? ''; if ($src !== '' && @copy(ST_PUB . "/$src", ST_PUB . "/{$j['id']}.mp4")) { $j['status'] = 'done'; $j['file'] = "{$j['id']}.mp4"; } else { $j['status'] = 'failed'; $j['error'] = 'Demo sample missing.'; } return $j; }
  // At most ST_RK_BUILDS ads are put together at once (2026-12-28: 10 at once ran the hosting account out of processes).
  $id = $j['id'];
  $go = st_locked('rk-build', function () use ($id) {
    $busy = 0;
    foreach (glob(ST_DATA . '/rk/*/status.json') ?: [] as $f) { $s = st_read($f, []);
      if (($s['state'] ?? '') === 'running' && time() - (int)($s['t'] ?? 0) < 10 * 60) $busy++; }
    if ($busy >= ST_RK_BUILDS) return false;
    st_write(st_dir('rk/' . $id) . '/status.json', ['state' => 'running', 'step' => 'Putting your ad together', 't' => time()]);
    return true;
  });
  if (!$go) { $j['progress'] = 'Waiting for its turn to be put together'; return $j; }
  $dir = st_dir('rk/' . $j['id']);
  st_save_job($j);   // the builder reads the part files from the job
  $php = getenv('STUDIO_PHP') ?: (is_file('/usr/local/bin/php') ? '/usr/local/bin/php' : 'php');
  $env = getenv('STUDIO_HOME') ? 'STUDIO_HOME=' . escapeshellarg((string)getenv('STUDIO_HOME')) . ' ' : '';
  foreach (['STUDIO_FFMPEG', 'STUDIO_FFPROBE'] as $k) if (getenv($k)) $env .= $k . '=' . escapeshellarg((string)getenv($k)) . ' ';
  exec($env . 'nohup ' . escapeshellarg($php) . ' ' . escapeshellarg(__DIR__ . '/episode-run.php') . ' ' . escapeshellarg($j['id']) . ' rocket > ' . escapeshellarg("$dir/run.log") . ' 2>&1 &');
  $j['stage'] = 'mix'; $j['progress'] = 'Putting your ad together';
  return $j;
}
function st_rk_mix_poll(array $j): array {
  $dir = ST_DATA . '/rk/' . $j['id'];
  $s = st_read("$dir/status.json", []);
  if (($s['state'] ?? '') === 'done' && is_file(ST_PUB . '/' . $j['id'] . '.mp4')) {
    $j['status'] = 'done'; $j['file'] = $j['id'] . '.mp4'; $j['secs'] = (int)($s['secs'] ?? 0); unset($j['progress']);
    // The ad is finished: its moving shot, voice and music are not needed any longer (disk). The picture and the talking clip stay.
    foreach (['vid', 'voice', 'music'] as $k) if (!empty($j['files'][$k]) && ($k === 'vid' || empty($j['shared']))) @unlink(ST_PUB . '/' . basename($j['files'][$k]));   // shared voice/music is used by the other platform sets
    foreach (glob("$dir/*") ?: [] as $f) if (basename($f) !== 'status.json' && basename($f) !== 'run.log') @unlink($f);
  } elseif (($s['state'] ?? '') === 'failed') {
    $err = (string)($s['error'] ?? 'Could not put the ad together.');
    if ((preg_match('/temporarily unavailable|Cannot allocate|Resource|fork/i', $err) || trim($err) === 'ffmpeg:') && (int)($j['build_tries'] ?? 0) < 3) {
      $j['build_tries'] = (int)($j['build_tries'] ?? 0) + 1; $j['stage'] = 'parts'; $j['progress'] = 'Waiting for its turn to be put together';
      @unlink("$dir/status.json"); return $j;   // the server was busy: try again
    }
    $j['status'] = 'failed'; $j['error'] = $err;
  }
  elseif (time() - (int)($s['t'] ?? time()) > 10 * 60) { $j['status'] = 'failed'; $j['error'] = 'The ad builder stopped answering.'; }
  return $j;
}

/* ---------- putting one ad together (runs in episode-run.php) ---------- */
function st_rk_build(string $id): void {
  $j = st_job($id);
  if (!$j || ($j['tool'] ?? '') !== 'rocket') throw new RuntimeException('Job not found.');
  $sz = ST_RK_SIZES[$j['size'] ?? 'tall'] ?? ST_RK_SIZES['tall'];
  $dir = st_dir('rk/' . $id); $F = $j['files']; $W = $sz[1]; $H = $sz[2]; $ff = escapeshellarg(st_ffmpeg());
  $pub = fn($k) => ST_PUB . '/' . basename((string)$F[$k]);
  $st = fn($step) => st_write("$dir/status.json", ['state' => 'running', 'step' => $step, 't' => time()]);
  $st('Putting your ad together');
  $vin = $j['model'] === 'vo' ? $pub('vid') : $pub('talk');
  $vp = st_ep_probe($vin); if ($vp['dur'] <= 0) throw new RuntimeException('The video part is empty.');
  if ($j['model'] === 'vo') { $ap = st_ep_probe($pub('voice')); $D = round(min(max($ap['dur'] + 1.0, 6.0), 15.0), 2); }
  else $D = round(min($vp['dur'], 20.0), 2);
  // Text pictures: the headline near the top (voiceover ads) and the last line near the bottom for the last 3 seconds.
  $ins = ['-i ' . escapeshellarg($vin)]; $n = 1; $over = '';
  $base = "[0:v]scale=$W:$H:force_original_aspect_ratio=increase,crop=$W:$H,fps=30,tpad=stop_mode=clone:stop_duration=8,trim=duration=$D,setpts=PTS-STARTPTS[v0]";
  $cur = 'v0';
  if ($j['model'] === 'vo' && ($j['headline'] ?? '') !== '') {
    st_rk_head_png("$dir/head.png", $W, $H, (string)$j['headline'], $H < $W ? 72 : 84, $H > $W * 1.5 ? 0.13 : 0.1);   // dark band: readable on bright scenes
    // Single still pictures: overlay keeps showing the last frame (a looped input ran ahead of the video and the host killed ffmpeg for memory).
    $ins[] = '-i ' . escapeshellarg("$dir/head.png"); $over .= ";[$cur][$n:v]overlay=0:0[v$n]"; $cur = "v$n"; $n++;
  }
  if (($j['endtext'] ?? '') !== '') {
    st_rk_end_png("$dir/end.png", $W, $H, (string)$j['endtext'], $H < $W ? 60 : 70, $H > $W * 1.5 ? 0.84 : 0.86);
    $from = max(0, $D - 3);
    $ins[] = '-i ' . escapeshellarg("$dir/end.png"); $over .= ";[$cur][$n:v]overlay=0:0:enable='gte(t,$from)'[v$n]"; $cur = "v$n"; $n++;
  }
  // Sound: the voiceover (from 0.3 s) or the talking clip's own sound, with the music quietly under it.
  $aud = [];
  if ($j['model'] === 'vo') { $ins[] = '-i ' . escapeshellarg($pub('voice')); $aud[] = "[$n:a]aresample=48000,adelay=300|300,apad[a$n]"; $al = ["[a$n]"]; $n++; }
  else { $aud[] = $vp['audio'] ? '[0:a]aresample=48000,apad[a0]' : 'anullsrc=r=48000:cl=stereo[a0]'; $al = ['[a0]']; }
  $mf = !empty($F['music']) ? $pub('music') : (!empty($j['ownmusic']) && is_file(ST_PUB . '/' . basename((string)$j['ownmusic'])) ? ST_PUB . '/' . basename((string)$j['ownmusic']) : '');   // created music, or their own upload
  if ($mf !== '') {
    $fo = max(0, $D - 1.5);
    $ins[] = '-i ' . escapeshellarg($mf); $aud[] = "[$n:a]aresample=48000,volume=0.16,afade=t=in:d=0.4,afade=t=out:st=$fo:d=1.5[a$n]"; $al[] = "[a$n]"; $n++;
  }
  $mix = count($al) > 1 ? implode('', $al) . 'amix=inputs=' . count($al) . ':duration=first:normalize=0,alimiter=limit=0.95,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[aout]'
    : $al[0] . 'loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[aout]';   // about -16 LUFS, the level social apps expect
  $graph = $base . $over . ';' . implode(';', $aud) . ';' . $mix;
  $out = ST_PUB . "/$id.mp4";
  st_ep_sh("$ff -y -v error -filter_threads 1 " . implode(' ', $ins) . ' -filter_complex ' . escapeshellarg($graph) . " -map '[$cur]' -map '[aout]' -t $D " . st_ep_enc() . ' -threads 2 -movflags +faststart ' . escapeshellarg("$dir/out.mp4"));
  if (!@rename("$dir/out.mp4", $out)) throw new RuntimeException('Could not save the ad.');
  st_write("$dir/status.json", ['state' => 'done', 'step' => 'Done', 'secs' => (int)round($D), 't' => time()]);
}

/** The end text on a dark rounded band, so the web address stays readable on any picture (rule 15), even a white phone screen. */
/** The headline on a dark rounded band (one or two lines), so it reads on any background (Joseph's ads, 2026-12-28). */
function st_rk_head_png(string $path, int $w, int $h, string $text, int $size, float $y0): void {
  // Same wrapping and line places as the earlier plain headline (st_ep_text_png), now on a dark rounded band.
  $im = new Imagick(); $im->newImage($w, $h, new ImagickPixel('transparent')); $im->setImageFormat('png');
  $d = new ImagickDraw(); $d->setFont(ST_EP_FONT);
  $wrap = function (int $sz) use ($im, $d, $text, $w): array {
    $d->setFontSize($sz); $lines = []; $cur = '';
    foreach (preg_split('/\s+/', trim($text)) as $word) { $try = $cur === '' ? $word : "$cur $word";
      if ($cur !== '' && $im->queryFontMetrics($d, $try)['textWidth'] > $w * 0.86) { $lines[] = $cur; $cur = $word; } else $cur = $try; }
    if ($cur !== '') $lines[] = $cur; return $lines; };
  $lines = $wrap($size);
  while ($size > 40 && count($lines) > 2) { $size -= 4; $lines = $wrap($size); }
  $d->setFontSize($size); $tw = max(array_map(fn($l) => $im->queryFontMetrics($d, $l)['textWidth'], $lines));
  $lh = $size * 1.3; $n = count($lines); $base = fn($i) => $h * $y0 - $n * $lh / 2 + ($i + 1) * $lh - $size * 0.25;
  $px = $size * 0.6; $py = $size * 0.35;
  $b = new ImagickDraw(); $b->setFillColor(new ImagickPixel('rgba(0,0,0,0.62)'));
  $b->roundRectangle($w / 2 - $tw / 2 - $px, $base(0) - $size * 0.8 - $py, $w / 2 + $tw / 2 + $px, $base($n - 1) + $size * 0.25 + $py, $size * 0.5, $size * 0.5);
  $im->drawImage($b);
  $d->setFillColor(new ImagickPixel('#ffffff')); $d->setTextAlignment(Imagick::ALIGN_CENTER);
  foreach ($lines as $k => $l) $im->annotateImage($d, $w / 2, $base($k), 0, $l);
  $im->writeImage($path); $im->clear();
}
function st_rk_end_png(string $path, int $w, int $h, string $text, int $size, float $y0): void {
  $im = new Imagick(); $im->newImage($w, $h, new ImagickPixel('transparent')); $im->setImageFormat('png');
  $d = new ImagickDraw(); $d->setFont(ST_EP_FONT); $d->setFontSize($size);
  while ($size > 30 && $im->queryFontMetrics($d, $text)['textWidth'] > $w * 0.8) { $size -= 4; $d->setFontSize($size); }
  $tw = $im->queryFontMetrics($d, $text)['textWidth']; $cy = $h * $y0;
  $px = $size * 0.6; $py = $size * 0.45;
  $b = new ImagickDraw(); $b->setFillColor(new ImagickPixel('rgba(0,0,0,0.62)'));
  $b->roundRectangle($w / 2 - $tw / 2 - $px, $cy - $size * 0.62 - $py, $w / 2 + $tw / 2 + $px, $cy + $size * 0.38 + $py, $size * 0.5, $size * 0.5);
  $im->drawImage($b);
  $d->setFillColor(new ImagickPixel('#ffffff')); $d->setTextAlignment(Imagick::ALIGN_CENTER);
  $im->annotateImage($d, $w / 2, $cy + $size * 0.12, 0, $text);
  $im->writeImage($path); $im->clear();
}

