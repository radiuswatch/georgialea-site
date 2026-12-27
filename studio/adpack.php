<?php
/* Spark Studios Ad Pack (2026-12-23; idea from Kimi's review, Joseph: "Yes start Phase 1").
 * One product (from the Brand Vault, or a photo that is saved there), a line about it, and an optional offer
 * make 10, 20 or 30 ad pictures: different headlines, scenes and sizes, with the headline written on.
 * Each ad is a normal picture job (GPT Image 2 with the product, and the logo if picked, as reference pictures),
 * so each one appears in Your creations, can be fixed or brought to life, and is refunded on its own if it fails.
 * Price: the normal picture price for each ad, shown before anything is made. */
declare(strict_types=1);

const ST_AD_COUNTS = [10, 20, 30];
const ST_AD_TOOL = 'image';
const ST_AD_MODEL = 'gptimg';
/* Sizes: tall = TikTok, Reels and Stories; square = feeds; wide = Facebook and YouTube. 'mix' takes turns. */
const ST_AD_SIZES = ['mix' => ['tall', 'square', 'wide'], 'tall' => ['tall'], 'square' => ['square'], 'wide' => ['wide']];
/* Scenes the ads take turns through (the product always stays exactly as in its picture). */
const ST_AD_SCENES = [
  'clean studio product shot on a soft seamless background, crisp shadow, premium lighting',
  'lifestyle scene with the product in real everyday use, warm natural light, a happy person whose face is not the focus',
  'flat lay from above on a styled table with a few simple matching props',
  'bold solid color block background in the brand colors, graphic and eye-catching, the product large in the center',
  'outdoors in soft golden-hour sunlight, shallow depth of field',
  'cozy home setting, soft morning light, calm and inviting',
  'dark luxury background with dramatic rim light, elegant and high end',
  'a hand holding the product toward the camera, close up, clean background',
  'minimal pastel scene with simple geometric shapes, playful and modern',
  'the product on a bright kitchen or desk counter, clean, fresh and practical',
];
/* Headline shapes used when the writing AI is not available (the product name goes in {p}). */
const ST_AD_FALLBACK = ['Meet {p}', 'Perfect for your day', 'You will love {p}', 'Your new favorite', 'Simple. Beautiful. {p}', 'Treat yourself',
  'Try {p} today', 'Little things, big joy', 'See why people love it', 'Crafted with care', 'Ready when you are', 'Upgrade your routine'];

function st_ad_price(array $u, int $n): array {
  $m = st_model(ST_AD_TOOL, ST_AD_MODEL);
  return [st_at_cost($u) ? max(1, (int)$m['cost']) * $n : (int)$m['price'] * $n, (int)$m['cost'] * $n];
}
/** $n short headlines that use only what the person wrote (no invented prices, discounts, reviews or awards). */
function st_ad_hooks(string $name, string $about, string $offer, int $n): array {
  $out = [];
  if (!st_demo()) {
    $rules = 'You write short ad headlines for social media pictures. Reply with JSON only: {"h":["...","..."]}. Write exactly ' . $n . ' different headlines, '
      . 'each 2 to 7 words, plain and easy to read, no hashtags, no emoji, no quotation marks. Mix hook styles: a benefit, a question, a feeling, a problem solved, '
      . 'curiosity, a simple invitation. Use only facts the person gave. Never invent prices, discounts, ratings, reviews, awards, health claims or numbers; '
      . 'mention the offer only if one is given, and copy it exactly.';
    $r = st_fal('POST', 'https://fal.run/fal-ai/any-llm', ['model' => 'google/gemini-2.5-flash', 'system_prompt' => $rules,
      'prompt' => "Product: $name\nAbout it: $about\nOffer: " . ($offer !== '' ? $offer : '(none)')]);
    $txt = (string)($r['body']['output'] ?? '');
    if ($r['code'] === 200 && preg_match('/\{.*\}/s', $txt, $mm) && is_array($v = json_decode($mm[0], true)) && is_array($v['h'] ?? null))
      foreach ($v['h'] as $h) { $h = trim(preg_replace('/["\x{201C}\x{201D}#]/u', '', (string)$h)); if ($h !== '' && mb_strlen($h) <= 60) $out[] = $h; }
  }
  $out = array_values(array_unique($out));
  for ($i = 0; count($out) < $n; $i++) $out[] = str_replace('{p}', $name, ST_AD_FALLBACK[$i % count(ST_AD_FALLBACK)]);
  return array_slice($out, 0, $n);
}
/** The picture prompt for one ad. */
function st_ad_prompt(string $name, string $headline, string $offer, array $brand, string $scene, bool $logo): string {
  $cols = $brand['colors'] ? ' Use the brand colors ' . implode(', ', $brand['colors']) . ' for the headline and accents.' : '';
  return "A finished social media ad for $name. Scene: $scene. The product $name is the hero, large and sharp. "
    . "Write this headline in large, bold, very easy-to-read letters with strong contrast, spelled exactly: \"$headline\"."
    . ($offer !== '' ? " Add a small, clear badge that says exactly: \"$offer\"." : '')
    . ($brand['name'] !== '' ? " Small brand name \"{$brand['name']}\" at the bottom." : '')
    . ($logo ? ' Put the logo small in one corner.' : '')
    . "$cols Leave space around the text, keep all words inside the picture, no other words, no watermark, professional advertising design.";
}

