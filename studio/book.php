<?php
/* Spark Studios Book author (2026-12-21): a book cover, or a 20-page coloring book, as print-ready files for Amazon KDP.
 * One job runs in steps:
 *   'plan'  the writing AI (Claude, through fal's router) plans the cover picture, the pages and the back-cover words;
 *   'art'   the picture AI (GPT Image 2) makes the cover art and every page at once;
 *   'build' the files are made here with GD: the interior PDF, the paperback cover PDF (back, spine and front,
 *           with bleed), an eBook cover, and a zip with all of them and upload steps.
 * KDP sizes: kdp.amazon.com/help/topic/G201834180 (cover), G201834190 (interior). The PDFs hold one picture a page,
 * so there are no fonts to embed. Text is drawn with the Liberation fonts in fonts/ (SIL Open Font License). */
declare(strict_types=1);

const ST_BOOK_KINDS = [
  'cover'    => ['name' => 'Book cover', 'price' => 300, 'cost' => 12],
  'coloring' => ['name' => 'Coloring book (20 pages)', 'price' => 600, 'cost' => 170, 'pages' => 20],
];
/* Trim sizes in inches (width, height). Coloring books are always 8.5 x 11. */
const ST_TRIMS = ['5x8' => [5, 8], '6x9' => [6, 9], '8x10' => [8, 10], '8.5x8.5' => [8.5, 8.5], '8.5x11' => [8.5, 11]];
const ST_LLM_FAL = 'openrouter/router';
const ST_LLM_MODEL = 'anthropic/claude-sonnet-5';
const ST_BOOK_ART = 'openai/gpt-image-2';
const ST_BOOK_PART_COST = 8;      // cents a picture (estimate, for the daily limit)
const ST_DPI = 300;
const ST_BLEED = 0.125;            // inches, cover only (the coloring interior has no bleed)
const ST_SPINE_IN = 0.002252;      // inches a page, white paper
const ST_SPINE_TEXT_PAGES = 80;    // KDP allows spine words from 79 pages

function st_book_dir(string $id): string {
  $d = st_dir('books') . '/' . preg_replace('/[^A-Za-z0-9]/', '', $id);
  if (!is_dir($d)) @mkdir($d, 0750, true);
  return $d;
}
function st_font(string $name): string { return __DIR__ . '/fonts/' . $name . '.ttf'; }

/* ---------- step 1: the plan ---------- */
function st_book_llm_input(array $j): array {
  $b = $j['book'];
  $head = "Title: {$b['title']}\nAuthor: {$b['author']}\nWhat it is about: {$b['about']}\n\n";
  if ($j['model'] === 'coloring') {
    $who = $b['audience'] === 'adults' ? 'adults' : 'children aged 4 to 8';
    $ask = "Plan a coloring book for $who.\n$head"
      . "Reply with JSON only, exactly this shape: {\"cover\": \"...\", \"pages\": [\"...\", ... 20 items], \"blurb\": \"...\"}\n"
      . "cover: one or two sentences describing a bright, full-color front cover picture that fits the theme. Describe only the picture, no words in it.\n"
      . "pages: 20 different scenes to color, one sentence each. Each has one clear subject and a simple background, fits the theme, and has no words or letters.\n"
      . "blurb: back-cover text of 50 to 80 words, warm and inviting, saying what is inside (20 pictures to color) and who it is for. No made-up awards, reviews or claims.";
  } else {
    $ask = "Plan the cover of this book.\n$head"
      . "Reply with JSON only, exactly this shape: {\"cover\": \"...\", \"blurb\": \"...\"}\n"
      . "cover: two or three sentences describing the front cover picture, fitting the book's genre, audience and mood. Describe only the picture, no words in it.\n"
      . "blurb: back-cover text of 80 to 130 words that makes a reader want the book, in the voice of a publisher. No made-up awards, reviews or claims.";
  }
  return ['model' => ST_LLM_MODEL, 'prompt' => $ask, 'system_prompt' => 'You plan printed books for self-publishers. Reply with valid JSON only, no other text.',
    'temperature' => 0.8, 'max_tokens' => 2500];
}
function st_book_parse(string $text, bool $coloring): array {
  $a = strpos($text, '{'); $z = strrpos($text, '}');
  if ($a === false || $z === false) return [];
  $d = json_decode(substr($text, $a, $z - $a + 1), true);
  if (!is_array($d) || trim((string)($d['cover'] ?? '')) === '') return [];
  $pages = array_values(array_filter(array_map(fn($x) => trim((string)$x), (array)($d['pages'] ?? [])), fn($x) => $x !== ''));
  if ($coloring && count($pages) < ST_BOOK_KINDS['coloring']['pages']) return [];
  return ['cover' => mb_substr(trim((string)$d['cover']), 0, 800), 'blurb' => mb_substr(trim((string)($d['blurb'] ?? '')), 0, 1200),
    'pages' => array_map(fn($x) => mb_substr($x, 0, 400), array_slice($pages, 0, ST_BOOK_KINDS['coloring']['pages']))];
}
/** If the writing AI can't be used: plain prompts from what the person typed. */
function st_book_fallback(array $j): array {
  $b = $j['book'];
  $pages = [];
  for ($i = 1; $i <= ST_BOOK_KINDS['coloring']['pages']; $i++) $pages[] = "Scene $i of a coloring book about: {$b['about']}. A different subject from the other pages.";
  return ['cover' => "A picture that shows what the book is about: {$b['about']}", 'blurb' => '', 'pages' => $pages];
}

