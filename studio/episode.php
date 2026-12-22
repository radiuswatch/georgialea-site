<?php
/* Episode builder (Joseph, 2026-12-21: "Let's start the episode builder next").
 * Joins a person's finished creations into one episode, the way the Emma & Bailey episodes are cut:
 *   title card -> opening video (theme song) -> clips in order -> rolling credits -> 1 s crossfade -> end card.
 * Music (optional) plays quietly under the clips, full on the title, credits and end card, silent under the opening video.
 * The work runs on our own server with ffmpeg (ST_HOME/bin/ffmpeg), in a background process (episode-run.php), so no AI
 * service is paid. Text is drawn with Imagick (the ffmpeg build has no text filter) and laid over the video as pictures.
 * Work files: ST_DATA/ep/<job id>/ (deleted when done). Result: m/<job id>.mp4, like any other video. */
declare(strict_types=1);

const ST_EP_PRICE = 25;        // credits per episode (server time only); at-cost accounts pay 0
const ST_EP_MAX_CLIPS = 40;
const ST_EP_MAX_SECS = 900;    // 15 minutes, all parts together
const ST_EP_FONT = __DIR__ . '/fonts/LiberationSans-Bold.ttf';
const ST_EP_FONT_REG = __DIR__ . '/fonts/LiberationSans-Regular.ttf';

function st_ffmpeg(): string { return getenv('STUDIO_FFMPEG') ?: ST_HOME . '/bin/ffmpeg'; }
function st_ffprobe(): string { return getenv('STUDIO_FFPROBE') ?: ST_HOME . '/bin/ffprobe'; }
function st_ep_dir(string $id): string { return st_dir('ep/' . $id); }

/** Checks a request and returns the episode plan, or an error message. Every part must be the person's own finished creation. */
function st_ep_plan(array $u, array $in) {
  $own = function ($id, string $kind) use ($u) {
    $id = (string)$id;
    if ($id === '' || !in_array($id, $u['jobs'] ?? [], true)) return null;
    $j = st_job($id);
    if (!$j || $j['uid'] !== $u['id'] || $j['status'] !== 'done' || ($j['kind'] ?? '') !== $kind || empty($j['file']) || !is_file(ST_PUB . '/' . $j['file'])) return null;
    return $j['file'];
  };
  $line = fn($k, $max) => mb_substr(trim(preg_replace('/\s+/', ' ', (string)($in[$k] ?? ''))), 0, $max);
  $ep = ['title' => $line('title', 80), 'sub' => $line('sub', 80), 'endtext' => $line('endtext', 90), 'clips' => [], 'intro' => '', 'music' => '', 'end' => ''];
  if (mb_strlen($ep['title']) < 2) return 'Please type the episode\'s title.';
  foreach (array_slice(is_array($in['clips'] ?? null) ? $in['clips'] : [], 0, ST_EP_MAX_CLIPS) as $c) {
    $f = $own($c, 'video'); if ($f === null) return 'One of the clips can\'t be used. Pick finished videos from your creations.';
    $ep['clips'][] = $f;
  }
  if (!$ep['clips']) return 'Pick at least one clip.';
  // Sound for each clip (keyed by clip id): music level, parts of the clip's own sound to mute, and added sounds
  // (the person's voiceovers, sound effects or songs) at a set second, optionally replacing the clip's sound meanwhile.
  $ep['sound'] = [];
  $snd = is_array($in['sound'] ?? null) ? $in['sound'] : [];
  foreach (array_slice(is_array($in['clips'] ?? null) ? $in['clips'] : [], 0, ST_EP_MAX_CLIPS) as $i => $cid) {
    $x = is_array($snd[(string)$cid] ?? null) ? $snd[(string)$cid] : [];
    $one = ['music' => in_array($x['music'] ?? '', ['song', 'lead', 'off'], true) ? $x['music'] : 'soft', 'mute' => [], 'adds' => []];
    if (preg_match_all('/(\d+(?:\.\d+)?)\s*(?:-|to)\s*(\d+(?:\.\d+)?)/', (string)($x['mute'] ?? ''), $mm, PREG_SET_ORDER))
      foreach (array_slice($mm, 0, 4) as $r) if ((float)$r[2] > (float)$r[1]) $one['mute'][] = [(float)$r[1], (float)$r[2]];
    foreach (array_slice(is_array($x['adds'] ?? null) ? $x['adds'] : [], 0, 6) as $a) {
      $f = $own($a['id'] ?? '', 'audio'); if ($f === null) return 'One of the added sounds can\'t be used. Pick finished sounds from your creations.';
      $one['adds'][] = ['file' => $f, 'at' => max(0, min(600, (float)($a['at'] ?? 0))), 'rep' => !empty($a['rep'])];
    }
    $ep['sound'][$i] = $one;
  }
  if (($in['intro'] ?? '') !== '') { $f = $own($in['intro'], 'video'); if ($f === null) return 'The opening video can\'t be used.'; $ep['intro'] = $f; }
  if (($in['music'] ?? '') !== '') { $f = $own($in['music'], 'audio'); if ($f === null) return 'The music can\'t be used.'; $ep['music'] = $f; }
  if (($in['end'] ?? '') !== '') { $f = $own($in['end'], 'image'); if ($f === null) return 'The end-card picture can\'t be used.'; $ep['end'] = $f; }
  // Credit lines; a blank line is kept as a gap between roles (several blanks count as one).
  $cl = array_map(fn($l) => mb_substr(trim($l), 0, 70), array_slice(explode("\n", str_replace("\r", '', (string)($in['credits'] ?? ''))), 0, 60));
  $ep['credits'] = [];
  foreach ($cl as $l) if ($l !== '' || ($ep['credits'] && end($ep['credits']) !== '')) $ep['credits'][] = $l;
  while ($ep['credits'] && end($ep['credits']) === '') array_pop($ep['credits']);
  return $ep;
}

