<?php
/* Spark Studio price list and AI models. 1 credit = 1 cent.
 * 'price' = what the customer pays in credits; 'cost' = our estimated wholesale cost in cents (fal.ai list price),
 * used for the daily safety limit and the admin profit view. Check real costs on fal.ai's usage page and adjust here.
 * Model ids are fal.ai endpoint names (https://fal.ai/models). If one is renamed, jobs fail and are refunded,
 * and the admin Creations list shows the error. */
declare(strict_types=1);

/* Stripe tax category for credits (Managed Payments needs one on every product): general electronically supplied services. */
const ST_TAX_CODE = 'txcd_10000000';

/* Top-ups: the same products and prices that are in Stripe (docs/spark-studio/README.md). */
const ST_PACKS = [
  'p10'  => ['label' => '$10',  'cents' => 1000,  'credits' => 1000,  'price' => 'price_1UofuCDdMQizXorWOdlDQqZC'],
  'p25'  => ['label' => '$25',  'cents' => 2500,  'credits' => 2625,  'price' => 'price_1UofuDDdMQizXorWNRu3Z3yV'],
  'p50'  => ['label' => '$50',  'cents' => 5000,  'credits' => 5500,  'price' => 'price_1UofuDDdMQizXorWl7IJRvth'],
  'p100' => ['label' => '$100', 'cents' => 10000, 'credits' => 11500, 'price' => 'price_1UofuDDdMQizXorWi6Vwh8th'],
];

/* tool => models. The first model is the one Simple mode uses. 'photo' = needs (required) or takes (optional) a photo. */
const ST_TOOLS = [
  'image' => ['kind' => 'image', 'photo' => 'no', 'models' => [
    'flux'      => ['name' => 'FLUX', 'fal' => 'fal-ai/flux/schnell', 'price' => 5, 'cost' => 1, 'in' => 'flux'],
    'fluxpro'   => ['name' => 'FLUX Pro', 'fal' => 'fal-ai/flux-pro/v1.1', 'price' => 10, 'cost' => 4, 'in' => 'flux'],
    'nano'      => ['name' => 'Nano Banana', 'fal' => 'fal-ai/nano-banana', 'price' => 10, 'cost' => 4, 'in' => 'nano'],
  ]],
  'edit' => ['kind' => 'image', 'photo' => 'required', 'models' => [
    'nanoedit'  => ['name' => 'Nano Banana', 'fal' => 'fal-ai/nano-banana/edit', 'price' => 10, 'cost' => 4, 'in' => 'urls'],
    'kontext'   => ['name' => 'FLUX Kontext', 'fal' => 'fal-ai/flux-pro/kontext', 'price' => 10, 'cost' => 4, 'in' => 'url'],
    'seedream'  => ['name' => 'Seedream', 'fal' => 'fal-ai/bytedance/seedream/v4/edit', 'price' => 8, 'cost' => 3, 'in' => 'urls'],
  ]],
  'video' => ['kind' => 'video', 'photo' => 'optional', 'models' => [
    'seedance'  => ['name' => 'Seedance', 'fal' => 'fal-ai/bytedance/seedance/v1/lite/text-to-video', 'fal_photo' => 'fal-ai/bytedance/seedance/v1/lite/image-to-video',
                    'price' => 50, 'cost' => 18, 'in' => 'seedance'],
    'kling'     => ['name' => 'Kling', 'fal' => 'fal-ai/kling-video/v2.5-turbo/pro/text-to-video', 'fal_photo' => 'fal-ai/kling-video/v2.5-turbo/pro/image-to-video',
                    'price' => 90, 'cost' => 35, 'in' => 'kling'],
  ]],
];
/* Shown in the studio as "coming soon" until they are built. */
const ST_SOON = ['avatar' => 'Talking avatar', 'voice' => 'Voice and music', 'upscale' => 'Upscale', 'cutout' => 'Remove background', 'book' => 'Book author', 'templates' => 'Templates'];

const ST_STYLES = [
  'photo' => 'realistic photo, natural light, sharp detail',
  'cinematic' => 'cinematic film still, dramatic lighting, rich color',
  'd3' => '3D animated movie style, soft lighting, expressive',
  'anime' => 'anime style illustration, clean lines, vibrant',
  'illus' => 'storybook illustration, soft painted colors',
  'product' => 'professional product photo, studio lighting, clean background',
  'none' => '',
];
const ST_SHAPES = ['square' => ['square_hd', '1:1'], 'tall' => ['portrait_16_9', '9:16'], 'wide' => ['landscape_16_9', '16:9']];

/* The free try for visitors: one picture with this model. */
const ST_FREE_TOOL = 'image';
const ST_FREE_MODEL = 'flux';

function st_model(string $tool, string $model): array {
  $m = ST_TOOLS[$tool]['models'][$model] ?? null;
  return $m ? $m + ['id' => $model] : [];
}
/** The request body for fal.ai. $j has prompt, style, shape and photo (a data: URL or ''). */
function st_model_input(array &$m, array $j): array {
  $prompt = trim($j['prompt'] . (ST_STYLES[$j['style']] ?? '' ? ', ' . ST_STYLES[$j['style']] : ''));
  [$size, $ratio] = ST_SHAPES[$j['shape']] ?? ST_SHAPES['square'];
  $photo = $j['photo'] ?? '';
  if ($photo !== '' && isset($m['fal_photo'])) $m['fal'] = $m['fal_photo'];
  return match ($m['in']) {
    'flux' => ['prompt' => $prompt, 'image_size' => $size, 'num_images' => 1, 'enable_safety_checker' => true],
    'nano' => ['prompt' => $prompt, 'num_images' => 1, 'aspect_ratio' => $ratio],
    'urls' => ['prompt' => $prompt, 'image_urls' => [$photo], 'num_images' => 1],
    'url' => ['prompt' => $prompt, 'image_url' => $photo],
    'seedance' => ['prompt' => $prompt, 'resolution' => '720p', 'duration' => '5'] + ($photo !== '' ? ['image_url' => $photo] : ['aspect_ratio' => $ratio]),
    'kling' => ['prompt' => $prompt, 'duration' => '5'] + ($photo !== '' ? ['image_url' => $photo] : ['aspect_ratio' => $ratio]),
  };
}
/** Demo mode (no AI key saved yet): a sample from the studio's own pictures. */
function st_demo_sample(array $j): string {
  if ($j['kind'] === 'video') return 'video-real.mp4';
  return ['photo' => 'product-hero.jpg', 'cinematic' => 'cinematic.jpg', 'd3' => 'character3d.jpg', 'anime' => 'animation.jpg',
    'illus' => 'illustration.jpg', 'product' => 'product-blue.jpg'][$j['style']] ?? 'interior.jpg';
}
/** The price list the page shows. */
function st_catalog(): array {
  $tools = [];
  foreach (ST_TOOLS as $t => $d) {
    $tools[$t] = ['photo' => $d['photo'], 'models' => array_map(fn($k, $m) => ['id' => $k, 'name' => $m['name'], 'price' => $m['price']], array_keys($d['models']), $d['models'])];
  }
  return ['tools' => $tools, 'soon' => ST_SOON, 'packs' => array_map(fn($p) => ['label' => $p['label'], 'credits' => $p['credits']], ST_PACKS)];
}
