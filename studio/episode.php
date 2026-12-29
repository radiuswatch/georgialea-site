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
    if (!$j || $j['uid'] !== $u['id'] || $j['status'] !== 'done' || ($j['kind'] ?? '') !== $kind || empty($j['file']) || !st_has($j['file'])) return null;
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
// Every finished episode is brought to about -16 LUFS, the level social apps expect (Joseph, 2026-12-29: "make every fix like an added
// update for customers order"; the Rocket demo came out at -28 LUFS, too quiet on a phone). Rocket ads already do this.
const ST_EP_LOUD = 'loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000';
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
  $step('Creating the title card');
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
      $graph = "[0:v]$vf" . "[vout];$base$mix;$labels" . 'amix=inputs=' . (count($sd['adds']) + 1) . ':duration=first:normalize=0,alimiter=limit=0.95,apad[aout]';   // apad: sound as long as the picture, so it never drifts ahead at the joins
      st_ep_sh("$ff -y -v error$ins -filter_complex \"$graph\" -map \"[vout]\" -map \"[aout]\" -t $d $enc " . escapeshellarg($out));
    } else {
      st_ep_sh("$ff -y -v error -i " . escapeshellarg($src($f)) . ($p['audio'] ? '' : ' ' . sprintf($sil, $d)) . " -vf \"$vf\" -map 0:v " . ($p['audio'] ? '-map 0:a:0 -af aresample=48000,apad' : '-map 1:a') . " -t $d $enc " . escapeshellarg($out));
    }
    if ($what === 'intro' || ($sd['music'] ?? '') === 'off') $mute[] = [$t, $t + $d];
    if (($sd['music'] ?? '') === 'song') $song[] = [$t, $t + $d];
    if ($lead) $loud[] = [$t, $t + $d];
    $parts[] = $out; $t += $d;
    if ($t > ST_EP_MAX_SECS) throw new RuntimeException('The episode is longer than 15 minutes. Use fewer clips.');
  }

  // 4. Rolling credits over a dark background, then 5. a 1 s crossfade into the end card.
  if ($ep['credits'] || $ep['end'] !== '' || $ep['endtext'] !== '') {
    $step('Creating the credits and end card');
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
  // Pictures are joined as they are; each part's sound is cut or padded to exactly its picture's length (to the sample)
  // and joined as plain audio. Joining the compressed sound directly let it slip about 40 ms per clip, which showed
  // as lips out of step with the voice by the end of an episode.
  $fp = st_ffprobe(); $wl = [];
  foreach ($parts as $k => $p) {
    $nf = (int)trim((string)shell_exec(escapeshellarg($fp) . ' -v error -select_streams v -count_packets -show_entries stream=nb_read_packets -of csv=p=0 ' . escapeshellarg($p)));
    $smp = max(1, (int)round($nf / 30 * 48000));
    st_ep_sh("$ff -y -v error -i " . escapeshellarg($p) . " -vn -af \"aresample=48000,aformat=channel_layouts=stereo,apad,atrim=end_sample=$smp\" -c:a pcm_s16le " . escapeshellarg("$dir/a$k.wav"));
    $wl[] = "file '" . str_replace("'", "'\\''", "$dir/a$k.wav") . "'";
  }
  file_put_contents("$dir/alist.txt", implode("\n", $wl) . "\n");
  st_ep_sh("$ff -y -v error -f concat -safe 0 -i " . escapeshellarg("$dir/list.txt") . ' -an -c copy ' . escapeshellarg("$dir/vjoin.mp4"));
  st_ep_sh("$ff -y -v error -f concat -safe 0 -i " . escapeshellarg("$dir/alist.txt") . ' -c copy ' . escapeshellarg("$dir/ajoin.wav"));
  st_ep_sh("$ff -y -v error -i " . escapeshellarg("$dir/vjoin.mp4") . ' -i ' . escapeshellarg("$dir/ajoin.wav") . ' -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -ar 48000 -ac 2 ' . escapeshellarg("$dir/joined.mp4"));
  foreach (glob("$dir/a*.wav") as $w) @unlink($w); @unlink("$dir/vjoin.mp4");
  $total = st_ep_probe("$dir/joined.mp4")['dur'] ?: $t;

  // 7. Music: looped to the full length, full on the title, credits and end card, quiet under the clips, off under the opening.
  $final = ST_PUB . "/$id.mp4.part";
  if ($ep['music'] !== '') {
    $step('Adding the music');
    $cond = fn($rs) => $rs ? implode('+', array_map(fn($x) => sprintf('between(t,%.2f,%.2f)', $x[0], $x[1]), $rs)) : '0';
    $vol = sprintf("if(%s,0,if(%s,0.85,if(%s,0.45,0.16)))", $cond($mute), $cond($loud), $cond($song));
    $fo = max(0, $total - 2.5);
    st_ep_sh("$ff -y -v error -i " . escapeshellarg("$dir/joined.mp4") . ' -stream_loop -1 -i ' . escapeshellarg($src($ep['music']))
      . " -filter_complex \"[1:a]aresample=48000,volume='$vol':eval=frame,afade=t=out:st=$fo:d=2.5[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95," . ST_EP_LOUD . "[a]\""
      . " -map 0:v -map \"[a]\" -c:v copy -c:a aac -b:a 160k -t $total -movflags +faststart -f mp4 " . escapeshellarg($final));
  } else {
    st_ep_sh("$ff -y -v error -i " . escapeshellarg("$dir/joined.mp4") . ' -c:v copy -af ' . escapeshellarg(ST_EP_LOUD) . ' -c:a aac -b:a 160k -movflags +faststart -f mp4 ' . escapeshellarg($final));
  }
  rename($final, ST_PUB . "/$id.mp4");
  st_ep_status($id, ['state' => 'done', 'step' => 'Done', 'secs' => (int)round($total)]);
}