/** Starts the background process. */
function st_ep_launch(array $j): array {
  $dir = st_ep_dir($j['id']);
  st_write("$dir/status.json", ['state' => 'running', 'step' => 'Starting', 't' => time()]);
  $php = getenv('STUDIO_PHP') ?: (is_file('/usr/local/bin/php') ? '/usr/local/bin/php' : 'php');
  $env = getenv('STUDIO_HOME') ? 'STUDIO_HOME=' . escapeshellarg((string)getenv('STUDIO_HOME')) . ' ' : '';
  foreach (['STUDIO_FFMPEG', 'STUDIO_FFPROBE'] as $k) if (getenv($k)) $env .= $k . '=' . escapeshellarg((string)getenv($k)) . ' ';
  exec($env . 'nohup ' . escapeshellarg($php) . ' ' . escapeshellarg(__DIR__ . '/episode-run.php') . ' ' . escapeshellarg($j['id'])
    . ' > ' . escapeshellarg("$dir/run.log") . ' 2>&1 &');
  $j['status'] = 'running'; $j['stage'] = 'episode';
  return $j;
}

/** Called by st_advance: reads the background process's status file. */
function st_ep_poll(array $j): array {
  $dir = ST_DATA . '/ep/' . $j['id'];
  $s = st_read("$dir/status.json", []);
  $j['progress'] = (string)($s['step'] ?? 'Starting');
  if (($s['state'] ?? '') === 'done' && is_file(ST_PUB . '/' . $j['id'] . '.mp4')) {
    $j['status'] = 'done'; $j['file'] = $j['id'] . '.mp4'; $j['secs'] = (int)($s['secs'] ?? 0); unset($j['progress']);
    st_ep_cleanup($j['id']);
  } elseif (($s['state'] ?? '') === 'failed') {
    $j['status'] = 'failed'; $j['error'] = (string)($s['error'] ?? 'Could not build the episode.');
  } elseif (time() - (int)($s['t'] ?? strtotime($j['created'])) > 15 * 60) {
    $j['status'] = 'failed'; $j['error'] = 'The episode builder stopped answering.';
  }
  return $j;
}
function st_ep_cleanup(string $id): void {
  $dir = ST_DATA . '/ep/' . $id;
  foreach (glob("$dir/*") ?: [] as $f) if (basename($f) !== 'status.json' && basename($f) !== 'run.log') @unlink($f);
}

