<?php
/* Spark Studios price list and AI models. 1 credit = 1 cent.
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
  'p25'  => ['label' => '$25',  'cents' => 2500,  'credits' => 2500,  'price' => 'price_1UofuDDdMQizXorWNRu3Z3yV'],
  'p50'  => ['label' => '$50',  'cents' => 5000,  'credits' => 5000,  'price' => 'price_1UofuDDdMQizXorWl7IJRvth'],
  'p100' => ['label' => '$100', 'cents' => 10000, 'credits' => 10500, 'price' => 'price_1UofuDDdMQizXorWi6Vwh8th'],
];

/* tool => models. The first model is the one Simple mode uses. 'photo' = needs (required) or takes (optional) a photo. */
const ST_TOOLS = [
  'image' => ['kind' => 'image', 'photo' => 'no', 'models' => [
    'flux'      => ['name' => 'FLUX', 'fal' => 'fal-ai/flux/schnell', 'price' => 5, 'cost' => 1, 'in' => 'flux'],
    'fluxpro'   => ['name' => 'FLUX Pro', 'fal' => 'fal-ai/flux-pro/v1.1', 'price' => 10, 'cost' => 4, 'in' => 'flux'],
    'nano'      => ['name' => 'Nano Banana', 'fal' => 'fal-ai/nano-banana', 'price' => 10, 'cost' => 4, 'in' => 'nano'],
    /* GPT Image 2 (medium quality, ~4-6¢): the Emma & Bailey look. With characters it draws from their pictures (the edit endpoint). */
    'gptimg'    => ['name' => 'GPT Image 2', 'fal' => 'openai/gpt-image-2', 'fal_chars' => 'openai/gpt-image-2/edit', 'price' => 15, 'cost' => 6, 'in' => 'gptimg', 'chars' => true],
  ]],
  'edit' => ['kind' => 'image', 'photo' => 'required', 'models' => [
    'nanoedit'  => ['name' => 'Nano Banana', 'fal' => 'fal-ai/nano-banana/edit', 'price' => 10, 'cost' => 4, 'in' => 'urls'],
    'kontext'   => ['name' => 'FLUX Kontext', 'fal' => 'fal-ai/flux-pro/kontext', 'price' => 10, 'cost' => 4, 'in' => 'url'],
    'gptedit'   => ['name' => 'GPT Image 2', 'fal' => 'openai/gpt-image-2/edit', 'price' => 15, 'cost' => 6, 'in' => 'urls'],
    'seedream'  => ['name' => 'Seedream', 'fal' => 'fal-ai/bytedance/seedream/v4/edit', 'price' => 8, 'cost' => 3, 'in' => 'urls'],
  ]],
  /* Photo tools that need no words: 'noprompt' (the creation is labelled with the tool's name). */
  'upscale' => ['kind' => 'image', 'photo' => 'required', 'noprompt' => 'Upscale', 'models' => [
    'crisp' => ['name' => 'Crisp Upscale', 'fal' => 'fal-ai/recraft/upscale/crisp', 'price' => 5, 'cost' => 1, 'in' => 'img'],
  ]],
  'cutout' => ['kind' => 'image', 'photo' => 'required', 'noprompt' => 'Remove background', 'models' => [
    'bria' => ['name' => 'Clean Cut-out', 'fal' => 'fal-ai/bria/background/remove', 'price' => 5, 'cost' => 2, 'in' => 'img'],
  ]],
  /* Talking avatar: a face photo says the typed words. Step 1 makes the voice (Seed Audio, same voices as voiceovers),
     step 2 the video. OmniHuman v2 10.5¢/s, Kling Avatar v2 5.6¢/s; priced for the longest words each length allows, about 1.5x. */
  'avatar' => ['kind' => 'video', 'photo' => 'required', 'models' => [
    'omni'    => ['name' => 'OmniHuman (most lifelike)', 'fal' => 'bytedance/omnihuman/v2', 'in' => 'avatar', 'voices' => true, 'price' => 245, 'cost' => 163,
                  'secs' => [15 => [245, 163], 30 => [490, 325], 60 => [975, 649]], 'maxlens' => [15 => 230, 30 => 450, 60 => 900], 'maxlen' => 900],
    'klingav' => ['name' => 'Kling Avatar', 'off' => true, 'use' => 'omni', 'fal' => 'fal-ai/kling-video/ai-avatar/v2/standard', 'in' => 'avatar', 'voices' => true, 'price' => 135, 'cost' => 90,
                  'secs' => [15 => [135, 90], 30 => [270, 179], 60 => [535, 356]], 'maxlens' => [15 => 230, 30 => 450, 60 => 900], 'maxlen' => 900],
  ]],
  /* Voice and music (kind 'audio'). Voiceover: Seed Audio, $0.1875 a minute, text up to 900 characters (about a minute).
     Music: ElevenLabs Music v2.5, 60¢ a minute. Sound effects: ElevenLabs, 0.2¢ a second (30 s at most). About 1.5x cost. */
  'voice' => ['kind' => 'audio', 'photo' => 'no', 'models' => [
    'speech' => ['name' => 'Voiceover', 'fal' => 'bytedance/seed-audio-1.0', 'price' => 35, 'cost' => 19, 'in' => 'tts', 'voices' => true, 'maxlen' => 900],
    'music'  => ['name' => 'Song or music', 'fal' => 'elevenlabs/music/v2.5', 'price' => 45, 'cost' => 30, 'in' => 'music',
                 'secs' => [30 => [45, 30], 60 => [90, 60], 120 => [180, 120]]],
    'sfx'    => ['name' => 'Sound effect', 'fal' => 'elevenlabs/sound-effects/v3', 'price' => 9, 'cost' => 6, 'in' => 'sfx'],
  ]],
  /* Videos: 'secs' = length in seconds => [price in credits, our cost in cents]. Kling 3 costs 8.4¢/s (Standard)
     and 11.2¢/s (Pro) with sound off; prices are about 2x cost. Seedance Lite is marked old by its maker: Budget only. */
  'video' => ['kind' => 'video', 'photo' => 'optional', 'models' => [
    'kling3'    => ['name' => 'Kling 3', 'fal' => 'fal-ai/kling-video/v3/standard/text-to-video', 'fal_photo' => 'fal-ai/kling-video/v3/standard/image-to-video',
                    'price' => 90, 'cost' => 42, 'in' => 'kling3', 'secs' => [5 => [90, 42], 10 => [170, 84], 15 => [250, 126]], 'chars' => true, 'endpic' => true],
    'kling3pro' => ['name' => 'Kling 3 Pro', 'fal' => 'fal-ai/kling-video/v3/pro/text-to-video', 'fal_photo' => 'fal-ai/kling-video/v3/pro/image-to-video',
                    'price' => 120, 'cost' => 56, 'in' => 'kling3', 'secs' => [5 => [120, 56], 10 => [225, 112], 15 => [340, 168]], 'chars' => true, 'endpic' => true],
    /* Seedance 2.5 with references: characters go straight in as pictures (no opening picture needed), with sound and
       lip-synced speech. 720p costs 47.3¢/s (Flash 30.2¢/s); prices are about 1.5x cost (Joseph, 2026-12-20). */
    'seed25'    => ['name' => 'Seedance 2.5 (talking scenes)', 'fal' => 'bytedance/seedance-2.5/reference-to-video', 'price' => 360, 'cost' => 237, 'in' => 'seedref',
                    'secs' => [5 => [360, 237], 10 => [710, 473], 15 => [1070, 710], 20 => [1420, 946], 30 => [2130, 1419]], 'chars' => true, 'noframe' => true, 'frame' => 'gpt', 'check' => true, 'ext' => 29.1],
    'seed25f'   => ['name' => 'Seedance 2.5 Flash (talking scenes)', 'off' => true, 'use' => 'seed25', 'fal' => 'bytedance/seedance-2.5/flash/reference-to-video', 'price' => 230, 'cost' => 151, 'in' => 'seedref',
                    'secs' => [5 => [230, 151], 10 => [455, 302], 15 => [680, 454], 20 => [910, 605], 30 => [1360, 907]], 'chars' => true, 'noframe' => true, 'frame' => 'gpt', 'check' => true, 'ext' => 18.6],
    /* Grok Imagine 720p (7¢/s): the Emma & Bailey movie look. Characters go in through the opening picture (GPT Image 2). */
    'grok'      => ['name' => 'Grok Imagine', 'fal' => 'xai/grok-imagine-video/text-to-video', 'fal_photo' => 'xai/grok-imagine-video/image-to-video',
                    'price' => 70, 'cost' => 35, 'in' => 'grok', 'secs' => [5 => [70, 35], 10 => [140, 70], 15 => [210, 105]], 'chars' => true, 'frame' => 'gpt'],
    'seedance'  => ['name' => 'Seedance (budget)', 'fal' => 'fal-ai/bytedance/seedance/v1/lite/text-to-video', 'fal_photo' => 'fal-ai/bytedance/seedance/v1/lite/image-to-video',
                    'price' => 50, 'cost' => 18, 'in' => 'seedance', 'secs' => [5 => [50, 18], 10 => [100, 36]], 'endpic' => true],
  ]],
  /* Joins the clips of a longer scene into one video (not picked on the Create screen; see api.php 'join'). */
  /* Fixes for a finished video (buttons on the video, priced by its length; see ST_VFIX).
     Sharpen: ByteDance upscaler to 1080p, $0.0072 a second. New voice: the words in a chosen voice, then
     Sync lipsync-2 moves the mouths to them, $3 a minute. */
  'vfix' => ['kind' => 'video', 'photo' => 'no', 'hidden' => true, 'models' => [
    'sharpen' => ['name' => 'Sharpened video', 'fal' => 'fal-ai/bytedance-upscaler/upscale/video', 'price' => 5, 'cost' => 1, 'in' => 'vup'],
    'voice'   => ['name' => 'New voice', 'fal' => 'fal-ai/sync-lipsync/v2', 'price' => 10, 'cost' => 6, 'in' => 'lipsync', 'voices' => true],
    // Budget choice: Kling lip-sync, $0.014 a second, videos of 2-10 s only.
    'voicek'  => ['name' => 'New voice (budget)', 'fal' => 'fal-ai/kling-video/lipsync/audio-to-video', 'price' => 8, 'cost' => 3, 'in' => 'lipsync_k', 'voices' => true, 'maxsecs' => 10],
    // Wide to tall (9:16) for Shorts and Reels. AI fill: LTX 2.5 paints in the new top and bottom, $0.10 a second at 720p.
    // Smart crop: Veed follows whoever is talking (needs sound), $0.50 a minute.
    'tall'     => ['name' => 'Tall version (AI fill)', 'fal' => 'lightricks/ltx-2.5/reframe', 'price' => 15, 'cost' => 10, 'in' => 'reframe'],
    'tallcrop' => ['name' => 'Tall version (smart crop)', 'fal' => 'veed/reframe', 'price' => 5, 'cost' => 1, 'in' => 'reframe_crop'],
  ]],
  'rocket' => ['kind' => 'video', 'photo' => 'no', 'hidden' => true, 'models' => [   // Rocket Ads (rocket.php): priced by its parts
    'ugc' => ['name' => 'Rocket Ads · UGC video ad', 'price' => 0, 'cost' => 0, 'in' => 'rocket'],
    'vo'  => ['name' => 'Rocket Ads · voiceover video ad', 'price' => 0, 'cost' => 0, 'in' => 'rocket'],
  ]],
  'join' => ['kind' => 'video', 'photo' => 'no', 'hidden' => true, 'models' => [
    'merge'     => ['name' => 'Scene joiner', 'fal' => 'fal-ai/ffmpeg-api/merge-videos', 'price' => 5, 'cost' => 1, 'in' => 'merge'],
  ]],
];
/* Shown in the studio as "coming soon" until they are built. */
const ST_SOON = [];

