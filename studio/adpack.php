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