/** Starts a new book job: asks the writing AI for the plan (or, if it won't take it, plans from the person's own words). */
function st_book_start(array $j): array {
  $j['status'] = 'running'; $j['stage'] = 'plan';
  if ($j['demo']) { $j['ready_at'] = time() + 4; return $j; }
  $r = st_fal('POST', st_queue_url(ST_LLM_FAL, $j['id']), st_book_llm_input($j));
  if ($r['code'] < 300 && !empty($r['body']['status_url'])) {
    st_add_spend(3);
    $j['fal'] = ['status' => $r['body']['status_url'], 'response' => $r['body']['response_url']];
    return $j;
  }
  st_log('book plan not taken', ['job' => $j['id'], 'code' => $r['code'], 'error' => st_err_text($r['body'])]);
  st_book_set_parts($j, st_book_fallback($j));
  $j['stage'] = 'art';
  return $j;
}

/* ---------- step 2: the pictures ---------- */
/** A picture size the image AI accepts (multiples of 16, about 2 megapixels) for a width:height ratio. */
function st_art_size(float $ratio): array {
  $h = sqrt(2000000 / $ratio);
  return ['width' => (int)(round($h * $ratio / 16) * 16), 'height' => (int)(round($h / 16) * 16)];
}
function st_book_cover_prompt(array $j, string $art): string {
  $b = $j['book'];
  return 'The front cover of a printed book, as flat artwork that fills the whole picture (not a photo of a book, no mockup, no frame or border). '
    . "The title, in large, bold, easy-to-read letters near the top: \"{$b['title']}\". The author's name, smaller, near the bottom: \"{$b['author']}\". "
    . 'Spell the title and the name exactly as given and add no other words. Keep every letter well away from the edges. '
    . 'The picture: ' . $art . ($j['model'] === 'coloring' ? ' Bright, cheerful colors: the cover of a coloring book.' : '');
}
function st_book_page_prompt(array $j, string $scene): string {
  $kids = ($j['book']['audience'] ?? 'kids') !== 'adults';
  return 'A coloring book page. ' . rtrim($scene, '. ') . '. '
    . ($kids ? 'Bold, thick, clean outlines and big simple shapes with little detail, easy for a young child to color.'
             : 'Clean, detailed line art with fine patterns, for adults to color.')
    . ' Black lines on a pure white background only: no color, no gray, no shading, no words or letters, no border. The whole drawing fits on the page with white space around it.';
}
function st_book_set_parts(array &$j, array $plan): void {
  $b = $j['book'];
  [$tw, $th] = ST_TRIMS[$b['trim']];
  if ($b['blurb'] === '') $j['book']['blurb'] = $plan['blurb'];
  $j['parts'] = [['p' => st_book_cover_prompt($j, $plan['cover']), 'size' => st_art_size(($tw + ST_BLEED) / ($th + 2 * ST_BLEED)), 'st' => 'new']];
  if ($j['model'] === 'coloring') foreach ($plan['pages'] as $scene)
    $j['parts'][] = ['p' => st_book_page_prompt($j, $scene), 'size' => ['width' => 1232, 'height' => 1600], 'st' => 'new', 'scene' => $scene];
}
function st_book_submit_part(array &$j, int $i): void {
  $p = $j['parts'][$i];
  $r = st_fal('POST', st_queue_url(ST_BOOK_ART, $j['id']),
    ['prompt' => $p['p'], 'image_size' => $p['size'], 'quality' => 'medium', 'num_images' => 1, 'output_format' => 'jpeg']);
  $j['parts'][$i]['tries'] = (int)($p['tries'] ?? 0) + 1;
  if ($r['code'] >= 300 || empty($r['body']['status_url'])) { $j['parts'][$i]['err'] = 'not taken (' . $r['code'] . '): ' . st_err_text($r['body']); return; }
  st_add_spend(ST_BOOK_PART_COST);
  $j['parts'][$i]['st'] = 'run';
  $j['parts'][$i]['fal'] = ['status' => $r['body']['status_url'], 'response' => $r['body']['response_url']];
}
function st_fetch_to(string $url, string $path): bool {
  if (!preg_match('#^https://#', $url)) return false;
  $fh = fopen($path, 'w');
  $ch = curl_init($url);
  curl_setopt_array($ch, [CURLOPT_FILE => $fh, CURLOPT_TIMEOUT => 120, CURLOPT_FOLLOWLOCATION => true, CURLOPT_MAXFILESIZE => 60 * 1024 * 1024]);
  $ok = curl_exec($ch) && curl_getinfo($ch, CURLINFO_HTTP_CODE) < 300;
  curl_close($ch); fclose($fh);
  if (!$ok || filesize($path) < 100 || !@getimagesize($path)) { @unlink($path); return false; }
  return true;
}