/* Voiceover voices: id => [name, sample file]. A sample file means the voice is copied from that recording
   (Evie is the Emma & Bailey narrator); the others are the voice model's own preset voices.
   Every voice has a short sample at img/voices/<id>.mp3 for the page's play button. */
const ST_VOICES = [
  'evie' => ['Evie (storyteller, woman)', 'img/voices/evie.mp3'],
  'emma' => ['Emma (girl, Emma & Bailey)', 'img/voices/emma.mp3'], 'book' => ['The magic book (Emma & Bailey)', 'img/voices/book.mp3'],
  'pearl_en_zh' => ['Pearl (woman)', ''], 'mabel_en_zh' => ['Mabel (woman)', ''], 'sophie_en_zh' => ['Sophie (woman)', ''], 'jean_en_zh' => ['Jean (woman)', ''],
  'stokie_en' => ['Stokie (woman)', ''], 'lyla_mixed_en_zh' => ['Lyla (woman)', ''], 'esther_mixed_en_zh' => ['Esther (woman)', ''], 'mindy_en_es_id_pt_zh' => ['Mindy (woman)', ''],
  'corinne_mixed_en_zh' => ['Corinne (woman)', ''], 'nadia_en_zh' => ['Nadia (woman)', ''], 'opal_en_zh' => ['Opal (woman)', ''],
  'cedric_en_zh' => ['Cedric (man)', ''], 'kian_en_zh' => ['Kian (man)', ''], 'magnus_en_zh' => ['Magnus (man)', ''], 'quentin_en_zh' => ['Quentin (man, deep)', ''],
];
const ST_SPEEDS = ['slow' => 0.9, 'normal' => 1.0, 'fast' => 1.1];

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
/** A video's length: one the model offers, else its shortest. */
function st_secs(array $m, int $secs): int {
  if (empty($m['secs'])) return 0;
  return isset($m['secs'][$secs]) ? $secs : (int)array_key_first($m['secs']);
}
/** [price in credits, our cost in cents] for this model and length. */
function st_price(array $m, int $secs): array {
  return isset($m['secs'][$secs]) ? $m['secs'][$secs] : [(int)$m['price'], (int)$m['cost']];
}
/* Added to every video prompt: the models rush and stiffen people unless told the pace. */
const ST_VIDEO_PACE = 'natural realistic pace, smooth lifelike movement, people move independently';
/* Characters (Kling 3 "elements"): saved people that keep the same face and clothes in every video.
   Kling only takes them on picture-to-video, so without a starting picture the studio first makes one with
   Nano Banana from the character pictures (ST_FRAME_PRICE extra). Storyboard: 2-3 shots in one clip (Kling 3 multi_prompt). */