/* ---------- Your own uploads (Joseph, 2026-12-24: customers must be able to bring their own clips into the Episode builder) ----------
 * A video, song or voiceover the person made elsewhere becomes a creation like any other (tool 'upload', free), so it shows up as
 * a clip, opening video, music or added sound in the Episode builder. The host takes at most 64 MB per request, so the browser
 * sends the file in 8 MB pieces (up_start, up_chunk, up_done). The background runner (episode-run.php <job> upload) reads it,
 * converts it to a plain MP4 (H.264/AAC, long side at most 1920) or MP3, drops all hidden metadata, and runs the same safety check
 * as uploaded photos on two frames. Pieces live in ST_DATA/up/ and are deleted when done (or after a day). */
const ST_UP_MAX_BYTES = 500 * 1024 * 1024;
const ST_UP_CHUNK = 8 * 1024 * 1024;
const ST_UP_MAX_VIDEO = 600;    // 10 minutes per clip (an episode is at most 15 minutes in all)
const ST_UP_MAX_AUDIO = 900;    // 15 minutes per song or voiceover
const ST_UP_VIDEO_EXT = ['mp4', 'mov', 'm4v', 'webm', 'mkv', '3gp'];
const ST_UP_AUDIO_EXT = ['mp3', 'm4a', 'wav', 'aac', 'ogg', 'oga', 'flac'];
const ST_UP_PER_DAY = 30;

function st_up_meta_file(string $id): string { return st_dir('up') . '/' . preg_replace('/[^A-Za-z0-9]/', '', $id) . '.json'; }
function st_up_part_file(string $id): string { return st_dir('up') . '/' . preg_replace('/[^A-Za-z0-9]/', '', $id) . '.part'; }