/** Moves a book job on: called by st_advance (under the job's lock). Returns the job; 'running' until done or failed. */
function st_book_step(array $j): array {
  if (time() - strtotime($j['created']) > 60 * 60) { $j['status'] = 'failed'; $j['error'] = 'Took longer than an hour.'; return $j; }
  if ($j['demo']) return st_book_demo($j);
  if (time() - (int)($j['checked'] ?? 0) < 2) return $j;
  $j['checked'] = time();
  if ($j['stage'] === 'plan') {
    $s = st_fal('GET', $j['fal']['status']);
    $state = (string)($s['body']['status'] ?? '');
    if ($s['code'] >= 400 && $s['code'] !== 404) $plan = st_book_fallback($j);
    elseif ($state !== 'COMPLETED') return $j;
    else {
      $r = st_fal('GET', $j['fal']['response']);
      $plan = st_book_parse((string)($r['body']['output'] ?? ''), $j['model'] === 'coloring');
      if (!$plan) { st_log('book plan unreadable', ['job' => $j['id'], 'said' => mb_substr((string)($r['body']['output'] ?? st_err_text($r['body'])), 0, 200)]); $plan = st_book_fallback($j); }
    }
    st_book_set_parts($j, $plan);
    $j['stage'] = 'art';
  }
  if ($j['stage'] === 'art') {
    $checks = 0;
    foreach ($j['parts'] as $i => $p) {
      if ($p['st'] === 'new') {
        if ((int)($p['tries'] ?? 0) >= 3) { $j['status'] = 'failed'; $j['error'] = 'Picture ' . ($i + 1) . ' failed: ' . ($p['err'] ?? '?'); return $j; }
        st_book_submit_part($j, $i);
        continue;
      }
      if ($p['st'] !== 'run' || $checks >= 10) continue;
      $checks++;
      $s = st_fal('GET', $p['fal']['status']);
      if ($s['code'] >= 400 && $s['code'] !== 404) { $j['parts'][$i]['st'] = 'new'; $j['parts'][$i]['err'] = 'status ' . $s['code']; continue; }
      if (($s['body']['status'] ?? '') !== 'COMPLETED') continue;
      $r = st_fal('GET', $p['fal']['response']);
      $url = (string)($r['body']['images'][0]['url'] ?? '');
      $file = st_book_dir($j['id']) . "/part$i.jpg";
      if ($url !== '' && st_fetch_to($url, $file)) { $j['parts'][$i]['st'] = 'done'; unset($j['parts'][$i]['fal']); }
      else { $j['parts'][$i]['st'] = 'new'; $j['parts'][$i]['err'] = 'no picture (' . $r['code'] . '): ' . st_err_text($r['body']); }
    }
    if (!array_filter($j['parts'], fn($p) => $p['st'] !== 'done')) $j['stage'] = 'build';
  }
  if ($j['stage'] === 'build') $j = st_book_build($j);
  return $j;
}
/** Demo mode (no AI key): the studio's sample pictures, so the files can be tested. */
function st_book_demo(array $j): array {
  if (time() < (int)$j['ready_at']) return $j;
  st_book_set_parts($j, ['blurb' => 'A sample back cover. ' . str_repeat('This is where the words about your book go. ', 4)] + st_book_fallback($j));
  foreach ($j['parts'] as $i => $p) {
    copy(__DIR__ . '/img/' . ($i === 0 ? 'book-novel.jpg' : 'book-coloring.jpg'), st_book_dir($j['id']) . "/part$i.jpg");
    $j['parts'][$i]['st'] = 'done';
  }
  return st_book_build($j);
}
/** What the list shows while a book is being made. */
function st_book_progress(array $j): string {
  if ($j['status'] !== 'running') return '';
  if (($j['stage'] ?? '') === 'plan') return 'Planning your book';
  if (($j['stage'] ?? '') === 'build') return 'Putting the files together';
  $n = count($j['parts'] ?? []);
  $done = count(array_filter($j['parts'] ?? [], fn($p) => $p['st'] === 'done'));
  return "Making the pictures: $done of $n done";
}