const ST_FRAME_FAL = 'fal-ai/nano-banana/edit';
const ST_FRAME_GPT = 'openai/gpt-image-2/edit';
const ST_FRAME_PRICE = 10;
/* Picture check (talking clips): the opening picture is made first (GPT Image 2) and waits for the person's OK. */
const ST_CHECK_PRICE = 12, ST_CHECK_COST = 6, ST_CHECK_REDOS = 5;
const ST_LOOK_RULE = 'Whoever speaks looks at the person they are talking to, not at the camera; nobody looks at the camera unless the words say so.';
const ST_FRAME_COST = 4;
const ST_MAX_CHARS = 3;
/* Extending a talking clip (Seedance 'extension'): the last ST_EXT_TAIL seconds of the old clip go in with the words, and the
   AI service charges for those seconds plus the new ones ('ext' = our cost in cents a second with a video in; 1.5x for customers). */
const ST_EXT_TAIL = 5.0;
const ST_EXT_MARKUP = 1.5;
function st_ext_price(array $m, float $tail, int $secs, bool $atCost): array {
  $cost = (int)ceil($m['ext'] * ($tail + $secs));
  return [$atCost ? max(1, $cost) : (int)ceil($cost * ST_EXT_MARKUP), $cost];
}
/* Seedance takes up to 10 pictures, so talking scenes can hold more: characters plus saved places and things. */
const ST_MAX_REFS = 6;
function st_max_chars(array $m): int { return ($m['in'] ?? '') === 'seedref' ? ST_MAX_REFS : ST_MAX_CHARS; }
const ST_VIDEO_AVOID = 'blur, distort, low quality, fast jerky motion, robotic stiff movement, people moving in sync';
/** The request body for fal.ai. $j has prompt, style, shape and photo (a data: URL or ''). */
function st_model_input(array &$m, array $j): array {
  $prompt = trim($j['prompt'] . (ST_STYLES[$j['style']] ?? '' ? ', ' . ST_STYLES[$j['style']] : ''));
  [$size, $ratio] = ST_SHAPES[$j['shape']] ?? ST_SHAPES['square'];
  $photo = $j['photo'] ?? '';
  if ($photo !== '' && isset($m['fal_photo'])) $m['fal'] = $m['fal_photo'];
  $secs = (string)st_secs($m, (int)($j['secs'] ?? 5));
  if (!empty($j['shots'])) $secs = (string)array_sum(array_column($j['shots'], 's'));
  $chars = $photo !== '' && $m['in'] === 'kling3' ? ($j['chars'] ?? []) : [];
  if ($m['in'] === 'gptimg' && !empty($j['chars'])) { $m['fal'] = $m['fal_chars']; $prompt = st_char_pics($prompt, $j['chars']); }
  $refs = [];
  $auds = [];
  // An end picture: the clip finishes on it (Kling 3 and Seedance budget, only with a starting picture).
  $end = $photo !== '' && !empty($m['endpic']) ? (string)($j['endpic'] ?? '') : '';
  $endIn = $end !== '' ? ['end_image_url' => $end] : [];
  if ($m['in'] === 'seedref') [$prompt, $refs, $auds] = st_seed_refs($prompt, $photo, $j['chars'] ?? []);
  if (in_array($m['in'], ['kling3', 'seedance', 'grok'], true)) $prompt = st_char_refs($prompt, $chars) . ', ' . ST_VIDEO_PACE;
  $styl = ST_STYLES[$j['style']] ?? '';
  return match ($m['in']) {
    'flux' => ['prompt' => $prompt, 'image_size' => $size, 'num_images' => 1, 'enable_safety_checker' => true],
    'nano' => ['prompt' => $prompt, 'num_images' => 1, 'aspect_ratio' => $ratio],
    'urls' => ['prompt' => $prompt, 'image_urls' => [$photo], 'num_images' => 1],
    'url' => ['prompt' => $prompt, 'image_url' => $photo],
    'img' => ['image_url' => $photo],
    'gptimg' => ['prompt' => $prompt, 'image_size' => $size, 'quality' => 'medium', 'num_images' => 1, 'output_format' => 'jpeg']
      + (!empty($j['chars']) ? ['image_urls' => array_column($j['chars'], 'url')] : []),
    'grok' => ['prompt' => $prompt, 'duration' => (int)$secs, 'resolution' => '720p'] + ($photo !== '' ? ['image_url' => $photo] : ['aspect_ratio' => $ratio]),
    'seedance' => ['prompt' => $prompt, 'resolution' => '720p', 'duration' => $secs] + ($photo !== '' ? ['image_url' => $photo] : ['aspect_ratio' => $ratio]) + $endIn,
    'kling3' => (empty($j['shots']) ? ['prompt' => $prompt]
        : ['multi_prompt' => array_map(fn($x) => ['prompt' => mb_substr(st_char_refs($x['p'], $chars) . ($styl ? ", $styl" : '') . ', ' . ST_VIDEO_PACE, 0, 510), 'duration' => (string)$x['s']], $j['shots']),
           'shot_type' => 'customize'])
      + ['duration' => $secs, 'generate_audio' => false, 'negative_prompt' => ST_VIDEO_AVOID]
      + ($photo !== '' ? ['start_image_url' => $photo] : ['aspect_ratio' => $ratio]) + $endIn
      + ($chars ? ['elements' => array_map(fn($c) => ['frontal_image_url' => $c['url'], 'reference_image_urls' => [$c['url']]], $chars)] : []),
    'seedref' => empty($j['ext_url'])
      ? ['prompt' => rtrim($prompt, '., ') . '. ' . ucfirst(ST_VIDEO_PACE) . '.', 'duration' => $secs, 'resolution' => '720p', 'aspect_ratio' => $ratio, 'generate_audio' => true]
        + ($refs ? ['image_urls' => $refs] : []) + ($auds ? ['audio_urls' => $auds] : [])
      : ['prompt' => 'Continue @Video1 from its last moment, with the same people, places, voices and look. ' . rtrim($prompt, '., ') . '. ' . ucfirst(ST_VIDEO_PACE) . '.',
         'task' => 'extension', 'video_urls' => [$j['ext_url']], 'duration' => $secs, 'resolution' => '720p', 'generate_audio' => true]
        + ($refs ? ['image_urls' => $refs] : []) + ($auds ? ['audio_urls' => $auds] : []),
    'tts' => st_tts_input($j),
    'avatar' => ['image_url' => $photo, 'audio_url' => (string)($j['audio'] ?? '')] + ($m['id'] === 'klingav' ? ['prompt' => 'natural friendly expression, gentle head movement'] : []),
    'music' => ['prompt' => $j['prompt'], 'music_length_ms' => (int)$secs * 1000, 'output_format' => 'mp3_44100_128'],
    'sfx' => ['text' => $j['prompt'], 'output_format' => 'mp3_44100_128'],
    'merge' => ['video_urls' => array_values($j['urls'] ?? [])],
    'reframe' => ['video_url' => (string)($j['src_url'] ?? ''), 'aspect_ratio' => '9:16', 'resolution' => '720p'],
    'reframe_crop' => ['video_url' => (string)($j['src_url'] ?? ''), 'captions' => 'none'],
    'vup' => ['video_url' => (string)($j['src_url'] ?? ''), 'target_resolution' => '1080p', 'enhancement_preset' => 'aigc'],
    'lipsync_k' => ['video_url' => (string)($j['src_url'] ?? ''), 'audio_url' => (string)($j['audio'] ?? '')],
    'lipsync' => ['video_url' => (string)($j['src_url'] ?? ''), 'audio_url' => (string)($j['audio'] ?? ''), 'sync_mode' => 'cut_off', 'model' => 'lipsync-2'],
  };
}
/** Points the AI at each character: their name in the words becomes @Element1, @Element2... (Kling's way of naming them). */
function st_char_refs(string $text, array $chars): string {
  $missing = [];
  foreach (array_values($chars) as $i => $c) {
    $tag = '@Element' . ($i + 1);
    $n = 0;
    if ($c['name'] !== '') $text = preg_replace('/\b' . preg_quote($c['name'], '/') . '\b/iu', $tag, $text, -1, $n);
    if (!$n) $missing[] = $tag;
  }
  return $missing ? $text . ' (with ' . implode(' and ', $missing) . ')' : $text;
}
/** Seedance references: the starting picture is @Image1, then each character; names in the words become their @ImageN.
    A character with a saved voice always speaks in it (@AudioN): their voice never changes from one creation to the next. */