/** Starts an upload. Returns ['ok', 'id', 'chunk'] or an error. */
function st_up_start(array $u, array $in): array {
  foreach (glob(st_dir('up') . '/*') ?: [] as $f) if (filemtime($f) < time() - 86400) @unlink($f);   // pieces left behind
  $name = trim(preg_replace('/[^\p{L}\p{N} ._()\'-]/u', '', (string)($in['name'] ?? '')));
  $ext = strtolower(pathinfo($name, PATHINFO_EXTENSION)); $size = (int)($in['size'] ?? 0);
  if (!in_array($ext, array_merge(ST_UP_VIDEO_EXT, ST_UP_AUDIO_EXT), true))
    return ['ok' => false, 'error' => 'Please pick a video (MP4, MOV, WebM) or a song or voiceover (MP3, M4A, WAV).'];
  if ($size < 1000) return ['ok' => false, 'error' => 'That file looks empty.'];
  if ($size > ST_UP_MAX_BYTES) return ['ok' => false, 'error' => 'That file is bigger than 500 MB. Please trim it or save it smaller first.'];
  if (empty($in['consent'])) return ['ok' => false, 'error' => 'Please confirm you own this file or have the right to use it.'];
  if (!st_rate_ok('upload:' . $u['id'], ST_UP_PER_DAY, 86400)) return ['ok' => false, 'error' => 'You have uploaded a lot today. Please try again tomorrow.'];
  $id = st_id(12);
  st_write(st_up_meta_file($id), ['uid' => $u['id'], 'name' => mb_substr($name, 0, 80), 'ext' => $ext, 'size' => $size, 'got' => 0, 'n' => 0, 't' => time()]);
  @file_put_contents(st_up_part_file($id), '');
  return ['ok' => true, 'id' => $id, 'chunk' => ST_UP_CHUNK];
}

/** Adds the next piece. */
function st_up_chunk(array $u, array $in, ?array $file): array {
  $id = (string)($in['id'] ?? ''); $n = (int)($in['n'] ?? -1);
  if (!preg_match('/^[A-Za-z0-9]{8,24}$/', $id)) return ['ok' => false, 'error' => 'Upload not found.'];
  return st_locked('up-' . $id, function () use ($u, $id, $n, $file) {
    $m = st_read(st_up_meta_file($id), []);
    if (!$m || $m['uid'] !== $u['id']) return ['ok' => false, 'error' => 'Upload not found. Please start again.'];
    if ($n !== (int)$m['n']) return ['ok' => true, 'got' => $m['got'], 'next' => $m['n']];   // a repeated piece (retry): tell the browser where we are
    if (!$file || $file['error'] !== UPLOAD_ERR_OK || $file['size'] > ST_UP_CHUNK + 1024) return ['ok' => false, 'error' => 'A piece of the file did not arrive. Please try again.'];
    if ($m['got'] + $file['size'] > $m['size']) return ['ok' => false, 'error' => 'The file changed while uploading. Please start again.'];
    if (@file_put_contents(st_up_part_file($id), (string)file_get_contents($file['tmp_name']), FILE_APPEND) === false) return ['ok' => false, 'error' => 'Could not save the file. Please try again.'];
    $m['got'] += $file['size']; $m['n']++; $m['t'] = time();
    st_write(st_up_meta_file($id), $m);
    return ['ok' => true, 'got' => $m['got'], 'next' => $m['n']];
  });
}

