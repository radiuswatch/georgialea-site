<?php
// More than one child in one Emma and Bailey movie (Joseph, 2026-12-31: up to 3 children, $59.99 for two, $79.99 for three).
// The order keeps child 1 in photo.jpg and children 2 and 3 in photo2.jpg and photo3.jpg. To keep every movie picture at
// 3 saved references or fewer (children, "Emma and Bailey", the adventure friend), the photos go side by side into ONE
// Brand Vault picture, left to right in order. Used by movie-preview.php (instant previews) and tools/movie/auto.sh hero.

/** The order's children: [['name','hero','pronunciation'], ...], child 1 first. */
function mvk_kids(array $o): array {
  $all = array_merge([$o['child'] ?? []], $o['more_kids'] ?? []);
  return array_values(array_filter($all, fn($k) => !empty($k['name'])));
}

/** Writes the hero picture for the Brand Vault to $out and returns how many children it shows (0 = no photo). */
function mvk_sheet(string $dir, string $out): int {
  $files = []; foreach (['photo.jpg', 'photo2.jpg', 'photo3.jpg'] as $f) if (is_file("$dir/$f")) $files[] = "$dir/$f";
  if (!$files) return 0;
  if (count($files) === 1) { copy($files[0], $out); return 1; }
  $TW = 960; $H = 1200; $gap = 24; $tiles = [];
  foreach ($files as $f) {
    $im = @imagecreatefromjpeg($f); if (!$im) continue;
    $w = imagesx($im); $h = imagesy($im);
    $cw = (int)min($w, round($h * $TW / $H)); $ch = (int)min($h, round($cw * $H / $TW));   // 4:5 crop, a little above the middle
    $t = imagecreatetruecolor($TW, $H);
    imagecopyresampled($t, $im, 0, 0, (int)(($w - $cw) / 2), (int)max(0, ($h - $ch) * 0.35), $TW, $H, $cw, $ch);
    imagedestroy($im); $tiles[] = $t;
  }
  $n = count($tiles); $s = imagecreatetruecolor($n * $TW + ($n - 1) * $gap, $H);
  imagefill($s, 0, 0, imagecolorallocate($s, 255, 255, 255));
  foreach ($tiles as $i => $t) { imagecopy($s, $t, $i * ($TW + $gap), 0, 0, 0, $TW, $H); imagedestroy($t); }
  imagejpeg($s, $out, 92); imagedestroy($s);
  return $n;
}

const MVK_ORD = ['first', 'second', 'third'];
// The Super Hero suit as tools/movie/stories.py SUIT writes it (keep the two the same); swapped for each child's chosen color.
const MVK_SUIT = 'wearing a purple super suit with gold trim, a short gold cape, a big gold star on the chest and gold star wristbands, plain purple boots, NO mask, face fully visible';

// The Big Race racing suit and car (tools/movie/stories.py RACESUIT / CAR), same colors as the super suit (Joseph, 2026-12-31).
const MVK_RACESUIT = 'wearing a purple racing suit with white racing stripes and a white chest patch, matching purple racing gloves, a purple racing helmet with the visor up, face fully visible';
const MVK_CAR = 'a small shiny purple kid-size two-seat race car (a driver seat and a passenger seat side by side) with white racing stripes and a big white circle on the hood, open cockpit, chunky black tires, no writing or logos on the car';

/** The child's first initial for the chest star (Joseph, 2026-12-31), or '' when the name does not start with a plain letter. */
function mvk_initial(array $k): string {
  $n = trim((string)($k['name'] ?? ''));
  $ch = strtoupper(mb_substr($n, 0, 1));
  if (class_exists('Normalizer')) $ch = strtoupper(preg_replace('/\p{Mn}/u', '', (string)Normalizer::normalize($ch, Normalizer::FORM_D)));
  return preg_match('/^[A-Z]$/', $ch) ? $ch : '';
}
/** The suit text for the chosen colors ([] or no colors = the original purple), with each child's first initial on the chest star. */
function mvk_suit(array $kids): string {
  $c = array_map(fn($k) => preg_replace('/[^a-z]/', '', (string)($k['suit'] ?? '')) ?: 'purple', $kids);
  $l = array_map('mvk_initial', $kids);
  if (count($c) <= 1) {
    $t = str_replace('purple', $c[0] ?? 'purple', MVK_SUIT);
    return ($l[0] ?? '') !== '' ? str_replace('a big gold star on the chest', "a big gold star on the chest with a bold capital letter {$l[0]} in its center (the child's initial, the only letter on the suit)", $t) : $t;
  }
  if (array_filter($l)) {   // 2-3 children: each child's own color and initial
    return 'each wearing their own super suit with gold trim, a short gold cape, a big gold star on the chest with the child\'s own bold capital initial in its center, gold star wristbands and boots in the suit color, NO masks, faces fully visible; '
      . implode('; ', array_map(fn($x, $i) => 'the ' . MVK_ORD[$i] . " child: $x suit" . ($l[$i] !== '' ? ", letter {$l[$i]} on the chest star" : ', plain gold star'), $c, array_keys($c)));
  }
  if (count(array_unique($c)) === 1) return str_replace(['wearing a purple super suit', 'plain purple boots, NO mask, face fully visible'], ["each wearing a {$c[0]} super suit", "plain {$c[0]} boots, NO masks, faces fully visible"], MVK_SUIT);
  return 'each wearing their own super suit with gold trim, a short gold cape, a big gold star on the chest, gold star wristbands and boots in the suit color, NO masks, faces fully visible; suit colors: '
    . implode(', ', array_map(fn($x, $i) => 'the ' . MVK_ORD[$i] . " child $x", $c, array_keys($c)));
}