function st_seed_refs(string $prompt, string $photo, array $chars): array {
  $refs = $photo !== '' ? [$photo] : [];
  if ($photo !== '') $prompt = "Starting scene: @Image1. $prompt";
  $missing = $names = $auds = [];
  foreach (array_values($chars) as $c) {
    $refs[] = $c['url']; $tag = '@Image' . count($refs); $n = 0;
    if ($c['name'] !== '') {
      // Swap the name for its picture only outside quotes: spoken lines keep the real name, or the video says "@Image3" aloud.
      $parts = preg_split('/("[^"]*"|\x{201C}[^\x{201D}]*\x{201D})/u', $prompt, -1, PREG_SPLIT_DELIM_CAPTURE);
      foreach ($parts as $k => $part) {
        if ($k % 2) continue;
        $parts[$k] = preg_replace('/\b' . preg_quote($c['name'], '/') . '\b/iu', $tag, $part, -1, $m); $n += $m;
      }
      $prompt = implode('', $parts);
      $names[] = "$tag is " . $c['name'] . (['prop' => ' (a place or thing in the story: when it appears, it looks exactly like its picture)',
        'product' => ' (a product: when it appears, it looks exactly like its picture, with the same label and colors)',
        'logo' => ' (a logo: when it appears, it is shown exactly as in its picture, never redrawn)'][$c['kind'] ?? ''] ?? '');
      if (!empty($c['voice']) && count($auds) < 5) { $auds[] = $c['voice']; $who = (string)($c['speaker'] ?? ''); $names[count($names) - 1] .= $who !== '' ? "; $who always speaks in the voice of @Audio" . count($auds) : ' and always speaks in the voice of @Audio' . count($auds); }
    }
    if (!$n) $missing[] = $tag;
  }
  if ($chars) $prompt .= ($missing ? ' (with ' . implode(' and ', $missing) . ')' : '') . '. ' . ($names ? implode(', ', $names) . '; when someone says a name out loud, say the name, never the picture label. ' : '')
    . 'Keep each character\'s face, hair, body, fur and clothing exactly as in their picture.';
  if (preg_match('/"[^"]+"|\x{201C}/u', $prompt)) $prompt .= ' ' . ST_LOOK_RULE;
  return [$prompt, $refs, $auds];
}
/** Voiceover input: a preset voice by name, or a voice copied from its sample recording (@Audio1). */
function st_tts_input(array $j): array {
  $v = isset(ST_VOICES[$j['voice'] ?? '']) ? $j['voice'] : 'evie';
  $in = ['speed' => ST_SPEEDS[$j['speed'] ?? 'normal'] ?? 1.0, 'output_format' => 'mp3', 'sample_rate' => 44100];
  if (!empty($j['voice_url'])) return $in + ['audio_urls' => [$j['voice_url']], 'prompt' => ST_TTS_COPY . $j['prompt']];   // a saved character's own voice
  if (ST_VOICES[$v][1] === '') return $in + ['voice' => $v, 'prompt' => $j['prompt']];
  return $in + ['audio_urls' => [ST_SITE . '/' . ST_VOICES[$v][1]], 'prompt' => ST_TTS_COPY . $j['prompt']];
}
const ST_TTS_FAL = 'bytedance/seed-audio-1.0';
/** Video fixes, priced by length: [credits a second, plus, at least] for the price and for our cost. */
const ST_VFIX = ['sharpen' => ['price' => [1.1, 0, 5], 'cost' => [0.72, 0, 1]], 'voice' => ['price' => [7.5, 2, 10], 'cost' => [5, 1, 6]],
  'voicek' => ['price' => [2.1, 2, 8], 'cost' => [1.4, 1, 3]],
  'tall' => ['price' => [15, 0, 15], 'cost' => [10, 0, 10]], 'tallcrop' => ['price' => [2, 0, 5], 'cost' => [0.84, 0, 1]]];