/* ---------- UGC video add-on (Joseph, 2026-12-26: "I still want to use the ad tool that creates all variations"; "do both"):
 * one 15-second tall talking video in the casual phone-selfie style, made with the top talking tool (Seedance 2.5) from a
 * saved person in the Brand Vault (their saved natural voice is kept) holding the product. The presenter speaks for the
 * brand and never claims to be a customer (no fake reviews). Open to every signed-in account since 2026-12-27 (Joseph: "ad pack ok"). */
const ST_ADV_TOOL = 'video';
const ST_ADV_MODEL = 'seed25';
const ST_ADV_SECS = 15;
function st_adv_price(array $u): array {
  [$p, $c] = st_price(st_model(ST_ADV_TOOL, ST_ADV_MODEL), ST_ADV_SECS);
  return [st_at_cost($u) ? max(1, (int)$c) : (int)$p, (int)$c];
}
/** About 35 spoken words (15 seconds) from only what the person wrote. */
function st_adv_script(string $name, string $about, string $offer): string {
  if (!st_demo()) {
    $rules = 'You write the spoken words for a 15-second casual social media video ad, filmed selfie-style by the brand\'s presenter. '
      . 'Reply with JSON only: {"s":"..."}. 28 to 38 words, warm, upbeat and natural, like telling a friend a quick tip; start with a short hook, '
      . 'say what the product is and who it is for, end with a simple invitation to try it. The presenter speaks for the brand: never say they bought, '
      . 'used or reviewed it as a customer, no testimonials. Use only facts the person gave. Never invent prices, discounts, ratings, reviews, awards, '
      . 'health claims or numbers; mention the offer only if one is given, copied exactly. Never use the word "make"; say "create" instead. No hashtags, no emoji.';
    $r = st_fal('POST', 'https://fal.run/fal-ai/any-llm', ['model' => 'google/gemini-2.5-flash', 'system_prompt' => $rules,
      'prompt' => "Product: $name\nAbout it: $about\nOffer: " . ($offer !== '' ? $offer : '(none)')]);
    $txt = (string)($r['body']['output'] ?? '');
    if ($r['code'] === 200 && preg_match('/\{.*\}/s', $txt, $mm) && is_array($v = json_decode($mm[0], true))) {
      $s = trim(preg_replace('/["\x{201C}\x{201D}#]/u', '', (string)($v['s'] ?? '')));
      $w = str_word_count($s);
      if ($w >= 15 && $w <= 45) return $s;
    }
  }
  return "Okay, quick one. If you've been looking for something like this, meet $name. " . rtrim($about, '. ') . '.'
    . ($offer !== '' ? " $offer." : '') . ' Take a look today.';
}
/** The talking-video prompt: the person holds the phone and the product, says the words, then smiles and holds still. */
function st_adv_prompt(string $who, string $name, string $script): string {
  return "$who films a casual selfie video for social media at home in a bright, cozy room with soft daylight, holding the phone at arm's length "
    . "with one hand and the product $name in the other hand, showing it to the camera for a moment while talking. Slightly high angle, close, head and "
    . "upper body, tiny natural handheld movement. The product looks exactly like its picture. Eyes fully open, looking into the lens, quick natural "
    . "blinks. Nobody else is in the scene; only $who speaks, warm, upbeat and genuine, at a relaxed natural pace: \"$script\" "
    . 'After the last word, a warm closed-mouth smile and holding still. No music, no text, no camera cuts.';
}