/* ---------- the build itself (runs in episode-run.php) ---------- */

function st_ep_status(string $id, array $s): void { st_write(ST_DATA . '/ep/' . $id . '/status.json', $s + ['t' => time()]); }
function st_ep_sh(string $cmd): void {
  exec($cmd . ' 2>&1', $out, $rc);
  if ($rc !== 0) throw new RuntimeException('ffmpeg: ' . substr(implode(' | ', array_slice($out, -4)), 0, 600));
}
function st_ep_probe(string $f): array {
  $j = json_decode((string)shell_exec(escapeshellarg(st_ffprobe()) . ' -v error -show_entries format=duration:stream=codec_type,width,height -of json ' . escapeshellarg($f)), true) ?: [];
  $o = ['dur' => (float)($j['format']['duration'] ?? 0), 'w' => 0, 'h' => 0, 'audio' => false];
  foreach ($j['streams'] ?? [] as $s) {
    if (($s['codec_type'] ?? '') === 'video' && !$o['w']) { $o['w'] = (int)$s['width']; $o['h'] = (int)$s['height']; }
    if (($s['codec_type'] ?? '') === 'audio') $o['audio'] = true;
  }
  return $o;
}
/** Same picture size, frame rate and sound format for every part, so they join without gaps. */
function st_ep_enc(): string { return '-r 30 -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k -ar 48000 -ac 2 -threads 4'; }

/** Draws text lines centered on a transparent W x H picture. $lines: [[text, size, bold]]. */
function st_ep_text_png(string $path, int $w, int $h, array $lines, float $y0 = 0.5, bool $shade = true): void {
  $im = new Imagick(); $im->newImage($w, $h, new ImagickPixel('transparent')); $im->setImageFormat('png');
  $wrapped = [];
  foreach ($lines as [$text, $size, $bold]) {
    $d = new ImagickDraw(); $d->setFont($bold ? ST_EP_FONT : ST_EP_FONT_REG); $d->setFontSize($size);
    $words = preg_split('/\s+/', $text); $cur = '';
    foreach ($words as $wd) {
      $try = $cur === '' ? $wd : "$cur $wd";
      if ($cur !== '' && $im->queryFontMetrics($d, $try)['textWidth'] > $w * 0.86) { $wrapped[] = [$cur, $size, $bold]; $cur = $wd; } else $cur = $try;
    }
    $wrapped[] = [$cur, $size, $bold];
  }
  $total = array_sum(array_map(fn($l) => $l[1] * 1.3, $wrapped));
  $y = $h * $y0 - $total / 2;
  foreach ($wrapped as [$text, $size, $bold]) {
    $y += $size * 1.3;
    if ($text === '') continue;
    foreach ($shade ? [[3, 'rgba(0,0,0,0.75)'], [0, '#ffffff']] : [[0, '#ffffff']] as [$off, $col]) {
      $d = new ImagickDraw(); $d->setFont($bold ? ST_EP_FONT : ST_EP_FONT_REG); $d->setFontSize($size); $d->setFillColor(new ImagickPixel($col));
      $d->setTextAlignment(Imagick::ALIGN_CENTER);
      $im->annotateImage($d, $w / 2 + $off, $y + $off - $size * 0.25, 0, $text);
    }
  }
  $im->writeImage($path); $im->clear();
}