function st_vfix_price(string $do, int $secs, bool $atCost): array {
  $f = fn($r) => (int)max($r[2], ceil($secs * $r[0]) + $r[1]);
  $cost = $f(ST_VFIX[$do]['cost']);
  return [$atCost ? $cost : $f(ST_VFIX[$do]['price']), $cost];
}
const ST_TTS_COPY = '';   // plain words read as close to the sample as an instruction did (test 2026-12-20)
/** People charged at cost (the owner's own account): they pay only what the AI service charges. */
function st_at_cost(?array $u): bool { return !empty($u['at_cost']); }
/** For a picture with characters: says which reference picture is which person. */
function st_char_pics(string $prompt, array $chars): string {
  $who = $rules = [];
  foreach (array_values($chars) as $i => $c) {
    $n = 'picture ' . ($i + 1); $k = $c['kind'] ?? 'char'; $nm = $c['name'] !== '' ? $c['name'] : '';
    $who[] = "$n shows " . ($nm ?: ['product' => 'the product', 'logo' => 'the logo', 'prop' => 'a place or thing'][$k] ?? 'a character');
    $rules[$k] = ['char' => "keep each character's face, hair, body, fur and clothing exactly the same, drawn in the same style",
      'product' => "show each product exactly as in its picture: the same shape, colors, materials, label and printed words, never redesigned",
      'logo' => "place each logo exactly as in its picture, small and clear, with the same letters, shapes and colors, never redrawn or reworded",
      'prop' => "each place or thing looks exactly like its picture"][$k] ?? '';
  }
  return rtrim($prompt, '. ') . '. Use the reference pictures (' . implode('; ', $who) . '): ' . implode('; ', array_filter($rules)) . '.';
}
/** The opening picture for a video with characters but no starting picture: the characters placed in the first moment. */
function st_frame_input(array $j): array {
  $first = !empty($j['shots']) ? $j['shots'][0]['p'] : $j['prompt'];
  $names = implode(', ', array_map(fn($c, $i) => 'character ' . ($i + 1) . ($c['name'] !== '' ? ' (' . $c['name'] . ')' : '') . ' is the one in picture ' . ($i + 1), $j['chars'], array_keys($j['chars'])));
  [, $ratio] = ST_SHAPES[$j['shape']] ?? ST_SHAPES['wide'];
  $gpt = ($j['frame_model'] ?? '') === 'gpt';
  [$size] = ST_SHAPES[$j['shape']] ?? ST_SHAPES['wide'];
  return ($gpt ? ['image_size' => $size, 'quality' => 'medium', 'output_format' => 'jpeg'] : []) + ['prompt' => "The opening moment of a film scene: $first. $names. Keep each character's face, hair, body, fur and clothing exactly as in their picture. Only these are the main characters. "
    . (preg_match('/"[^"]+"|\x{201C}/u', $first) ? 'Show the moment just before the first line is spoken, everyone already turned toward the person they will talk to. ' . ST_LOOK_RULE . ' ' : '')
    . (ST_STYLES[$j['style']] ?? '' ?: 'realistic photo, natural light'),
    'image_urls' => array_column($j['chars'], 'url'), 'num_images' => 1] + ($gpt ? [] : ['aspect_ratio' => $ratio]);
}
/** Demo mode (no AI key saved yet): a sample from the studio's own pictures. */
function st_demo_sample(array $j): string {
  if ($j['kind'] === 'video') return 'video-real.mp4';
  if ($j['kind'] === 'audio') return 'voices/evie.mp3';
  return ['photo' => 'product-hero.jpg', 'cinematic' => 'cinematic.jpg', 'd3' => 'character3d.jpg', 'anime' => 'animation.jpg',
    'illus' => 'illustration.jpg', 'product' => 'product-blue.jpg'][$j['style']] ?? 'interior.jpg';
}
/** Talking tools offer only the top model (Joseph, 2026-12-25: "on all talking products we use the top tool, no other
    options to choose from"). Retired models ('off') stay defined so older creations still work; a request for one gets
    its 'use' model, anything unknown the tool's first open model. */