/** Fills a movie-previews.json prompt. $kids: [['kid'=>'boy|girl|child','look'=>'...'], ...]. One child = the original wording. */
/** The Big Race suit or car for the chosen colors, with each child's initial (mirrors race_text in tools/movie/make_movie.py). */
function mvk_race(array $kids, string $base): string {
  $c = array_map(fn($k) => preg_replace('/[^a-z]/', '', (string)($k['suit'] ?? '')) ?: 'purple', $kids ?: [[]]);
  $l = array_map('mvk_initial', $kids ?: [[]]);
  if (count($c) === 1) {
    $t = str_replace('purple', $c[0], $base);
    return $l[0] !== '' ? str_replace(['a white chest patch', 'a big white circle on the hood'], ["a white chest patch with a bold capital letter {$l[0]} on it", "a big white circle on the hood with a bold capital letter {$l[0]} in it"], $t) : $t;
  }
  $each = implode('; ', array_map(fn($x, $i) => 'the ' . MVK_ORD[$i] . " child: $x" . ($l[$i] !== '' ? ", letter {$l[$i]}" : ''), $c, array_keys($c)));
  return $base === MVK_CAR
    ? "one shared small shiny {$c[0]} kid-size race car with white racing stripes and a plain white circle on the hood, one open cockpit for a single driver, chunky black tires, no writing or logos on the car"
    : "each wearing their own racing suit with white racing stripes and a white chest patch with their initial, matching gloves and a matching racing helmet with the visor up, faces fully visible ($each)";
}
function mvk_fill(string $p, array $kids, string $vault): string {
  $n = count($kids);
  $race = str_contains($p, MVK_RACESUIT) || str_contains($p, MVK_CAR);
  if ((str_contains($p, MVK_SUIT) || $race) && array_filter(array_map('mvk_initial', $kids)))   // the initial is the one letter allowed
    $p = str_replace(['No text, no letters, no logos anywhere.', 'no text on clothes.'], ['No text, no words, no logos anywhere; the ONLY letter in the picture is the hero initial on ' . ($race ? 'the suit' . (str_contains($p, MVK_CAR) ? ' and car' : '') : 'each chest star') . '.', 'no other text on clothes.'], $p);
  $p = str_replace([MVK_SUIT . ',', MVK_SUIT], [mvk_suit($kids) . ',', mvk_suit($kids)], $p);
  $p = str_replace([MVK_RACESUIT, MVK_CAR], [mvk_race($kids, MVK_RACESUIT), mvk_race($kids, MVK_CAR)], $p);
  if ($n <= 1) return strtr($p, ['@@KID@@' => $kids[0]['kid'] ?? 'child', '@@LOOK@@' => $kids[0]['look'] ?? '', 'Movie hero VAULT' => $vault]);
  $who = implode(' ', array_map(fn($k, $i) => 'the ' . MVK_ORD[$i] . ' (' . ($i === 0 ? 'left' : ($i === $n - 1 ? 'right' : 'middle')) . " of the photo), a {$k['kid']}: {$k['look']};", $kids, array_keys($kids)));
  $p = preg_replace_callback('/the @@KID@@ from the "Movie hero VAULT" photo as a (REAL child|3D animated child with the same face, hair and skin tone): @@LOOK@@;/',
    fn($m) => "EXACTLY $n hero children from the \"$vault\" photo, which shows them side by side, each " . (str_starts_with($m[1], 'REAL') ? 'as a REAL child' : 'as a 3D animated child')
      . " with the same face, hair and skin tone as their own part of that photo: $who", $p);
  $p = strtr($p, [
    "the @@KID@@'s outstretched hand" => "the children's outstretched hands",
    'the @@KID@@ grins' => 'the children grin',
    'beside the @@KID@@ (wearing a ' => 'beside the children (each wearing a matching ',
    ') holds up a shiny gold medal' => ') hold up shiny gold medals',
    'holds up a shiny gold medal' => 'hold up shiny gold medals',
    'the @@KID@@ lifts the medal high' => 'the children lift their medals high',
    '@@KID@@' => 'children',
    'The hero photo is ONLY for the child\'s face' => 'The hero photo is ONLY for the children\'s faces',
    'Movie hero VAULT' => $vault,
  ]);
  if (str_starts_with($p, 'Classic 3D animated'))   // cartoon only: with 2-3 photos the photo realism wins unless the style is spelled out (test 2026-12-31). Real clips have no "REAL child" words, so test the cartoon opening instead (fix 2026-12-31: Real clips were getting the cartoon line)
    $p .= ' STYLE: every character, the hero children included, is a stylized 3D animated cartoon character like a family animated feature film: big expressive eyes, smooth soft-shaded skin, rounded simplified features. NOT a photo, NOT realistic people: turn the photos into cartoon versions of those children.';
  return $p . ' ' . ($n === 2 ? 'Both' : "All $n") . " hero children are clearly in the picture, each looks different, exactly like their own photo; never merge or swap their faces.";
}