function st_ep_build(string $id): void {
  $j = st_job($id);
  if (!$j || ($j['tool'] ?? '') !== 'episode') throw new RuntimeException('Job not found.');
  $ep = $j['ep']; $dir = st_ep_dir($id); $ff = escapeshellarg(st_ffmpeg()); $enc = st_ep_enc();
  $src = fn($f) => ST_PUB . '/' . $f;
  $step = function (string $t) use ($id) { st_ep_status($id, ['state' => 'running', 'step' => $t]); };

  // Shape from the first clip: tall, wide or square, at 720p.
  $p0 = st_ep_probe($src($ep['clips'][0]));
  $r = $p0['h'] ? $p0['w'] / $p0['h'] : 1;
  [$W, $H] = $r > 1.2 ? [1280, 720] : ($r < 0.83 ? [720, 1280] : [720, 720]);
  $fit = "scale=$W:$H:force_original_aspect_ratio=increase,crop=$W:$H,setsar=1,fps=30,format=yuv420p";
  $sil = '-f lavfi -t %s -i anullsrc=r=48000:cl=stereo';
  $parts = []; $t = 0.0; $loud = [];   // $loud: time ranges where the music plays full
  $mute = [];                          // where the music is silent (under the opening video, or a clip set to no music)
  $song = [];                          // where the music plays louder under a clip (a song under a scene)

  // 1. Title card: the first clip's opening frame, blurred and darkened, with the title on top. 4 s.
  $step('Making the title card');
  st_ep_sh("$ff -y -v error -ss 0.5 -i " . escapeshellarg($src($ep['clips'][0])) . " -frames:v 1 -vf \"$fit,boxblur=18:2,eq=brightness=-0.18\" " . escapeshellarg("$dir/title-bg.png"));
  st_ep_text_png("$dir/title.png", $W, $H, array_values(array_filter([[$ep['title'], $W > $H ? 84 : 76, true], $ep['sub'] !== '' ? ['', 20, false] : null, $ep['sub'] !== '' ? [$ep['sub'], $W > $H ? 44 : 42, false] : null])));
  st_ep_sh("$ff -y -v error -loop 1 -t 4 -i " . escapeshellarg("$dir/title-bg.png") . " -loop 1 -t 4 -i " . escapeshellarg("$dir/title.png") . ' ' . sprintf($sil, 4)
    . " -filter_complex \"[0:v][1:v]overlay=0:0,fade=t=in:st=0:d=0.6,fade=t=out:st=3.4:d=0.6,format=yuv420p[v]\" -map \"[v]\" -map 2:a -t 4 $enc " . escapeshellarg("$dir/p00.mp4"));
  $parts[] = "$dir/p00.mp4"; $loud[] = [0, 4]; $t = 4.0;

  // 2. Opening video and 3. the clips, each made the same size, with sound (silence added where a clip has none).
  $list = $ep['intro'] !== '' ? array_merge([['intro', $ep['intro']]], array_map(fn($c) => ['clip', $c], $ep['clips'])) : array_map(fn($c) => ['clip', $c], $ep['clips']);
  foreach ($list as $i => [$what, $f]) {
    $step($what === 'intro' ? 'Adding the opening' : 'Adding clip ' . ($ep['intro'] !== '' ? $i : $i + 1) . ' of ' . count($ep['clips']));
    $p = st_ep_probe($src($f)); $d = max(0.5, $p['dur']);
    // A clip of another shape is shown whole over a blurred copy of itself, instead of being cropped.
    $vf = $p['h'] && abs(($p['w'] / $p['h']) / ($W / $H) - 1) > 0.12
      ? "split[a][b];[a]scale=$W:$H:force_original_aspect_ratio=increase,crop=$W:$H,boxblur=20:2,eq=brightness=-0.08[bg];[b]scale=$W:$H:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1,fps=30,format=yuv420p"
      : $fit;
    $out = sprintf('%s/p%02d.mp4', $dir, $i + 1);
    $ci = $ep['intro'] !== '' ? $i - 1 : $i;
    $sd = $what === 'clip' ? ($ep['sound'][$ci] ?? null) : null;
    $lead = ($sd['music'] ?? '') === 'lead';   // the song leads: music full, the clip's own sound turned down
    if ($sd && ($sd['mute'] || $sd['adds'] || $lead)) {
      // The clip's own sound, muted where asked (and under added sounds that replace it), with the added sounds mixed in.
      $ins = ' -i ' . escapeshellarg($src($f)) . ($p['audio'] ? '' : ' ' . sprintf($sil, $d)); $n = $p['audio'] ? 1 : 2;
      $quiet = $sd['mute']; $mix = ''; $labels = '[base]';
      foreach ($sd['adds'] as $k => $a) {
        $ins .= ' -i ' . escapeshellarg($src($a['file']));
        if ($a['rep']) $quiet[] = [$a['at'], $a['at'] + st_ep_probe($src($a['file']))['dur']];
        $mix .= sprintf(';[%d:a]aresample=48000,aformat=channel_layouts=stereo,adelay=%d:all=1[s%d]', $n + $k, (int)round($a['at'] * 1000), $k);
        $labels .= "[s$k]";
      }
      $own = $lead ? '0.3' : '1';
      $vol = $quiet ? sprintf(",volume='if(%s,0,%s)':eval=frame", implode('+', array_map(fn($r) => sprintf('between(t,%.2f,%.2f)', $r[0], $r[1]), $quiet)), $own) : ($lead ? ',volume=0.3' : '');
      $base = ($p['audio'] ? '[0:a:0]' : '[1:a]') . "aresample=48000,aformat=channel_layouts=stereo$vol" . '[base]';
      $graph = "[0:v]$vf" . "[vout];$base$mix;$labels" . 'amix=inputs=' . (count($sd['adds']) + 1) . ':duration=first:normalize=0,alimiter=limit=0.95[aout]';
      st_ep_sh("$ff -y -v error$ins -filter_complex \"$graph\" -map \"[vout]\" -map \"[aout]\" -t $d $enc " . escapeshellarg($out));
    } else {
      st_ep_sh("$ff -y -v error -i " . escapeshellarg($src($f)) . ($p['audio'] ? '' : ' ' . sprintf($sil, $d)) . " -vf \"$vf\" -map 0:v " . ($p['audio'] ? '-map 0:a:0 -af aresample=48000' : '-map 1:a') . " -t $d $enc " . escapeshellarg($out));
    }
    if ($what === 'intro' || ($sd['music'] ?? '') === 'off') $mute[] = [$t, $t + $d];
    if (($sd['music'] ?? '') === 'song') $song[] = [$t, $t + $d];
    if ($lead) $loud[] = [$t, $t + $d];
    $parts[] = $out; $t += $d;
    if ($t > ST_EP_MAX_SECS) throw new RuntimeException('The episode is longer than 15 minutes. Use fewer clips.');
  }

  // 4. Rolling credits over a dark background, then 5. a 1 s crossfade into the end card.
  if ($ep['credits'] || $ep['end'] !== '' || $ep['endtext'] !== '') {
    $step('Making the credits and end card');
    $segs = [];
    if ($ep['credits']) {
      $cd = max(8, min(30, (int)ceil(count(array_filter($ep['credits'])) * 1.1 + 5)));
      $lines = [['Credits', $W > $H ? 56 : 54, true], ['', 30, false]];
      foreach ($ep['credits'] as $l) $lines[] = [$l, $l === '' ? 24 : ($W > $H ? 40 : 38), (bool)preg_match('/:$/', $l)];
      $ch = (int)max($H, count($lines) * 70 + 200);
      st_ep_text_png("$dir/credits.png", $W, $ch, $lines, 0.5, false);
      st_ep_sh("$ff -y -v error -f lavfi -t $cd -i color=c=0x0b1020:s={$W}x{$H}:r=30 -loop 1 -t $cd -i " . escapeshellarg("$dir/credits.png") . ' ' . sprintf($sil, $cd)
        . " -filter_complex \"[0:v][1:v]overlay=x=0:y='$H-t*($H+$ch)/$cd':shortest=1,format=yuv420p[v]\" -map \"[v]\" -map 2:a -t $cd $enc " . escapeshellarg("$dir/credits.mp4"));
      $segs[] = ["$dir/credits.mp4", (float)$cd];
    }
    if ($ep['end'] !== '' || $ep['endtext'] !== '') {
      $bg = $ep['end'] !== '' ? '-loop 1 -t 6 -i ' . escapeshellarg($src($ep['end'])) : "-f lavfi -t 6 -i color=c=0x0b1020:s={$W}x{$H}:r=30";
      st_ep_text_png("$dir/end.png", $W, $H, $ep['endtext'] !== '' ? [[$ep['endtext'], $W > $H ? 52 : 46, true]] : [], 0.86);
      st_ep_sh("$ff -y -v error $bg -loop 1 -t 6 -i " . escapeshellarg("$dir/end.png") . ' ' . sprintf($sil, 6)
        . " -filter_complex \"[0:v]{$fit}[b];[b][1:v]overlay=0:0,fade=t=out:st=5.2:d=0.8,format=yuv420p[v]\" -map \"[v]\" -map 2:a -t 6 $enc " . escapeshellarg("$dir/end.mp4"));
      $segs[] = ["$dir/end.mp4", 6.0];
    }
    if (count($segs) === 2) {
      $off = $segs[0][1] - 1;
      st_ep_sh("$ff -y -v error -i " . escapeshellarg($segs[0][0]) . ' -i ' . escapeshellarg($segs[1][0])
        . " -filter_complex \"[0:v][1:v]xfade=transition=fade:duration=1:offset={$off}[v];[0:a][1:a]acrossfade=d=1[a]\" -map \"[v]\" -map \"[a]\" $enc " . escapeshellarg("$dir/outro.mp4"));
      $od = $segs[0][1] + $segs[1][1] - 1;
    } else { rename($segs[0][0], "$dir/outro.mp4"); $od = $segs[0][1]; }
    $parts[] = "$dir/outro.mp4"; $loud[] = [$t, $t + $od]; $t += $od;
  }

  // 6. Join the parts (all the same format, so no re-encoding).
  $step('Joining it all together');
  file_put_contents("$dir/list.txt", implode("\n", array_map(fn($p) => "file '" . str_replace("'", "'\\''", $p) . "'", $parts)) . "\n");
  st_ep_sh("$ff -y -v error -f concat -safe 0 -i " . escapeshellarg("$dir/list.txt") . ' -c copy ' . escapeshellarg("$dir/joined.mp4"));
  $total = st_ep_probe("$dir/joined.mp4")['dur'] ?: $t;

  // 7. Music: looped to the full length, full on the title, credits and end card, quiet under the clips, off under the opening.
  $final = ST_PUB . "/$id.mp4.part";
  if ($ep['music'] !== '') {
    $step('Adding the music');
    $cond = fn($rs) => $rs ? implode('+', array_map(fn($x) => sprintf('between(t,%.2f,%.2f)', $x[0], $x[1]), $rs)) : '0';
    $vol = sprintf("if(%s,0,if(%s,0.85,if(%s,0.45,0.16)))", $cond($mute), $cond($loud), $cond($song));
    $fo = max(0, $total - 2.5);
    st_ep_sh("$ff -y -v error -i " . escapeshellarg("$dir/joined.mp4") . ' -stream_loop -1 -i ' . escapeshellarg($src($ep['music']))
      . " -filter_complex \"[1:a]aresample=48000,volume='$vol':eval=frame,afade=t=out:st=$fo:d=2.5[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]\""
      . " -map 0:v -map \"[a]\" -c:v copy -c:a aac -b:a 160k -t $total -movflags +faststart -f mp4 " . escapeshellarg($final));
  } else {
    st_ep_sh("$ff -y -v error -i " . escapeshellarg("$dir/joined.mp4") . ' -c copy -movflags +faststart -f mp4 ' . escapeshellarg($final));
  }
  rename($final, ST_PUB . "/$id.mp4");
  st_ep_status($id, ['state' => 'done', 'step' => 'Done', 'secs' => (int)round($total)]);
}