function st_open_models(string $tool): array { return array_filter(ST_TOOLS[$tool]['models'], fn($m) => empty($m['off'])); }
function st_live_model(string $tool, string $mid): string {
  $all = ST_TOOLS[$tool]['models'];
  if (isset($all[$mid]) && empty($all[$mid]['off'])) return $mid;
  if (isset($all[$mid]['use'])) return $all[$mid]['use'];
  return (string)array_key_first(st_open_models($tool));
}

/** The price list the page shows. */
function st_catalog(bool $atCost = false): array {
  $tools = [];
  foreach (ST_TOOLS as $t => $d) {
    if (!empty($d['hidden'])) continue;
    $tools[$t] = ['photo' => $d['photo'], 'noprompt' => !empty($d['noprompt']), 'models' => array_map(fn($k, $m) => ['id' => $k, 'name' => $m['name'], 'price' => $atCost ? max(1, (int)$m['cost']) : $m['price']]
      + (empty($m['secs']) ? [] : ['secs' => array_map(fn($x) => $atCost ? max(1, $x[1]) : $x[0], $m['secs'])]) + (empty($m['chars']) ? [] : ['chars' => true, 'maxchars' => st_max_chars($m)]) + (empty($m['noframe']) ? [] : ['noframe' => true]) + (empty($m['check']) ? [] : ['check' => true]) + (empty($m['endpic']) ? [] : ['endpic' => true]) + (empty($m['ext']) ? [] : ['ext' => $m['ext'], 'extx' => $atCost ? 1 : ST_EXT_MARKUP]) + (empty($m['voices']) ? [] : ['voices' => true, 'maxlen' => $m['maxlen']] + (empty($m['maxlens']) ? [] : ['maxlens' => $m['maxlens']])), array_keys(st_open_models($t)), st_open_models($t))];
  }
  return ['tools' => $tools, 'vfix' => array_map(fn($x) => $atCost ? $x['cost'] : $x['price'], ST_VFIX), 'book' => array_map(fn($x) => $atCost ? $x['cost'] : $x['price'], ST_BOOK_KINDS), 'voices' => array_map(fn($k, $v) => [$k, $v[0]], array_keys(ST_VOICES), ST_VOICES), 'frame' => $atCost ? ST_FRAME_COST : ST_FRAME_PRICE, 'check' => $atCost ? ST_CHECK_COST : ST_CHECK_PRICE, 'episode' => $atCost ? 0 : ST_EP_PRICE, 'atCost' => $atCost, 'soon' => ST_SOON, 'packs' => array_map(fn($p) => ['label' => $p['label'], 'credits' => $p['credits']], ST_PACKS)];
}