/* ---------- step 3: the files ---------- */
/** Text in a box: wraps to $w pixels, $px tall letters; returns the y below the last line. */
function st_text($im, string $text, string $font, float $px, int $x, int $y, int $w, int $color, string $align = 'left', float $lh = 1.4): int {
  foreach (st_wrap($text, $font, $px, $w) as $line) {
    $box = imagettfbbox($px * 0.75, 0, $font, $line);
    $lw = $box[2] - $box[0];
    $lx = $align === 'center' ? $x + (int)(($w - $lw) / 2) : $x;
    $y += (int)($px * $lh);
    imagettftext($im, $px * 0.75, 0, $lx, $y, $color, $font, $line);
  }
  return $y;
}
function st_wrap(string $text, string $font, float $px, int $w): array {
  $lines = [];
  foreach (preg_split('/\n/', $text) as $para) {
    $line = '';
    foreach (preg_split('/\s+/', trim($para)) as $word) {
      $try = $line === '' ? $word : "$line $word";
      $box = imagettfbbox($px * 0.75, 0, $font, $try);
      if ($box[2] - $box[0] > $w && $line !== '') { $lines[] = $line; $line = $word; } else $line = $try;
    }
    $lines[] = $line;
  }
  return $lines;
}
/** The biggest size (from $px down) at which $text fits in $maxLines lines of $w pixels. */
function st_fit(string $text, string $font, float $px, int $w, int $maxLines): float {
  while ($px > 20 && count(st_wrap($text, $font, $px, $w)) > $maxLines) $px *= 0.92;
  return $px;
}
/** Draws $src over the box, filling it and cutting what spills over (like a cover photo). */
function st_cover_fill($dst, $src, int $x, int $y, int $w, int $h): void {
  $sw = imagesx($src); $sh = imagesy($src);
  $scale = max($w / $sw, $h / $sh);
  $cw = (int)round($w / $scale); $ch = (int)round($h / $scale);
  imagecopyresampled($dst, $src, $x, $y, (int)(($sw - $cw) / 2), (int)(($sh - $ch) / 2), $w, $h, $cw, $ch);
}
function st_jpeg($im, int $q = 88): string { ob_start(); imagejpeg($im, null, $q); return (string)ob_get_clean(); }
function st_in(float $inches): int { return (int)round($inches * ST_DPI); }