/** Every piece arrived: makes the creation and starts the background conversion. */
function st_up_done(array $u, array $in, string $ip): array {
  $id = (string)($in['id'] ?? '');
  if (!preg_match('/^[A-Za-z0-9]{8,24}$/', $id)) return ['ok' => false, 'error' => 'Upload not found.'];
  $m = st_read(st_up_meta_file($id), []);
  if (!$m || $m['uid'] !== $u['id']) return ['ok' => false, 'error' => 'Upload not found. Please start again.'];
  if ((int)$m['got'] !== (int)$m['size'] || filesize(st_up_part_file($id)) !== (int)$m['size']) return ['ok' => false, 'error' => 'Part of the file is missing. Please upload it again.'];
  $kind = in_array($m['ext'], ST_UP_AUDIO_EXT, true) ? 'audio' : 'video';
  $label = preg_replace('/\.[A-Za-z0-9]+$/', '', $m['name']) ?: 'My upload';
  $j = ['id' => st_id(12), 'uid' => $u['id'], 'tool' => 'upload', 'model' => 'Your upload', 'kind' => $kind, 'prompt' => $label, 'up' => $id, 'ext' => $m['ext'],
    'style' => 'none', 'shape' => 'tall', 'cost' => 0, 'wholesale' => 0, 'secs' => 0, 'after' => '', 'status' => 'new', 'demo' => false,
    'created' => date('c'), 'ip' => $ip, 'free' => false];
  $dir = st_ep_dir($j['id']);
  st_write("$dir/status.json", ['state' => 'running', 'step' => 'Getting it ready', 't' => time()]);
  $php = getenv('STUDIO_PHP') ?: (is_file('/usr/local/bin/php') ? '/usr/local/bin/php' : 'php');
  $env = getenv('STUDIO_HOME') ? 'STUDIO_HOME=' . escapeshellarg((string)getenv('STUDIO_HOME')) . ' ' : '';
  foreach (['STUDIO_FFMPEG', 'STUDIO_FFPROBE'] as $k) if (getenv($k)) $env .= $k . '=' . escapeshellarg((string)getenv($k)) . ' ';
  st_save_job($j + ['status' => 'running', 'stage' => 'upload']);
  exec($env . 'nohup ' . escapeshellarg($php) . ' ' . escapeshellarg(__DIR__ . '/episode-run.php') . ' ' . escapeshellarg($j['id']) . ' upload'
    . ' > ' . escapeshellarg("$dir/run.log") . ' 2>&1 &');
  $j['status'] = 'running'; $j['stage'] = 'upload';
  st_save_job($j);
  st_locked('credits', function () use ($u, $j) { $x = st_user($u['id']); $x['jobs'][] = $j['id']; $x['jobs'] = array_slice($x['jobs'], -1000); st_save_user($x); });
  st_log('upload started', ['job' => $j['id'], 'kind' => $kind, 'mb' => round($m['size'] / 1048576, 1)]);
  return ['ok' => true, 'job' => st_public_job($j)];
}