/** The coloring book's inside pages: title page, copyright page, then each picture on a right-hand page with a blank back. */
function st_book_interior(array $j, string $dir): int {
  $b = $j['book'];
  [$tw, $th] = ST_TRIMS['8.5x11'];
  $W = st_in($tw); $H = st_in($th); $m = st_in(0.6);
  $pdf = new StPdf("$dir/interior.pdf");
  $serif = st_font('LiberationSerif-Bold'); $sans = st_font('LiberationSans-Regular');
  // Title page
  $im = imagecreatetruecolor($W, $H); imagefill($im, 0, 0, imagecolorallocate($im, 255, 255, 255)); $ink = imagecolorallocate($im, 0, 0, 0);
  $px = st_fit($b['title'], $serif, 170, $W - 2 * $m, 3);
  $y = st_text($im, $b['title'], $serif, $px, $m, st_in(2.6), $W - 2 * $m, $ink, 'center', 1.2);
  st_text($im, 'by ' . $b['author'], $sans, 70, $m, $y + 60, $W - 2 * $m, $ink, 'center');
  if ($b['audience'] !== 'adults') {
    $y = st_text($im, 'This book belongs to:', $sans, 66, $m, st_in(7.4), $W - 2 * $m, $ink, 'center');
    imagesetthickness($im, 5); imageline($im, (int)($W * 0.2), $y + 170, (int)($W * 0.8), $y + 170, $ink);
  }
  $pdf->page($tw, $th, st_jpeg($im)); imagedestroy($im);
  // Copyright page
  $im = imagecreatetruecolor($W, $H); imagefill($im, 0, 0, imagecolorallocate($im, 255, 255, 255)); $ink = imagecolorallocate($im, 0, 0, 0);
  st_text($im, 'Copyright © ' . date('Y') . ' ' . $b['author'] . ". All rights reserved.\nNo part of this book may be copied without permission.", $sans, 40, $m, $H - st_in(2.2), $W - 2 * $m, $ink, 'center');
  $pdf->page($tw, $th, st_jpeg($im)); imagedestroy($im);
  // The pictures
  $boxW = $W - 2 * $m; $boxH = $H - 2 * $m;
  foreach ($j['parts'] as $i => $p) {
    if ($i === 0) continue;
    $src = @imagecreatefromjpeg("$dir/part$i.jpg");
    if (!$src) continue;
    imagefilter($src, IMG_FILTER_GRAYSCALE);
    imagefilter($src, IMG_FILTER_CONTRAST, -25);   // crisper black lines
    $im = imagecreatetruecolor($W, $H); imagefill($im, 0, 0, imagecolorallocate($im, 255, 255, 255));
    $s = min($boxW / imagesx($src), $boxH / imagesy($src));
    $dw = (int)(imagesx($src) * $s); $dh = (int)(imagesy($src) * $s);
    imagecopyresampled($im, $src, (int)(($W - $dw) / 2), (int)(($H - $dh) / 2), 0, 0, $dw, $dh, imagesx($src), imagesy($src));
    $pdf->page($tw, $th, st_jpeg($im, 85)); imagedestroy($im); imagedestroy($src);
    $pdf->page($tw, $th);   // blank back, so markers don't show through
  }
  return $pdf->close();
}
/** The paperback cover: back, spine and front on one sheet, with 0.125" bleed all round, at 300 dpi. */
function st_book_cover(array $j, string $dir, int $pages): array {
  $b = $j['book'];
  [$tw, $th] = ST_TRIMS[$b['trim']];
  $spine = $pages * ST_SPINE_IN;
  $wIn = 2 * $tw + $spine + 2 * ST_BLEED; $hIn = $th + 2 * ST_BLEED;
  $W = st_in($wIn); $H = st_in($hIn);
  $art = imagecreatefromjpeg("$dir/part0.jpg");
  // The back and spine take the art's main color, darkened so white words read well.
  $one = imagecreatetruecolor(1, 1); imagecopyresampled($one, $art, 0, 0, 0, 0, 1, 1, imagesx($art), imagesy($art));
  $c = imagecolorat($one, 0, 0); imagedestroy($one);
  [$r, $g, $bl] = [($c >> 16) & 255, ($c >> 8) & 255, $c & 255];
  $k = 0.42;
  $im = imagecreatetruecolor($W, $H);
  $bg = imagecolorallocate($im, (int)($r * $k), (int)($g * $k), (int)($bl * $k));
  $white = imagecolorallocate($im, 255, 255, 255);
  imagefill($im, 0, 0, $bg);
  $frontX = st_in(ST_BLEED + $tw + $spine);
  st_cover_fill($im, $art, $frontX, 0, $W - $frontX, $H);
  // Back: title, then the back-cover words, kept clear of the barcode box
  $serif = st_font('LiberationSerif-Bold'); $sans = st_font('LiberationSans-Regular');
  $x = st_in(ST_BLEED + 0.6); $w = st_in($tw - 1.2);
  $y = st_text($im, $b['title'], $serif, st_fit($b['title'], $serif, 96, $w, 2), $x, st_in(ST_BLEED + 0.7), $w, $white, 'left', 1.2);
  $room = st_in(ST_BLEED + $th - 0.25 - 1.2 - 0.3) - ($y + 60);
  $px = 56;
  while ($px > 30 && count(st_wrap($b['blurb'], $sans, $px, $w)) * $px * 1.45 > $room) $px -= 2;
  st_text($im, $b['blurb'], $sans, $px, $x, $y + 40, $w, $white, 'left', 1.45);
  // Barcode box: KDP prints the barcode here (2" x 1.2", 0.25" in from the trim edges)
  $bx2 = st_in(ST_BLEED + $tw - 0.25); $by2 = st_in(ST_BLEED + $th - 0.25);
  imagefilledrectangle($im, $bx2 - st_in(2), $by2 - st_in(1.2), $bx2, $by2, $white);
  // Spine words, top to bottom, only when the spine is wide enough
  if ($pages >= ST_SPINE_TEXT_PAGES) {
    $sx = st_in(ST_BLEED + $tw); $sw = st_in($spine);
    $text = $b['title'] . '   ·   ' . $b['author'];
    $px = min($sw * 0.5, 60.0);
    while ($px > 12) { $box = imagettfbbox($px * 0.75, 0, $sans, $text); if ($box[2] - $box[0] < st_in($th - 1)) break; $px *= 0.92; }
    $box = imagettfbbox($px * 0.75, 0, $sans, $text); $len = $box[2] - $box[0];
    imagettftext($im, $px * 0.75, -90, $sx + (int)(($sw - $px * 0.72) / 2), (int)(($H - $len) / 2), $white, $sans, $text);
  }
  $pdf = new StPdf("$dir/cover.pdf");
  $pdf->page($wIn, $hIn, st_jpeg($im, 92));
  $pdf->close();
  imagedestroy($im);
  // eBook cover, 1600 x 2560: the art on a blurred copy of itself
  $e = imagecreatetruecolor(1600, 2560);
  $small = imagecreatetruecolor(80, 128); st_cover_fill($small, $art, 0, 0, 80, 128);
  for ($n = 0; $n < 6; $n++) imagefilter($small, IMG_FILTER_GAUSSIAN_BLUR);
  imagecopyresampled($e, $small, 0, 0, 0, 0, 1600, 2560, 80, 128); imagedestroy($small);
  $s = min(1600 / imagesx($art), 2560 / imagesy($art));
  $dw = (int)(imagesx($art) * $s); $dh = (int)(imagesy($art) * $s);
  imagecopyresampled($e, $art, (int)((1600 - $dw) / 2), (int)((2560 - $dh) / 2), 0, 0, $dw, $dh, imagesx($art), imagesy($art));
  file_put_contents("$dir/ebook-cover.jpg", st_jpeg($e, 90)); imagedestroy($e);
  imagedestroy($art);
  return ['w' => $wIn, 'h' => $hIn, 'spine' => $spine];
}
function st_book_build(array $j): array {
  @set_time_limit(300); ignore_user_abort(true);
  $b = $j['book']; $id = $j['id']; $dir = st_book_dir($id); $pub = st_pub_dir();
  $coloring = $j['model'] === 'coloring';
  try {
    $pages = $coloring ? st_book_interior($j, $dir) : (int)$b['pages'];
    $cv = st_book_cover($j, $dir, $pages);
  } catch (Throwable $e) {
    st_log('book build failed', ['job' => $id, 'error' => $e->getMessage()]);
    $j['status'] = 'failed'; $j['error'] = 'Could not put the files together.';
    return $j;
  }
  [$tw, $th] = ST_TRIMS[$b['trim']];
  $trim = rtrim(rtrim(number_format($tw, 3), '0'), '.') . ' x ' . rtrim(rtrim(number_format($th, 3), '0'), '.') . ' in';
  $how = "Your book files from Spark Studios: \"{$b['title']}\"\n\n"
    . "PAPERBACK on Amazon KDP (kdp.amazon.com):\n"
    . "- Trim size: $trim\n"
    . ($coloring ? "- Bleed settings: No bleed\n- Paper and ink: White paper, black ink\n- Manuscript: upload interior.pdf ($pages pages)\n" : "- Paper: White\n")
    . "- Cover: choose \"Upload a cover you already have\" and upload paperback-cover.pdf.\n"
    . "  It is made for $pages pages on white paper (spine " . number_format($cv['spine'], 3) . " in, full size " . number_format($cv['w'], 3) . ' x ' . number_format($cv['h'], 3) . " in).\n"
    . "  If your page count or paper is different, make the cover again with the right page count.\n"
    . "  The white box on the back is where Amazon prints the barcode.\n\n"
    . "KINDLE EBOOK: upload ebook-cover.jpg as the cover (1600 x 2560).\n\n"
    . "Before you publish, check everything in KDP's previewer, including the spelling of the title and your name on the cover art.\n"
    . "You can redo any file in the studio.\n";
  file_put_contents("$dir/HOW-TO-UPLOAD.txt", $how);
  copy("$dir/part0.jpg", "$dir/front-cover-art.jpg");
  $zip = new ZipArchive();
  $zip->open("$pub/$id.zip", ZipArchive::CREATE | ZipArchive::OVERWRITE);
  $in = ['HOW-TO-UPLOAD.txt' => 'HOW-TO-UPLOAD.txt', 'paperback-cover.pdf' => 'cover.pdf', 'ebook-cover.jpg' => 'ebook-cover.jpg', 'front-cover-art.jpg' => 'front-cover-art.jpg'];
  if ($coloring) $in['interior.pdf'] = 'interior.pdf';
  foreach ($in as $name => $f) $zip->addFile("$dir/$f", $name);
  $zip->close();
  // Each file also on its own, so it opens straight away on a phone or iPad
  copy("$dir/cover.pdf", "$pub/$id-cover.pdf");
  copy("$dir/ebook-cover.jpg", "$pub/$id-ebook.jpg");
  if ($coloring) copy("$dir/interior.pdf", "$pub/$id-interior.pdf");
  // The picture in the list: the front cover art, smaller
  $art = imagecreatefromjpeg("$dir/part0.jpg");
  $t = imagecreatetruecolor(900, (int)(900 * imagesy($art) / imagesx($art)));
  imagecopyresampled($t, $art, 0, 0, 0, 0, imagesx($t), imagesy($t), imagesx($art), imagesy($art));
  file_put_contents("$pub/$id.jpg", st_jpeg($t, 85)); imagedestroy($t); imagedestroy($art);
  $j['status'] = 'done'; $j['file'] = "$id.jpg"; $j['pages'] = $pages;
  $j['files'] = array_values(array_filter([
    $coloring ? ['Inside pages (PDF)', "m/$id-interior.pdf"] : null,
    ['Paperback cover (PDF)', "m/$id-cover.pdf"],
    ['eBook cover', "m/$id-ebook.jpg"],
    ['Everything + upload steps (zip)', "m/$id.zip"],
  ]));
  return $j;
}