/** Runs in episode-run.php: check, convert, safety, publish. */
function st_up_process(string $jid): void {
  $j = st_job($jid);
  if (!$j || ($j['tool'] ?? '') !== 'upload') throw new RuntimeException('Upload not found.');
  $src = st_up_part_file((string)$j['up']); $dir = st_ep_dir($jid);
  if (!is_file($src)) throw new RuntimeException('The uploaded file is gone. Please upload it again.');
  try {
    $p = json_decode((string)shell_exec(escapeshellarg(st_ffprobe()) . ' -v error -show_streams -show_format -of json ' . escapeshellarg($src)), true) ?: [];
    $vs = array_values(array_filter($p['streams'] ?? [], fn($s) => ($s['codec_type'] ?? '') === 'video' && empty($s['disposition']['attached_pic'])));
    $as = array_values(array_filter($p['streams'] ?? [], fn($s) => ($s['codec_type'] ?? '') === 'audio'));
    $secs = (float)($p['format']['duration'] ?? 0);
    if (!$vs && !$as) throw new RuntimeException('We could not read that file. Please try an MP4 video or an MP3.');
    $kind = $vs ? 'video' : 'audio';
    if ($secs < 0.5) throw new RuntimeException('That file is too short.');
    if ($kind === 'video' && $secs > ST_UP_MAX_VIDEO) throw new RuntimeException('Videos can be up to 10 minutes. Please trim it and upload it again.');
    if ($kind === 'audio' && $secs > ST_UP_MAX_AUDIO) throw new RuntimeException('Songs and voiceovers can be up to 15 minutes.');
    st_ep_status($jid, ['state' => 'running', 'step' => 'Converting']);
    $ff = escapeshellarg(st_ffmpeg()); $in = escapeshellarg($src);
    if ($kind === 'video') {
      $out = ST_PUB . "/$jid.mp4";
      $scale = "scale='if(gte(iw,ih),min(1920,iw),-2)':'if(gte(iw,ih),-2,min(1920,ih))'";
      $silent = $as ? '' : ' -f lavfi -t ' . ceil($secs) . ' -i anullsrc=r=48000:cl=stereo';   // the episode mix expects a sound track
      st_ep_sh("$ff -v error -y -i $in$silent -map 0:v:0 -map " . ($as ? '0:a:0' : '1:a:0') . " -vf \"$scale,format=yuv420p\" -c:v libx264 -preset veryfast -crf 22"
        . " -c:a aac -b:a 160k -ar 48000 -ac 2 -shortest -map_metadata -1 -map_chapters -1 -movflags +faststart " . escapeshellarg("$dir/out.mp4"));
      // safety: the same check as uploaded photos, on two frames
      $photos = [];
      foreach ([min(1.0, $secs / 3), $secs / 2] as $k => $t) {
        st_ep_sh("$ff -v error -y -ss " . round($t, 2) . " -i " . escapeshellarg("$dir/out.mp4") . " -frames:v 1 -vf scale=640:-2 " . escapeshellarg("$dir/f$k.jpg"));
        if (is_file("$dir/f$k.jpg")) $photos[] = 'data:image/jpeg;base64,' . base64_encode((string)file_get_contents("$dir/f$k.jpg"));
      }
      if (($bad = st_safety(st_user($j['uid']) ?: ['id' => $j['uid']], (string)$j['prompt'], $photos, 'upload')) !== null) throw new RuntimeException($bad);
      if (!@rename("$dir/out.mp4", $out)) throw new RuntimeException('Could not save the video.');
      $file = "$jid.mp4";
    } else {
      st_ep_sh("$ff -v error -y -i $in -vn -c:a libmp3lame -b:a 192k -ar 44100 -map_metadata -1 " . escapeshellarg("$dir/out.mp3"));
      if (!@rename("$dir/out.mp3", ST_PUB . "/$jid.mp3")) throw new RuntimeException('Could not save the sound.');
      $file = "$jid.mp3";
    }
    st_ep_status($jid, ['state' => 'done', 'step' => 'Done', 'secs' => (int)round($secs), 'file' => $file, 'kind' => $kind]);
  } finally {
    @unlink($src); @unlink(st_up_meta_file((string)$j['up']));
    foreach (glob("$dir/f*.jpg") ?: [] as $f) @unlink($f);
    @unlink("$dir/out.mp4"); @unlink("$dir/out.mp3");
  }
}

/** Called by st_advance while an upload is being converted. */
function st_up_poll(array $j): array {
  $s = st_read(ST_DATA . '/ep/' . $j['id'] . '/status.json', []);
  $j['progress'] = (string)($s['step'] ?? 'Getting it ready');
  if (($s['state'] ?? '') === 'done' && is_file(ST_PUB . '/' . ($s['file'] ?? '-'))) {
    $j['status'] = 'done'; $j['file'] = $s['file']; $j['kind'] = $s['kind']; $j['secs'] = (int)($s['secs'] ?? 0); unset($j['progress']);
  } elseif (($s['state'] ?? '') === 'failed') {
    $j['status'] = 'failed'; $j['error'] = (string)($s['error'] ?? 'Could not use that file.');
  } elseif (time() - (int)($s['t'] ?? strtotime($j['created'])) > 30 * 60) {
    $j['status'] = 'failed'; $j['error'] = 'Getting your file ready took too long. Please try a shorter or smaller file.';
  }
  return $j;
}