/** A small PDF writer: each page is one JPEG picture (or blank), at the page size given in inches. */
final class StPdf {
  private $fh; private array $off = []; private array $pages = []; private int $n = 2;
  function __construct(string $path) { $this->fh = fopen($path, 'wb'); fwrite($this->fh, "%PDF-1.4\n%\xE2\xE3\xCF\xD3\n"); }
  private function obj(int $id, string $body): void { $this->off[$id] = ftell($this->fh); fwrite($this->fh, "$id 0 obj\n$body\nendobj\n"); }
  function page(float $wIn, float $hIn, ?string $jpeg = null): void {
    $w = round($wIn * 72, 3); $h = round($hIn * 72, 3);
    $res = ''; $content = '';
    if ($jpeg !== null) {
      $info = getimagesizefromstring($jpeg);
      $cs = ($info['channels'] ?? 3) === 1 ? '/DeviceGray' : '/DeviceRGB';
      $img = ++$this->n;
      $this->obj($img, "<< /Type /XObject /Subtype /Image /Width {$info[0]} /Height {$info[1]} /ColorSpace $cs /BitsPerComponent 8 /Filter /DCTDecode /Length " . strlen($jpeg) . " >>\nstream\n$jpeg\nendstream");
      $res = "/Resources << /XObject << /Im0 $img 0 R >> >>";
      $content = "q $w 0 0 $h 0 0 cm /Im0 Do Q";
    }
    $c = ++$this->n;
    $this->obj($c, '<< /Length ' . strlen($content) . " >>\nstream\n$content\nendstream");
    $p = ++$this->n;
    $this->obj($p, "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 $w $h] /TrimBox [0 0 $w $h] /Contents $c 0 R $res >>");
    $this->pages[] = $p;
  }
  /** Finishes the file; returns the number of pages. */
  function close(): int {
    $this->obj(2, '<< /Type /Pages /Kids [' . implode(' ', array_map(fn($p) => "$p 0 R", $this->pages)) . '] /Count ' . count($this->pages) . ' >>');
    $this->obj(1, '<< /Type /Catalog /Pages 2 0 R >>');
    $x = ftell($this->fh);
    $xref = "xref\n0 " . ($this->n + 1) . "\n0000000000 65535 f \n";
    for ($i = 1; $i <= $this->n; $i++) $xref .= sprintf("%010d 00000 n \n", $this->off[$i] ?? 0);
    fwrite($this->fh, $xref . "trailer\n<< /Size " . ($this->n + 1) . " /Root 1 0 R >>\nstartxref\n$x\n%%EOF\n");
    fclose($this->fh);
    return count($this->pages);
  }
}
