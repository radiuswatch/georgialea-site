<?php
/* Spark Studios API. Every call: api.php?a=<action>. POSTs only from this site.
 *   me (GET)         who is signed in, balance, creations, price list, free try left
 *   send_code        {email, human}     email a 6-digit sign-in code
 *   verify           {email, code}      sign in
 *   logout
 *   checkout         {pack}             Stripe Checkout link for a top-up
 *   create           form: tool, model, prompt, style, shape, photo (file)   start a creation (credits come off now)
 *   job (GET id)     check a creation; finished results are saved, failed ones refunded
 *   free             {prompt, style, shape, human, device}   the one free picture for visitors
 *   write            {kind, text, name, extra}   AI writing help for a tool's box (free, signed in)
 *   ask              {q, history}   the Ask Spark helper chat (assist.php)
 *   app_off          {id}   disconnect an AI app that uses the connector (mcp.php) */
declare(strict_types=1);
require __DIR__ . '/lib.php';
require_once __DIR__ . '/drama.php';   // Mini Dramas (private build: st_beta)

$a = (string)($_GET['a'] ?? '');
$post = $_SERVER['REQUEST_METHOD'] === 'POST';
if ($post && !st_same_origin()) st_json(['ok' => false, 'error' => 'Bad request.'], 400);
$in = $post && str_starts_with((string)($_SERVER['CONTENT_TYPE'] ?? ''), 'application/json')
  ? (json_decode((string)file_get_contents('php://input'), true) ?: []) : $_POST;
$cfg = st_config();
$ip = st_ip();

function need_user(): array {
  $u = st_user(st_uid());
  if (!$u) st_json(['ok' => false, 'error' => 'Please sign in first.', 'signin' => true], 401);
  return $u;
}
function free_left(): int {
  $c = st_config();
  if (!$c['free_try'] || st_uid() !== '') return 0;
  $dev = (string)($_COOKIE['spark_dev'] ?? '');
  $used = st_read(ST_DATA . '/free.json', []);
  if (isset($used['ip:' . hash('sha256', st_ip())]) || ($dev !== '' && isset($used['dev:' . hash('sha256', $dev)]))) return 0;
  return 1;
}

switch ($a) {
case 'me':
  $u = st_user(st_uid());
  $jobs = [];
  if ($u) {
    foreach (array_slice(array_reverse($u['jobs'] ?? []), 0, 60) as $id) {
      $j = st_job($id);
      if (!$j) continue;
      if ($j['status'] === 'running') $j = st_advance($id);
      $jobs[] = st_public_job($j);
    }
    foreach ($u['checkouts'] ?? [] as $c) if ($c['t'] > time() - 86400) st_settle_checkout($c['id'], $u['id']);   // a top-up whose return page was missed
    $u = st_user($u['id']);
  }
  st_json(['ok' => true, 'signedIn' => (bool)$u, 'email' => $u['email'] ?? '', 'credits' => (int)($u['credits'] ?? 0), 'jobs' => $jobs,
    'jobsMore' => $u ? count($u['jobs'] ?? []) > 60 : false,   // older creations: the page asks for them with jobs_older
    'chars' => $u ? st_char_list($u) : [], 'brand' => $u ? st_brand($u) : ['name' => '', 'colors' => []],
    'pass' => $u ? st_pass_public($u) : [], 'ref' => $u ? st_ref_public($u) : [], 'passes' => ST_PASSES,
    'catalog' => st_catalog(st_at_cost($u)) + ['kit' => st_kit_price($u), 'ad' => $u ? intdiv(st_ad_price($u, 10)[0], 10) : (int)st_model(ST_AD_TOOL, ST_AD_MODEL)['price'], 'advideo' => $u ? st_adv_price($u)[0] : st_price(st_model(ST_ADV_TOOL, ST_ADV_MODEL), ST_ADV_SECS)[0],
      'rocket' => (function () use ($u) { $p = fn($t, $m) => $u ? st_rk_price($u, $t, $m)[0] : st_rk_parts($t, $m)[0];   // Rocket Ads, per ad (rocket.php)
        $x = fn($t) => $u ? st_rk_price($u, $t, true, true)[0] : st_rk_parts($t, true, true)[0];   // the same ad in another platform size
        return ['ugc' => $p('ugc', false), 'vo' => $p('vo', false), 'music' => $p('vo', true) - $p('vo', false), 'ugc2' => $x('ugc'), 'vo2' => $x('vo')]; })()], 'freeLeft' => free_left(), 'open' => (bool)$cfg['open'], 'demo' => st_demo(),
    'payments' => st_stripe_mode(), 'human' => $cfg['turnstile_site'], 'mcp' => ST_SITE . '/mcp',
    'beta' => ['drama' => $u ? st_beta($u, 'drama') : false, 'advideo' => $u ? st_beta($u, 'advideo') : false],   // private builds this account may open
    'apps' => $u ? array_values(array_map(fn($k, $a) => ['id' => $k, 'name' => $a['name'], 'since' => $a['since'], 'last' => $a['last'] ?? ''], array_keys($u['apps'] ?? []), $u['apps'] ?? [])) : []]);

case 'send_code':
  if (!$post) st_json(['ok' => false], 405);
  $email = strtolower(trim((string)($in['email'] ?? '')));
  if (!filter_var($email, FILTER_VALIDATE_EMAIL) || strlen($email) > 120) st_json(['ok' => false, 'error' => 'Please check the email address.'], 422);
  // The human check first, so a failed check doesn't use up one of the person's tries.
  // Directory reviewers' test email skips it: no email is sent, and signing in still needs the fixed code.
  if (!st_reviewer($email) && !st_human_ok((string)($in['human'] ?? ''))) st_json(['ok' => false, 'error' => 'Please finish the "I am human" check, then tap again.', 'retry_human' => true], 422);
  if (!st_rate_ok('code-ip:' . $ip, 10) || !st_rate_ok('code:' . $email, 5)) st_json(['ok' => false, 'error' => 'We already sent you several codes. Please check your email (and spam folder) for the newest one, or wait 15 minutes.', 'have_code' => true], 429);
  if (!st_send_code($email)) st_json(['ok' => false, 'error' => 'We could not send the email. Please try again.'], 500);
  st_json(['ok' => true]);

case 'verify':
  if (!$post) st_json(['ok' => false], 405);
  $email = strtolower(trim((string)($in['email'] ?? '')));
  if (!st_rate_ok('verify-ip:' . $ip, 20)) st_json(['ok' => false, 'error' => 'Too many tries. Please wait 15 minutes.'], 429);
  if (!st_check_code($email, (string)($in['code'] ?? ''))) st_json(['ok' => false, 'error' => 'That code is not right, or it has run out. Ask for a new one.'], 422);
  $u = st_user_for_email($email, (string)($in['ad'] ?? ''), (string)($in['ref'] ?? ''));
  st_session_start();
  session_regenerate_id(true);
  $_SESSION['uid'] = $u['id'];
  st_remember_set($u['id']);
  st_json(['ok' => true, 'credits' => $u['credits'], 'gift' => $u['gift_skipped'] ? 0 : (int)$cfg['signup_credits'],
    'friend' => (!empty($u['ref_by']) && strtotime((string)$u['created']) > time() - 120) ? ST_REF_FRIEND : 0]);

case 'app_off':   // disconnect an AI app (Claude, ChatGPT...) from this account: its tokens stop working at once
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  $cid = (string)($in['id'] ?? '');
  st_locked('credits', function () use ($u, $cid) { $x = st_user($u['id']); unset($x['apps'][$cid]); st_save_user($x); });
  st_log('mcp app disconnected', ['uid' => $u['id']]);
  st_json(['ok' => true]);

case 'delete_account':   // the person deletes their own account (Joseph's safety list, 2026-12-23)
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  if (strtoupper(trim((string)($in['confirm'] ?? ''))) !== 'DELETE') st_json(['ok' => false, 'error' => 'Type DELETE to confirm.'], 422);
  foreach ($u['jobs'] ?? [] as $id) {
    $j = st_job($id);
    if (!$j || $j['uid'] !== $u['id']) continue;
    if (!empty($j['file'])) { st_pub_unlink((string)$j['file']); @unlink(ST_DATA . '/media/' . basename((string)$j['file'])); }
    if (($j['tool'] ?? '') === 'book') foreach (['-interior.pdf', '-cover.pdf', '-ebook.jpg', '.zip'] as $x) st_pub_unlink(basename($j['id']) . $x);
    $j['deleted'] = date('c'); $j['prompt'] = ''; unset($j['src'], $j['photo'], $j['endpic']);
    st_save_job($j);
  }
  foreach ($u['chars'] ?? [] as $c) { if (!empty($c['file'])) @unlink(ST_PUB . '/' . basename((string)$c['file'])); if (!empty($c['voice'])) @unlink(ST_PUB . '/' . basename((string)$c['voice'])); }
  st_locked('credits', function () use ($u) {
    $idx = st_email_index(); unset($idx[$u['email']]); st_write(ST_DATA . '/emails.json', $idx);
    $gone = st_read(ST_DATA . '/deleted-emails.json', []); $gone[hash('sha256', $u['email'])] = date('Y-m-d'); st_write(ST_DATA . '/deleted-emails.json', $gone);
    // Keep only what the payment records need (the credit history stays for tax and fraud checks); everything else goes.
    st_write(st_user_file($u['id']), ['id' => $u['id'], 'deleted' => date('c'), 'credits' => 0, 'credits_left' => (int)$u['credits'], 'jobs' => []]);
  });
  st_ledger(['id' => $u['id'], 'email' => $u['email'], 'credits' => 0], -(int)$u['credits'], 'account deleted by its owner', 'delete:' . $u['id']);
  st_log('account deleted', ['uid' => $u['id']]);
  st_session_start(); st_remember_clear(); $_SESSION = []; session_destroy();
  st_json(['ok' => true]);

case 'logout':
  st_session_start();
  st_remember_clear();
  $_SESSION = [];
  session_destroy();
  st_json(['ok' => true]);

case 'checkout':
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  $pack = ST_PACKS[(string)($in['pack'] ?? '')] ?? null;
  $mode = st_stripe_mode();
  if (!$pack) st_json(['ok' => false, 'error' => 'Pick a top-up.'], 422);
  if ($mode === '') st_json(['ok' => false, 'error' => 'Top-ups open soon.'], 503);
  if (!st_rate_ok('topup:' . $u['id'], 20)) st_json(['ok' => false, 'error' => 'Too many tries. Please wait a few minutes.'], 429);
  $key = array_search($pack, ST_PACKS, true);
  $p = ['mode' => 'payment', 'allow_promotion_codes' => 'true', 'success_url' => ST_SITE . '/paid.php?sid={CHECKOUT_SESSION_ID}', 'cancel_url' => ST_SITE . '/#pricing',   // promo code box (2026-12-24)
    'customer_email' => $u['email'], 'client_reference_id' => $u['id'], 'metadata' => ['uid' => $u['id'], 'pack' => $key, 'site' => 'spark-studio'],
    'line_items' => [[ 'quantity' => 1] + ($mode === 'live' ? ['price' => $pack['price']]
      : ['price_data' => ['currency' => 'usd', 'unit_amount' => $pack['cents'], 'product_data' => ['name' => 'Spark Studios ' . $pack['label'] . ' top-up (' . number_format($pack['credits']) . ' credits)', 'tax_code' => ST_TAX_CODE]]])]];
  $s = st_stripe('POST', '/v1/checkout/sessions', $p);
  if (empty($s['url'])) { st_log('checkout failed', ['error' => $s['error']['message'] ?? '?']); st_json(['ok' => false, 'error' => 'We could not open the payment page. Please try again.'], 502); }
  st_locked('credits', function () use ($u, $s) {
    $x = st_user($u['id']);
    $x['checkouts'] = array_slice(array_merge($x['checkouts'] ?? [], [['id' => $s['id'], 't' => time()]]), -20);
    st_save_user($x);
  });
  st_json(['ok' => true, 'url' => $s['url']]);

case 'pass_checkout':   // Studio Pass (pass.php)
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  if (!st_rate_ok('topup:' . $u['id'], 20)) st_json(['ok' => false, 'error' => 'Too many tries. Please wait a few minutes.'], 429);
  $r = st_pass_checkout($u, (string)($in['plan'] ?? ''));
  if (empty($r['url'])) st_json(['ok' => false, 'error' => $r['error']], $r['code']);
  st_json(['ok' => true, 'url' => $r['url']]);

case 'pass_manage':
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  if (!st_rate_ok('portal:' . $u['id'], 20)) st_json(['ok' => false, 'error' => 'Too many tries. Please wait a few minutes.'], 429);
  $r = st_pass_portal($u);
  if (empty($r['url'])) st_json(['ok' => false, 'error' => $r['error']], $r['code']);
  st_json(['ok' => true, 'url' => $r['url']]);

case 'ask':   // the "Ask Spark" helper chat: how-to and price questions only; never spends the person's credits
  if (!$post) st_json(['ok' => false], 405);
  require_once __DIR__ . '/assist.php';
  if (!st_rate_ok('ask-ip:' . $ip, 25) || !st_rate_ok('ask-day-ip:' . $ip, 150, 86400))
    st_json(['ok' => false, 'error' => 'You have asked a lot of questions in a short time. Please wait a few minutes, or open the Help Center.'], 429);
  if (!st_rate_ok('ask-site', ST_ASSIST_DAILY, 86400))
    st_json(['ok' => false, 'error' => 'The helper is resting for today. The Help Center has step-by-step guides.'], 429);
  [$ok, $ans] = st_assist_answer((string)($in['q'] ?? ''), is_array($in['history'] ?? null) ? $in['history'] : [], st_user(st_uid()));
  st_json(['ok' => $ok, 'answer' => $ans, 'error' => $ok ? '' : $ans]);

case 'write':         // "✨ Let AI help me write it" on every tool's writing box: free, short, signed-in only
case 'write_about':   // (older name, Ad Pack)
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  if (!st_rate_ok('write-u:' . $u['id'], 30) || !st_rate_ok('write-site', 3000, 86400)) st_json(['ok' => false, 'error' => 'Please wait a few minutes and try again.'], 429);
  $kind = $a === 'write_about' ? 'about' : (string)($in['kind'] ?? '');
  $text = trim(mb_substr((string)($in['text'] ?? $in['about'] ?? ''), 0, 1500));
  $name = trim(mb_substr((string)($in['name'] ?? ''), 0, 120));
  $extra = trim(mb_substr((string)($in['extra'] ?? ''), 0, 800));
  $facts = ' Never invent prices, discounts, ratings, reviews, awards, health or safety claims, phone numbers, addresses or other facts about a real business or person.';
  $plain = ' Plain words, no emoji, no hashtags, no quotation marks, no markdown. Reply with the text only.';
  $kinds = [
    'about' => ['You write one or two short, warm sentences describing a product for its ads: what it is and who it is for. At most 200 characters. Use only what the person gave; if their notes are given, keep their facts and improve the wording.' . $facts, 240, true],
    'image' => ['You turn a person\'s idea into a clear picture description for an AI image maker: subject, setting, light, mood and style, in one or two sentences, at most 300 characters. Keep their idea; add helpful visual detail. If they gave nothing, suggest one appealing everyday idea.', 400, false],
    'video' => ['You turn a person\'s idea into a short video description for an AI video maker: who or what is in it, what happens, slow and natural movement, the camera and the mood, in one or two sentences, at most 300 characters. Keep their idea. If they gave nothing, suggest one appealing everyday scene.', 400, false],
    'edit'  => ['You turn a person\'s wish into one short, clear instruction for changing a photo, starting with a verb, at most 150 characters. Keep their idea; if they gave nothing, suggest a simple popular change such as a new background.', 200, false],
    'speech'=> ['You write words for a person to say out loud in a short video or voiceover: friendly, natural and easy to say, 2 to 4 short sentences, at most 450 characters. Keep their topic and facts and improve the wording.' . $facts, 600, true],
    'music' => ['You describe a song or music for an AI music maker: mood, style, tempo and instruments in one sentence, at most 200 characters. Keep their idea; say instrumental unless they asked for singing.', 240, false],
    'song'  => ['You are a songwriter. Write an original song about the person\'s subject, for an AI music maker that sings the words. First line: Style: then the genre, mood, voice, tempo and instruments in one short line (use their style if they gave one; otherwise pick one that suits the subject). Then a blank line, then the lyrics, with each section label in square brackets on its own line: [Verse], [Chorus], [Bridge], [Outro]. Simple, warm, singable rhyming lines, family friendly, and a catchy chorus that repeats. Fit the song length: 30 seconds = one short verse and one chorus, about 8 lines; 60 seconds = a verse, the chorus, a second short verse and the chorus, about 16 lines; 120 seconds = two verses, the chorus after each, a bridge and a last chorus, about 28 lines. Keep every name and detail they gave, spelled exactly. Never copy or imitate the lyrics of an existing song, and never name a real singer or band. If they gave no subject, write a cheerful song about a sunny day with friends.', 1450, false],
    'sfx'   => ['You describe one sound effect for an AI sound maker in one short sentence, at most 120 characters.', 160, false],
    'book'  => ['You write what a book is about for an AI book maker, in 2 or 3 sentences, at most 600 characters: the main idea, who or what is in it, the setting and the feeling. Keep everything the person gave and fill in gentle helpful detail.', 800, false],
    'adstyle'=> ['You write a short direction for a set of short social media video ads, in 2 or 3 sentences, at most 380 characters: the tone and feel, who the ads speak to, what to highlight, and the kind of scenes. Keep everything the person wrote and improve the wording. If they wrote nothing, suggest a direction that suits the product. Do not write the ads themselves.' . $facts, 420, false],
    'slogan'=> ['You write one short slogan for a business card and letterhead: 3 to 8 words, warm and professional, at most 60 characters, no period at the end, and do not repeat the business name. Use the details given; keep their slogan idea if they wrote one.' . $facts, 120, true],
    'blurb' => ['You write back cover words for a book: 2 short paragraphs of 2 or 3 sentences each, at most 700 characters in all, warm and inviting, that make a reader want to open it. Use only the title, the idea and the notes given; no reviews, awards or claims about the author.', 1200, true],
  ];
  if (!isset($kinds[$kind])) st_json(['ok' => false, 'error' => 'Bad request.'], 400);
  [$rules, $max, $needsSomething] = $kinds[$kind];
  if ($needsSomething && $text === '' && $name === '') st_json(['ok' => false, 'error' => $kind === 'about' ? 'Type the product name first.' : ($kind === 'slogan' ? 'Type the business name first.' : 'Type a few words first, and we will improve them.')], 422);
  if ($kind === 'about' && $name === '') st_json(['ok' => false, 'error' => 'Type the product name first.'], 422);
  if (st_demo()) st_json(['ok' => true, 'text' => trim(($name !== '' ? "$name: " : '') . ($text !== '' ? $text : 'a cozy, bright scene') . ', written more clearly.')]);
  $prompt = ($name !== '' ? ($kind === 'about' ? 'Product name: ' : 'Title: ') . $name . "\n" : '') . ($extra !== '' ? "Details: $extra\n" : '') . 'What they wrote: ' . ($text !== '' ? $text : '(nothing yet)');
  $r = st_fal('POST', 'https://fal.run/fal-ai/any-llm', ['model' => 'google/gemini-2.5-flash', 'system_prompt' => $rules . $plain, 'prompt' => $prompt]);
  $t = trim(preg_replace(['/["\x{201C}\x{201D}#*]/u', '/^(here is|here\'s)[^:\n]*:\s*/i'], '', (string)($r['body']['output'] ?? '')));
  if ($r['code'] !== 200 || $t === '') st_json(['ok' => false, 'error' => 'Sorry, that did not work. Please try again.'], 502);
  if (mb_strlen($t) > $max) { $t = mb_substr($t, 0, $max); if (preg_match('/^(.*[.!?])\s/su', $t, $mm) && mb_strlen($mm[1]) > $max / 2) $t = $mm[1]; }   // cut at a sentence end
  st_json(['ok' => true, 'text' => $t]);

case 'create':
case 'free':
  if (!$post) st_json(['ok' => false], 405);
  $free = $a === 'free';
  if (!$cfg['open']) st_json(['ok' => false, 'error' => 'The studio is closed for a short break. Please try again soon.'], 503);
  if ($free) {
    if (!free_left()) st_json(['ok' => false, 'error' => 'Your free try is used. Sign in to keep going; new accounts get free credits.', 'signin' => true], 403);
    if (!st_human_ok((string)($in['human'] ?? ''))) st_json(['ok' => false, 'error' => 'Please finish the "I am human" check.'], 422);
    $u = ['id' => 'guest', 'email' => ''];
    $tool = ST_FREE_TOOL; $mid = ST_FREE_MODEL;
  } else {
    $u = need_user();
    $tool = (string)($in['tool'] ?? ''); $mid = (string)($in['model'] ?? '');
    if (!isset(ST_TOOLS[$tool]) || !empty(ST_TOOLS[$tool]['hidden'])) st_json(['ok' => false, 'error' => isset(ST_SOON[$tool]) ? 'This one is coming soon.' : 'Pick a tool.'], 422);
    $mid = st_live_model($tool, $mid);
  }
  $m = st_model($tool, $mid);
  $secs = st_secs($m, (int)($in['secs'] ?? 5));
  [$price, $cost] = st_price($m, $secs);
  // "Continue this scene": the clip this one follows (one of the person's own finished videos).
  $after = '';
  if (!$free && ($aid = (string)($in['after'] ?? '')) !== '') {
    $prev = st_job($aid);
    if ($prev && $prev['uid'] === $u['id'] && $prev['kind'] === 'video' && $prev['status'] === 'done') $after = $aid;
  }
  $prompt = trim(preg_replace('/\s+/', ' ', (string)($in['prompt'] ?? '')));
  // Storyboard: 2-3 shots in one clip (Kling 3 only). Each shot 2-10 s, 15 s in all at most; priced at the next length up.
  $shots = [];
  if (!$free && $m['in'] === 'kling3' && ($raw = json_decode((string)($in['shots'] ?? ''), true)) && is_array($raw)) {
    foreach (array_slice($raw, 0, 3) as $x) {
      $p = trim(preg_replace('/\s+/', ' ', (string)($x['p'] ?? '')));
      if ($p !== '') $shots[] = ['p' => mb_substr($p, 0, 400), 's' => max(2, min(10, (int)($x['s'] ?? 5)))];
    }
    if (count($shots) < 2) st_json(['ok' => false, 'error' => 'A storyboard needs at least 2 shots. Describe each one.'], 422);
    $total = array_sum(array_column($shots, 's'));
    if ($total > 15) st_json(['ok' => false, 'error' => 'A storyboard can be 15 seconds at most. Shorten a shot.'], 422);
    $secs = $total <= 5 ? 5 : ($total <= 10 ? 10 : 15);
    [$price, $cost] = st_price($m, $secs);
    $secs = $total;
    $prompt = implode(' → ', array_column($shots, 'p'));
  }
  // Characters: up to 3 of the person's saved people (models marked 'chars').
  $chars = [];
  if (!$free && !empty($m['chars']) && ($ids = array_filter(explode(',', (string)($in['chars'] ?? ''))))) {
    $mine = array_column($u['chars'] ?? [], null, 'id');
    foreach (array_slice(array_unique($ids), 0, st_max_chars($m)) as $cid) if (isset($mine[$cid]) && is_file(ST_PUB . '/' . $mine[$cid]['file']))
      $chars[] = st_char_ref($mine[$cid]);
  }
  if (!$free && !empty(ST_TOOLS[$tool]['noprompt'])) $prompt = ST_TOOLS[$tool]['noprompt'];
  if (mb_strlen($prompt) < 3) st_json(['ok' => false, 'error' => 'Please describe what you want.'], 422);
  if (!empty($m['maxlens'][$secs]) && mb_strlen($prompt) > $m['maxlens'][$secs]) st_json(['ok' => false, 'error' => "For $secs seconds, please keep the words under {$m['maxlens'][$secs]} characters, or pick a longer length."], 422);
  if (($m['in'] ?? '') === 'avatar' && mb_strlen($prompt) < 40) st_json(['ok' => false, 'error' => 'Please type at least one full sentence (40 characters or more) for them to say.'], 422);
  if (!empty($m['maxlen']) && mb_strlen($prompt) > $m['maxlen']) st_json(['ok' => false, 'error' => 'Please keep a voiceover under ' . number_format($m['maxlen']) . ' characters (about a minute). Create longer ones in parts.'], 422);
  [$voice, $voiceUrl] = st_pick_voice($u ?: [], (string)($in['voice'] ?? ''));
  $speed = isset(ST_SPEEDS[$in['speed'] ?? '']) ? (string)$in['speed'] : 'normal';
  if (mb_strlen($prompt) > 1500) st_json(['ok' => false, 'error' => 'Please keep it under 1,500 characters.'], 422);
  $style = isset(ST_STYLES[$in['style'] ?? '']) ? (string)$in['style'] : 'none';
  $shape = isset(ST_SHAPES[$in['shape'] ?? '']) ? (string)$in['shape'] : 'square';
  $photo = '';
  if (!$free && ($f = $_FILES['photo'] ?? null) && $f['error'] === UPLOAD_ERR_OK) {
    if ($f['size'] > 8 * 1024 * 1024) st_json(['ok' => false, 'error' => 'That photo is too big. Please use one under 8 MB.'], 422);
    $info = @getimagesize($f['tmp_name']);
    if (!$info || !in_array($info[2], [IMAGETYPE_JPEG, IMAGETYPE_PNG, IMAGETYPE_WEBP], true)) st_json(['ok' => false, 'error' => 'Please add a JPG, PNG or WebP photo.'], 422);
    $photo = 'data:' . $info['mime'] . ';base64,' . base64_encode((string)file_get_contents($f['tmp_name']));
  }
  // An end picture: the clip finishes on it. It needs a starting picture too (a photo, or the characters' opening picture).
  $endpic = '';
  if (!$free && ($f = $_FILES['endphoto'] ?? null) && $f['error'] === UPLOAD_ERR_OK) {
    if (empty($m['endpic'])) st_json(['ok' => false, 'error' => 'This video model can\'t use an end picture. Pick Kling 3 or Seedance (budget).'], 422);
    if ($f['size'] > 8 * 1024 * 1024) st_json(['ok' => false, 'error' => 'The end picture is too big. Please use one under 8 MB.'], 422);
    $info = @getimagesize($f['tmp_name']);
    if (!$info || !in_array($info[2], [IMAGETYPE_JPEG, IMAGETYPE_PNG, IMAGETYPE_WEBP], true)) st_json(['ok' => false, 'error' => 'Please use a JPG, PNG or WebP end picture.'], 422);
    if ($photo === '' && !($chars && ($m['in'] ?? '') === 'kling3')) st_json(['ok' => false, 'error' => 'Add a starting photo too: the video goes from the start picture to the end picture.'], 422);
    $endpic = 'data:' . $info['mime'] . ';base64,' . base64_encode((string)file_get_contents($f['tmp_name']));
  }
  // Extend a talking clip from the video itself (keeps voices and movement): its last seconds go in, not its last frame.
  $extUrl = '';
  if ($after !== '' && !empty($m['ext']) && !empty($in['extend'])) {
    $x = st_ext_make(st_job($after));
    if (is_string($x)) st_json(['ok' => false, 'error' => $x], 422);
    [$extUrl, $tail] = $x;
    [$price, $cost] = st_ext_price($m, $tail, (int)$secs, st_at_cost($u));
    $photo = '';   // the video carries the scene; its last frame isn't needed
  }
  // Seedance 2.5 builds the scene from pictures: with no photo, character or clip to continue, the AI service refuses it (service test 2026-12-22).
  if (($m['in'] ?? '') === 'seedref' && !$chars && $photo === '' && $extUrl === '')
    st_json(['ok' => false, 'error' => 'Talking scenes need at least one picture: add a photo or pick one of your saved characters. Or choose another video model.'], 422);
  if ($chars && $photo === '' && ST_TOOLS[$tool]['kind'] === 'video' && empty($m['noframe'])) { $price += ST_FRAME_PRICE; $cost += ST_FRAME_COST; }
  // Picture check: a talking clip's opening picture is made first and waits for the person's OK.
  $check = !$free && !empty($in['check']) && !empty($m['check']) && $chars && $photo === '' && $extUrl === '';
  if ($check) { $price += ST_CHECK_PRICE; $cost += ST_CHECK_COST; }   // the opening picture with the characters
  if (!$free && st_at_cost($u)) $price = max(1, $cost);   // the owner's own account pays only what the AI service charges
  if ($photo !== '' && ($m['in'] ?? '') === 'avatar') $photo = st_small_photo($photo);   // talking avatars refuse big inline photos
  if (ST_TOOLS[$tool]['photo'] === 'required' && $photo === '') st_json(['ok' => false, 'error' => 'Please add the photo to change.'], 422);
  // Content check (2026-12-22): uploaded photos need the person's OK, then words and photos are checked before charging.
  if ((!empty($_FILES['photo']['size']) || !empty($_FILES['endphoto']['size'])) && empty($in['consent'])) st_json(['ok' => false, 'error' => 'Please confirm you own this photo and anyone in it agreed to its use (the box that appears when you add it).'], 422);
  if (($bad = st_safety($u, $prompt, $extUrl === '' ? [$photo, $endpic] : [], $free ? 'free' : $tool, !empty($in['consent']) || !empty($chars))) !== null) st_json(['ok' => false, 'error' => $bad, 'blocked' => true], 422);
  // Safety limits (plan: anti-abuse): per person, per network address, and money sent to the AI service per day.
  if (!st_rate_ok('create:' . $u['id'] . ':' . $ip, 30, 600)) st_json(['ok' => false, 'error' => 'That is a lot at once. Please wait a few minutes.'], 429);
  if (!st_demo() && !st_at_cost($u) && st_spent_today() + $cost > (int)$cfg['daily_spend_cap_cents']) {
    st_log('daily cap reached', ['spent' => st_spent_today()]);
    st_json(['ok' => false, 'error' => 'The studio is very busy today. Please try again tomorrow.'], 503);
  }
  if ($free) {
    $ok = st_locked('free', function () use ($cfg, $ip) {
      $used = st_read(ST_DATA . '/free.json', []);
      $today = date('Y-m-d');
      $n = count(array_filter($used, fn($d) => $d === $today));
      if ($n >= (int)$cfg['free_try_daily_cap']) return false;
      $used['ip:' . hash('sha256', $ip)] = $today;
      $dev = (string)($_COOKIE['spark_dev'] ?? '');
      if ($dev !== '') $used['dev:' . hash('sha256', $dev)] = $today;
      $used = array_filter($used, fn($d) => $d >= date('Y-m-d', time() - 90 * 86400));
      st_write(ST_DATA . '/free.json', $used);
      return true;
    });
    if (!$ok) st_json(['ok' => false, 'error' => 'Today\'s free tries are all used. Sign in to create; new accounts get free credits.', 'signin' => true], 403);
  }
  $j = ['id' => st_id(12), 'uid' => $u['id'], 'tool' => $tool, 'model' => $mid, 'kind' => ST_TOOLS[$tool]['kind'], 'prompt' => $prompt,
    'style' => $style, 'shape' => $shape, 'photo' => $photo, 'cost' => $free ? 0 : $price, 'wholesale' => $cost, 'secs' => $secs, 'after' => $after, 'shots' => $shots, 'chars' => $chars, 'endpic' => $endpic, 'ext_url' => $extUrl, 'check' => $check,
    'voice' => $voice, 'voice_url' => $voiceUrl, 'speed' => $speed, 'status' => 'new', 'demo' => st_demo(), 'created' => date('c'), 'ip' => $ip, 'free' => $free];
  if (!$free) {
    $paid = st_credit($u['id'], -$j['cost'], $tool . ' with ' . $m['name'] . ($secs ? " ({$secs}s)" : ''), 'job:' . $j['id']);
    if (!$paid) st_json(['ok' => false, 'error' => st_need_msg((int)$j['cost']), 'topup' => true], 402);
  }
  $j = st_submit($j);
  if (($m['in'] ?? '') !== 'avatar' || $j['status'] !== 'running') unset($j['photo']);
  if (($j['stage'] ?? '') !== 'frame') unset($j['endpic']);   // kept only until the video step starts after the opening picture   // the photo is not kept after it is sent (a talking avatar keeps it until its video step starts)
  if ($j['status'] === 'failed' && !$free) { st_credit($u['id'], $j['cost'], 'refund: ' . $tool . ' not accepted', 'refund:' . $j['id']); $j['refunded'] = true; }
  st_save_job($j);
  if ($free) { st_session_start(); $_SESSION['free_job'] = $j['id']; }
  else st_locked('credits', function () use ($u, $j) { $x = st_user($u['id']); $x['jobs'][] = $j['id']; $x['jobs'] = array_slice($x['jobs'], -1000); st_save_user($x); });
  st_log('job started', ['job' => $j['id'], 'tool' => $tool, 'model' => $mid, 'free' => $free, 'status' => $j['status']]);
  if ($j['status'] === 'failed') st_json(['ok' => false, 'error' => 'The AI service did not take it. Your credits are back. Please try again.'], 502);
  st_json(['ok' => true, 'job' => st_public_job($j), 'credits' => $free ? 0 : st_user($u['id'])['credits']]);

case 'char_add':
  // Save a person as a character: from one of the person's finished pictures ('job') or an uploaded photo.
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  $name = trim(preg_replace('/[^\p{L}\p{N} \'-]/u', '', (string)($in['name'] ?? '')));
  $kind = st_vault_kind((string)($in['kind'] ?? ''));
  if ($name === '' || mb_strlen($name) > 30) st_json(['ok' => false, 'error' => ['prop' => 'Give it a short name, like Grandma\'s house or the school bus.', 'product' => 'Give the product a short name, like Lavender candle or Blue sneaker.', 'logo' => 'Give the logo a short name, like Shop logo.'][$kind] ?? 'Give the character a short name, like Mia or Grandpa.'], 422);
  if (($jid = (string)($in['job'] ?? '')) !== '') {
    $j = st_job($jid);
    if (!$j || $j['uid'] !== $u['id'] || $j['kind'] !== 'image' || $j['status'] !== 'done' || !empty($j['deleted'])) st_json(['ok' => false, 'error' => 'Not found.'], 404);
    $f = basename((string)$j['file']); st_has($f); $src = is_file(ST_PUB . "/$f") ? ST_PUB . "/$f" : ST_DATA . "/media/$f";
    $ext = pathinfo($f, PATHINFO_EXTENSION);
  } elseif (($f = $_FILES['photo'] ?? null) && $f['error'] === UPLOAD_ERR_OK) {
    if ($f['size'] > 8 * 1024 * 1024) st_json(['ok' => false, 'error' => 'That photo is too big. Please use one under 8 MB.'], 422);
    $info = @getimagesize($f['tmp_name']);
    if (!$info || !in_array($info[2], [IMAGETYPE_JPEG, IMAGETYPE_PNG, IMAGETYPE_WEBP], true)) st_json(['ok' => false, 'error' => 'Please add a JPG, PNG or WebP photo.'], 422);
    if ($info[0] < 300 || $info[1] < 300) st_json(['ok' => false, 'error' => 'Please use a bigger photo (at least 300 by 300).'], 422);
    $src = $f['tmp_name']; $ext = [IMAGETYPE_JPEG => 'jpg', IMAGETYPE_PNG => 'png', IMAGETYPE_WEBP => 'webp'][$info[2]];
    if (empty($in['consent'])) st_json(['ok' => false, 'error' => 'Please confirm you own this photo and anyone in it agreed to its use (the box that appears when you add it).'], 422);
    if (($bad = st_safety($u, $name, ['data:' . $info['mime'] . ';base64,' . base64_encode((string)file_get_contents($src))], 'character')) !== null) st_json(['ok' => false, 'error' => $bad, 'blocked' => true], 422);
  } else st_json(['ok' => false, 'error' => 'Pick a picture.'], 422);
  st_json(st_char_add($u['id'], $name, $src, $ext, $kind));

case 'char_voice':
  // Give a saved character a voice: an uploaded recording or one of the person's own voiceovers, cut to the first
  // 6 seconds of speech. Seedance then always speaks for them in it. 'remove' takes the voice off (the file is kept).
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user(); $cid = (string)($in['id'] ?? '');
  $c = null; foreach ($u['chars'] ?? [] as $x) if ($x['id'] === $cid) $c = $x;
  if (!$c || st_vault_kind((string)($c['kind'] ?? '')) !== 'char') st_json(['ok' => false, 'error' => 'Not found.'], 404);
  $speaker = mb_substr(trim(preg_replace('/[^\p{L}\p{N} \'-]/u', '', (string)($in['speaker'] ?? ''))), 0, 30);
  $file = '';
  if (empty($in['remove'])) {
    if (($jid = (string)($in['job'] ?? '')) !== '') {
      $j = st_job($jid);
      if (!$j || $j['uid'] !== $u['id'] || $j['kind'] !== 'audio' || $j['status'] !== 'done' || !empty($j['deleted'])) st_json(['ok' => false, 'error' => 'Not found.'], 404);
      st_has((string)$j['file']); $src = ST_PUB . '/' . basename((string)$j['file']);
    } elseif (($f = $_FILES['voice'] ?? null) && $f['error'] === UPLOAD_ERR_OK) {
      if (empty($in['consent'])) st_json(['ok' => false, 'error' => 'Please confirm this is your voice, or that the speaker agreed to have their voice copied.'], 422);
      if ($f['size'] > 15 * 1024 * 1024) st_json(['ok' => false, 'error' => 'That recording is too big. Please use one under 15 MB.'], 422);
      $src = $f['tmp_name'];
    } else st_json(['ok' => false, 'error' => 'Pick a recording.'], 422);
    if (!is_file($src) || !st_ep_probe($src)['audio']) st_json(['ok' => false, 'error' => 'That file has no sound we can use. Please try an MP3, M4A or WAV recording.'], 422);
    $file = 'v_' . bin2hex(random_bytes(8)) . '.mp3';
    $trim = 'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.15,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.25,areverse';
    try {
      st_ep_sh(escapeshellarg(st_ffmpeg()) . ' -y -v error -i ' . escapeshellarg($src) . " -vn -af $trim -t 6 -ac 1 -ar 44100 -b:a 128k " . escapeshellarg(ST_PUB . "/$file"));
    } catch (Throwable $e) { st_json(['ok' => false, 'error' => 'Could not read that recording. Please try an MP3, M4A or WAV.'], 422); }
    if (st_ep_probe(ST_PUB . "/$file")['dur'] < 2) { @unlink(ST_PUB . "/$file"); st_json(['ok' => false, 'error' => 'Please use a recording with at least 2 seconds of talking (3 to 6 is best).'], 422); }
  }
  $list = st_locked('credits', function () use ($u, $cid, $file, $speaker) {
    $x = st_user($u['id']);
    foreach ($x['chars'] as &$c) if ($c['id'] === $cid) {
      if (!empty($c['voice'])) $c['voice_prev'][] = $c['voice'];   // the old recording stays on file
      if ($file === '') unset($c['voice'], $c['speaker']); else { $c['voice'] = $file; if ($speaker !== '') $c['speaker'] = $speaker; else unset($c['speaker']); }
    }
    unset($c);
    st_save_user($x);
    return st_char_list($x);
  });
  st_log('character voice', ['uid' => $u['id'], 'char' => $cid, 'file' => $file]);
  st_json(['ok' => true, 'chars' => $list]);

case 'brand_set':
  // Brand Vault: the business name and up to 4 brand colors.
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  $name = mb_substr(trim(preg_replace('/[\x00-\x1f<>]/u', '', (string)($in['name'] ?? ''))), 0, 60);
  $cols = array_slice(array_values(array_unique(array_filter(array_map(fn($c) => strtolower(trim((string)$c)), explode(',', (string)($in['colors'] ?? ''))), fn($c) => preg_match('/^#[0-9a-f]{6}$/', $c)))), 0, 4);
  $b = st_locked('credits', function () use ($u, $name, $cols) { $x = st_user($u['id']); $x['brand'] = ['name' => $name, 'colors' => $cols]; st_save_user($x); return st_brand($x); });
  st_json(['ok' => true, 'brand' => $b]);

case 'char_del':
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user(); $cid = (string)($in['id'] ?? '');
  $list = st_locked('credits', function () use ($u, $cid) {
    $x = st_user($u['id']);
    foreach ($x['chars'] ?? [] as $c) if ($c['id'] === $cid) @unlink(ST_PUB . '/' . basename($c['file']));
    $x['chars'] = array_values(array_filter($x['chars'] ?? [], fn($c) => $c['id'] !== $cid));
    st_save_user($x);
    return st_char_list($x);
  });
  st_json(['ok' => true, 'chars' => $list]);

case 'manage':
  // Archive (hide from the main list), bring back, or delete creations for good (files removed; the ledger keeps the charges).
  // One id, or 'ids' for many at once (Select all).
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  $do = (string)($in['do'] ?? '');
  if (!in_array($do, ['archive', 'unarchive', 'delete'], true)) st_json(['ok' => false, 'error' => 'Unknown.'], 422);
  $ids = is_array($in['ids'] ?? null) ? array_slice(array_map('strval', $in['ids']), 0, 200) : [(string)($in['id'] ?? '')];
  $done = []; $busy = 0;
  foreach (array_unique($ids) as $id) {
    $j = st_job($id);
    if (!$j || $j['uid'] !== $u['id'] || !empty($j['deleted'])) continue;
    if ($j['status'] === 'running' || $j['status'] === 'review') { $busy++; continue; }
    if ($do === 'delete') {
      if (!empty($j['file'])) { st_pub_unlink((string)$j['file']); @unlink(ST_DATA . '/media/' . basename((string)$j['file'])); }
      if (($j['tool'] ?? '') === 'book') foreach (['-interior.pdf', '-cover.pdf', '-ebook.jpg', '.zip'] as $x) st_pub_unlink(basename($j['id']) . $x);
      $j['deleted'] = date('c'); unset($j['src']);
    } else $j['archived'] = $do === 'archive';
    st_save_job($j); $done[] = $id;
  }
  if ($do === 'delete' && $done) {
    st_locked('credits', function () use ($u, $done) { $x = st_user($u['id']); $x['jobs'] = array_values(array_diff($x['jobs'] ?? [], $done)); st_save_user($x); });
    st_log('jobs deleted', ['count' => count($done)]);
  }
  if (!$done) st_json(['ok' => false, 'error' => $busy ? 'Please wait until it is finished.' : 'Not found.'], $busy ? 409 : 404);
  st_json(['ok' => true, 'done' => $done, 'busy' => $busy]);

case 'join':
  // Joins a longer scene into one video: the clip given, plus every clip before it ("Continue this scene" links).
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  if (!$cfg['open']) st_json(['ok' => false, 'error' => 'The studio is closed for a short break. Please try again soon.'], 503);
  $chain = []; $id = (string)($in['id'] ?? '');
  while ($id !== '' && count($chain) < 12) {
    $c = st_job($id);
    if (!$c || !empty($c['deleted']) || $c['uid'] !== $u['id'] || $c['kind'] !== 'video' || $c['status'] !== 'done' || isset($chain[$id])) break;
    $chain[$id] = $c; $id = (string)($c['after'] ?? '');
  }
  $chain = array_reverse($chain, true);
  if (count($chain) < 2) st_json(['ok' => false, 'error' => 'Create at least two clips with "Continue this scene" first.'], 422);
  if (!st_rate_ok('create:' . $u['id'] . ':' . $ip, 30, 600)) st_json(['ok' => false, 'error' => 'That is a lot at once. Please wait a few minutes.'], 429);
  $m = st_model('join', 'merge');
  $urls = array_map(fn($c) => (string)($c['src'] ?? '') !== '' ? $c['src'] : ST_SITE . '/media.php?id=' . $c['id'], array_values($chain));
  $secs = array_sum(array_map(fn($c) => (int)($c['secs'] ?? 5), $chain));
  $j = ['id' => st_id(12), 'uid' => $u['id'], 'tool' => 'join', 'model' => 'merge', 'kind' => 'video',
    'prompt' => 'Full scene: ' . count($chain) . ' clips joined', 'style' => 'none', 'shape' => 'wide', 'photo' => '', 'urls' => $urls,
    'parts' => array_keys($chain), 'cost' => (int)$m['price'], 'wholesale' => (int)$m['cost'], 'secs' => $secs, 'after' => '',
    'status' => 'new', 'demo' => st_demo(), 'created' => date('c'), 'ip' => $ip, 'free' => false];
  if (!st_credit($u['id'], -$j['cost'], 'join a scene (' . count($chain) . ' clips)', 'job:' . $j['id']))
    st_json(['ok' => false, 'error' => st_need_msg((int)$j['cost']), 'topup' => true], 402);
  $j = st_submit($j);
  if ($j['status'] === 'failed') { st_credit($u['id'], $j['cost'], 'refund: join not accepted', 'refund:' . $j['id']); $j['refunded'] = true; }
  st_save_job($j);
  st_locked('credits', function () use ($u, $j) { $x = st_user($u['id']); $x['jobs'][] = $j['id']; $x['jobs'] = array_slice($x['jobs'], -1000); st_save_user($x); });
  st_log('job started', ['job' => $j['id'], 'tool' => 'join', 'clips' => count($chain), 'status' => $j['status']]);
  if ($j['status'] === 'failed') st_json(['ok' => false, 'error' => 'The joiner did not take it. Your credits are back. Please try again.'], 502);
  st_json(['ok' => true, 'job' => st_public_job($j), 'credits' => st_user($u['id'])['credits']]);

case 'vfix':
  // A fix for one finished video: 'sharpen' (upscale to 1080p) or 'voice' (new words, mouths synced to them).
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  if (!$cfg['open']) st_json(['ok' => false, 'error' => 'The studio is closed for a short break. Please try again soon.'], 503);
  $do = (string)($in['do'] ?? '');
  if (!isset(ST_VFIX[$do])) st_json(['ok' => false, 'error' => 'Unknown fix.'], 422);
  $c = st_job((string)($in['id'] ?? ''));
  if (!$c || !empty($c['deleted']) || $c['uid'] !== $u['id'] || $c['kind'] !== 'video' || $c['status'] !== 'done') st_json(['ok' => false, 'error' => 'Not found.'], 404);
  if (($c['tool'] ?? '') === 'upload') st_json(['ok' => false, 'error' => 'Fixes work on videos created here. Your own uploads can go straight into the Episode builder.'], 422);
  $secs = max(1, min(60, (int)($c['secs'] ?? 5)));
  $prompt = 'Sharpened: ' . mb_substr((string)$c['prompt'], 0, 300);
  $voice = 'evie'; $voiceUrl = ''; $speed = 'normal';
  if ($do === 'tall' || $do === 'tallcrop') {
    $prompt = 'Tall version: ' . mb_substr((string)$c['prompt'], 0, 300);
    if (($c['shape'] ?? '') === 'tall') st_json(['ok' => false, 'error' => 'This video is already tall.'], 422);
    if ($do === 'tallcrop' && is_file($src = ST_PUB . '/' . basename((string)($c['file'] ?? ''))) && !st_ep_probe($src)['audio'])
      st_json(['ok' => false, 'error' => 'The smart crop follows whoever is talking, so it needs a video with sound. Please pick AI fill.'], 422);
  }
  if ($do === 'voicek' && $secs > 10) st_json(['ok' => false, 'error' => 'The budget lip-sync works on videos up to 10 seconds. Please pick Best quality.'], 422);
  if ($do === 'voice' || $do === 'voicek') {
    $prompt = trim(preg_replace('/\s+/', ' ', (string)($in['prompt'] ?? '')));
    $max = $secs * 16;
    if (mb_strlen($prompt) < 10) st_json(['ok' => false, 'error' => 'Please type what they should say (a full sentence).'], 422);
    if (($bad = st_safety($u, $prompt, [], 'vfix')) !== null) st_json(['ok' => false, 'error' => $bad, 'blocked' => true], 422);
    if (mb_strlen($prompt) > $max) st_json(['ok' => false, 'error' => "This video is $secs seconds, so please keep the words under $max characters."], 422);
    [$voice, $voiceUrl] = st_pick_voice($u, (string)($in['voice'] ?? ''));
    $speed = isset(ST_SPEEDS[$in['speed'] ?? '']) ? (string)$in['speed'] : 'normal';
  }
  if (!st_rate_ok('create:' . $u['id'] . ':' . $ip, 30, 600)) st_json(['ok' => false, 'error' => 'That is a lot at once. Please wait a few minutes.'], 429);
  [$price, $cost] = st_vfix_price($do, $secs, st_at_cost($u));
  $j = ['id' => st_id(12), 'uid' => $u['id'], 'tool' => 'vfix', 'model' => $do, 'kind' => 'video', 'prompt' => $prompt,
    'style' => 'none', 'shape' => in_array($do, ['tall', 'tallcrop'], true) ? 'tall' : (string)($c['shape'] ?? 'wide'), 'photo' => '', 'voice' => $voice, 'voice_url' => $voiceUrl, 'speed' => $speed,
    // The AI service's own copy first: the web host's filter refuses some services' downloads (406).
    'src_url' => (string)($c['src'] ?? '') ?: ST_SITE . '/m/' . basename((string)($c['file'] ?? '')), 'from' => $c['id'],
    'cost' => $price, 'wholesale' => $cost, 'secs' => $secs, 'after' => '',
    'status' => 'new', 'demo' => st_demo(), 'created' => date('c'), 'ip' => $ip, 'free' => false];
  $what = $do === 'sharpen' ? 'sharpen a video' : (in_array($do, ['tall', 'tallcrop'], true) ? 'tall version of a video' : 'new voice for a video');
  if (!st_credit($u['id'], -$price, $what, 'job:' . $j['id']))
    st_json(['ok' => false, 'error' => st_need_msg((int)$price), 'topup' => true], 402);
  $j = st_submit($j);
  if ($j['status'] === 'failed') { st_credit($u['id'], $price, 'refund: ' . $what . ' not accepted', 'refund:' . $j['id']); $j['refunded'] = true; }
  st_save_job($j);
  st_locked('credits', function () use ($u, $j) { $x = st_user($u['id']); $x['jobs'][] = $j['id']; $x['jobs'] = array_slice($x['jobs'], -1000); st_save_user($x); });
  st_log('job started', ['job' => $j['id'], 'tool' => 'vfix', 'do' => $do, 'status' => $j['status']]);
  if ($j['status'] === 'failed') st_json(['ok' => false, 'error' => 'That did not start. Your credits are back. Please try again.'], 502);
  st_json(['ok' => true, 'job' => st_public_job($j), 'credits' => st_user($u['id'])['credits']]);

case 'book':
  // Book author (book.php): a cover, or a coloring book, as files for Amazon KDP.
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  if (!$cfg['open']) st_json(['ok' => false, 'error' => 'The studio is closed for a short break. Please try again soon.'], 503);
  $kind = (string)($in['kind'] ?? '');
  if (!isset(ST_BOOK_KINDS[$kind])) st_json(['ok' => false, 'error' => 'Pick what to create.'], 422);
  $clean = fn($k, $max) => mb_substr(trim(preg_replace('/\s+/', ' ', str_replace(['"', '“', '”'], "'", (string)($in[$k] ?? '')))), 0, $max);
  $book = ['title' => $clean('title', 120), 'author' => $clean('author', 80), 'about' => $clean('about', 800),
    'blurb' => mb_substr(trim(preg_replace("/[ \t]+/", ' ', str_replace("\r", '', (string)($in['blurb'] ?? '')))), 0, 1200),
    'audience' => ($in['audience'] ?? '') === 'adults' ? 'adults' : 'kids',
    'trim' => $kind === 'coloring' ? '8.5x11' : (isset(ST_TRIMS[$in['trim'] ?? '']) ? (string)$in['trim'] : '6x9'),
    'pages' => $kind === 'coloring' ? 42 : max(24, min(828, (int)($in['pages'] ?? 200)))];
  $book['blurb_own'] = $book['blurb'] !== '';
  if ($kind === 'picture') {
    $book['trim'] = '8.5x8.5'; $book['pages'] = 24; $book['audience'] = 'kids';
    $book['style'] = isset(ST_BOOK_STYLES[$in['style'] ?? '']) ? (string)$in['style'] : 'story';
  }
  if ($kind === 'novel') {
    $book['audience'] = isset(ST_NOVEL_READERS[$in['audience'] ?? '']) ? (string)$in['audience'] : 'adults';
    $book['trim'] = in_array($in['trim'] ?? '', ['5x8', '5.5x8.5', '6x9'], true) ? (string)$in['trim'] : '6x9';
    $book['genre'] = in_array($in['genre'] ?? '', ST_NOVEL_GENRES, true) ? (string)$in['genre'] : '';
    $book['pages'] = 0;
  }
  // Saved characters (any kind of book): every picture is drawn from their reference pictures, so they look the same throughout.
  $book['chars'] = [];
  $mine = array_column($u['chars'] ?? [], null, 'id');
  foreach (array_slice(array_unique(array_filter(explode(',', (string)($in['chars'] ?? '')))), 0, ST_MAX_CHARS) as $cid)
    if (isset($mine[$cid]) && is_file(ST_PUB . '/' . $mine[$cid]['file'])) $book['chars'][] = ['name' => $mine[$cid]['name'], 'url' => ST_SITE . '/m/' . $mine[$cid]['file']];
  if (mb_strlen($book['title']) < 2) st_json(['ok' => false, 'error' => 'Please type the book\'s title.'], 422);
  if (($bad = st_safety($u, trim($book['title'] . '. ' . $book['about'] . ' ' . $book['blurb']), [], 'book')) !== null) st_json(['ok' => false, 'error' => $bad, 'blocked' => true], 422);
  if (mb_strlen($book['author']) < 2) st_json(['ok' => false, 'error' => 'Please type the author\'s name, as it should show on the cover.'], 422);
  if (mb_strlen($book['about']) < 10) st_json(['ok' => false, 'error' => 'Please say in a sentence or two what the book is about.'], 422);
  if (!st_rate_ok('create:' . $u['id'] . ':' . $ip, 30, 600)) st_json(['ok' => false, 'error' => 'That is a lot at once. Please wait a few minutes.'], 429);
  $bk = ST_BOOK_KINDS[$kind];
  $cost = $bk['cost']; $price = st_at_cost($u) ? $cost : $bk['price'];
  if (!st_demo() && !st_at_cost($u) && st_spent_today() + $cost > (int)$cfg['daily_spend_cap_cents']) st_json(['ok' => false, 'error' => 'The studio is very busy today. Please try again tomorrow.'], 503);
  $j = ['id' => st_id(12), 'uid' => $u['id'], 'tool' => 'book', 'model' => $kind, 'kind' => 'book', 'prompt' => $book['title'] . ' · ' . $bk['name'],
    'book' => $book, 'style' => 'none', 'shape' => 'tall', 'cost' => $price, 'wholesale' => $cost, 'secs' => 0, 'after' => '',
    'status' => 'new', 'demo' => st_demo(), 'created' => date('c'), 'ip' => $ip, 'free' => false];
  if (!st_credit($u['id'], -$price, strtolower($bk['name']), 'job:' . $j['id']))
    st_json(['ok' => false, 'error' => st_need_msg((int)$price), 'topup' => true], 402);
  $j = st_book_start($j);
  st_save_job($j);
  st_locked('credits', function () use ($u, $j) { $x = st_user($u['id']); $x['jobs'][] = $j['id']; $x['jobs'] = array_slice($x['jobs'], -1000); st_save_user($x); });
  st_log('job started', ['job' => $j['id'], 'tool' => 'book', 'kind' => $kind]);
  st_json(['ok' => true, 'job' => st_public_job($j), 'credits' => st_user($u['id'])['credits']]);

case 'kit':
  // Business suite (kit.php): one brand sheet → digital card (Card Designer agent, Joseph approves) + letterhead + envelope.
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  if (!$cfg['open']) st_json(['ok' => false, 'error' => 'The studio is closed for a short break. Please try again soon.'], 503);
  if (!st_rate_ok('kit:' . $u['id'] . ':' . $ip, 5, 3600)) st_json(['ok' => false, 'error' => 'That is a lot at once. Please wait a little while.'], 429);
  [$sheet, $err] = st_kit_sheet($in);
  if ($err !== '') st_json(['ok' => false, 'error' => $err], 422);
  $id = st_id(12);
  foreach (['logo', 'photo'] as $k) { $f = st_kit_upload($k, $id); if ($f !== '' && $f[0] === '!') st_json(['ok' => false, 'error' => substr($f, 1)], 422); $sheet[$k] = $f; }
  $price = st_kit_price($u);   // 10% off with a Business pass
  $j = ['id' => $id, 'uid' => $u['id'], 'tool' => 'kit', 'model' => 'kit', 'kind' => 'book', 'prompt' => ($sheet['business'] ?: $sheet['name']) . ' · Business suite',
    'kit' => $sheet, 'style' => 'none', 'shape' => 'tall', 'cost' => $price, 'wholesale' => 0, 'secs' => 0, 'after' => '', 'changes' => 0,
    'status' => 'done', 'demo' => false, 'created' => date('c'), 'ip' => $ip, 'free' => false];
  try { $j = st_kit_build($j); } catch (Throwable $e) { st_log('kit: build failed', ['err' => $e->getMessage()]); st_json(['ok' => false, 'error' => 'Something went wrong creating your files. Nothing was charged. Please try again.'], 500); }
  if (!st_credit($u['id'], -$price, 'business suite', 'job:' . $id)) {
    foreach (array_merge([$j['file']], array_column($j['files'], 1)) as $p) st_pub_unlink((string)$p);
    st_json(['ok' => false, 'error' => !empty($GLOBALS['st_cap_hit']) ? st_need_msg($price) : "The business suite is $price credits (\$" . number_format($price / 100, 2) . "). Top up to keep going.", 'topup' => true], 402);
  }
  $j['dj'] = st_kit_card_job($j, $u);
  st_save_job($j);
  st_locked('credits', function () use ($u, $j) { $x = st_user($u['id']); $x['jobs'][] = $j['id']; $x['jobs'] = array_slice($x['jobs'], -1000); st_save_user($x); });
  st_log('job started', ['job' => $id, 'tool' => 'kit', 'card' => $j['dj']]);
  $acct = st_kit_account($u);
  st_kit_email($j, $u, $acct);
  if ($j['dj'] === '') st_mail(ST_FROM, 'Business suite needs a card job', "Kit $id was paid but the card job could not be created. Make it by hand from studio-data/jobs/$id.json.");
  st_json(['ok' => true, 'job' => st_public_job($j), 'credits' => st_user($u['id'])['credits'], 'account' => $acct, 'email' => $u['email']]);

case 'adpack':
  // Ad Pack (adpack.php): one product + a line about it → 10, 20 or 30 ad pictures, each a normal picture job.
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  if (!$cfg['open']) st_json(['ok' => false, 'error' => 'The studio is closed for a short break. Please try again soon.'], 503);
  if (!st_rate_ok('adpack:' . $u['id'] . ':' . $ip, 6, 3600)) st_json(['ok' => false, 'error' => 'That is a lot at once. Please wait a little while.'], 429);
  $clean = fn($k, $max) => mb_substr(trim(preg_replace('/\s+/', ' ', preg_replace('/[\x00-\x1f<>"\x{201C}\x{201D}]/u', '', (string)($in[$k] ?? '')))), 0, $max);
  $name = $clean('name', 60); $about = $clean('about', 240); $offer = $clean('offer', 40);
  $n = (int)($in['count'] ?? 10); if (!in_array($n, ST_AD_COUNTS, true)) $n = 10;
  $sizes = ST_AD_SIZES[(string)($in['sizes'] ?? 'mix')] ?? ST_AD_SIZES['mix'];
  if ($name === '') st_json(['ok' => false, 'error' => 'Type the product name.'], 422);
  if ($about === '') st_json(['ok' => false, 'error' => 'Add one line about the product: what it is and who it is for.'], 422);
  $mine = array_column($u['chars'] ?? [], null, 'id');
  $prod = (string)($in['product'] ?? '');
  if ($prod === '' && ($f = $_FILES['photo'] ?? null) && $f['error'] === UPLOAD_ERR_OK) {
    // A new product photo: checked, then saved in the Brand Vault so every ad (and later creations) use the same picture.
    if (empty($in['consent'])) st_json(['ok' => false, 'error' => 'Please confirm you own this photo (the box that appears when you add it).'], 422);
    if ($f['size'] > 8 * 1024 * 1024) st_json(['ok' => false, 'error' => 'That photo is too big. Please use one under 8 MB.'], 422);
    $info = @getimagesize($f['tmp_name']);
    if (!$info || !in_array($info[2], [IMAGETYPE_JPEG, IMAGETYPE_PNG, IMAGETYPE_WEBP], true)) st_json(['ok' => false, 'error' => 'Please add a JPG, PNG or WebP photo.'], 422);
    if ($info[0] < 300 || $info[1] < 300) st_json(['ok' => false, 'error' => 'Please use a bigger photo (at least 300 by 300).'], 422);
    if (($bad = st_safety($u, "$name. $about. $offer", ['data:' . $info['mime'] . ';base64,' . base64_encode((string)file_get_contents($f['tmp_name']))], 'adpack')) !== null) st_json(['ok' => false, 'error' => $bad, 'blocked' => true], 422);
    $ext = [IMAGETYPE_JPEG => 'jpg', IMAGETYPE_PNG => 'png', IMAGETYPE_WEBP => 'webp'][$info[2]];
    $sv = st_char_add($u['id'], $name, $f['tmp_name'], $ext, 'product');
    if (empty($sv['ok'])) st_json($sv, 422);
    $u = st_user($u['id']); $mine = array_column($u['chars'] ?? [], null, 'id');
    foreach (array_reverse($u['chars']) as $c) if (($c['kind'] ?? '') === 'product' && $c['name'] === $name) { $prod = $c['id']; break; }
    $checked = true;
  }
  if ($prod === '' || !isset($mine[$prod]) || !is_file(ST_PUB . '/' . $mine[$prod]['file'])) st_json(['ok' => false, 'error' => 'Add a photo of the product, or pick one from your Brand Vault.'], 422);
  $refs = [st_char_ref($mine[$prod]) + ['kind' => 'product']];
  $lid = (string)($in['logo'] ?? '');
  if ($lid !== '' && isset($mine[$lid]) && is_file(ST_PUB . '/' . $mine[$lid]['file'])) $refs[] = st_char_ref($mine[$lid]) + ['kind' => 'logo'];
  if (empty($checked) && ($bad = st_safety($u, "$name. $about. $offer", [], 'adpack')) !== null) st_json(['ok' => false, 'error' => $bad, 'blocked' => true], 422);
  [$price, $cost] = st_ad_price($u, $n);
  // Optional UGC talking video (adpack.php st_adv_*; open to all since 2026-12-27): a saved person presents the product.
  $vp = (string)($in['video'] ?? ''); $vprice = 0; $vcost = 0;
  if ($vp !== '') {
    if (!st_beta($u, 'advideo')) st_json(['ok' => false, 'error' => 'The talking video is not open yet.'], 403);
    if (!isset($mine[$vp]) || st_vault_kind((string)($mine[$vp]['kind'] ?? '')) !== 'char' || !is_file(ST_PUB . '/' . $mine[$vp]['file']))
      st_json(['ok' => false, 'error' => 'Pick a saved person from your Brand Vault to present the video.'], 422);
    [$vprice, $vcost] = st_adv_price($u); $price += $vprice; $cost += $vcost;
  }
  if (!st_demo() && !st_at_cost($u) && st_spent_today() + $cost > (int)$cfg['daily_spend_cap_cents']) st_json(['ok' => false, 'error' => 'The studio is very busy today. Please try again tomorrow.'], 503);
  $pid = st_id(9);
  if (!st_credit($u['id'], -$price, "Ad Pack ($n ads" . ($vp !== '' ? ' + talking video' : '') . ")", 'pack:' . $pid)) st_json(['ok' => false, 'error' => st_need_msg($price), 'topup' => true], 402);
  @set_time_limit(240);
  $brand = st_brand($u); $hooks = st_ad_hooks($name, $about, $offer, $n);
  $each = intdiv($price - $vprice, $n); $extra = $price - $vprice - $each * $n; $out = []; $back = 0;
  foreach ($hooks as $i => $h) {
    $j = ['id' => st_id(12), 'uid' => $u['id'], 'tool' => ST_AD_TOOL, 'model' => ST_AD_MODEL, 'kind' => 'image',
      'prompt' => st_ad_prompt($name, $h, $offer, $brand, ST_AD_SCENES[$i % count(ST_AD_SCENES)], count($refs) > 1),
      'label' => "Ad " . ($i + 1) . "/$n: $h", 'pack' => $pid, 'style' => 'none', 'shape' => $sizes[$i % count($sizes)], 'photo' => '',
      'cost' => $each + ($i === 0 ? $extra : 0), 'wholesale' => intdiv($cost, $n), 'secs' => 0, 'after' => '', 'shots' => [], 'chars' => $refs, 'endpic' => '', 'ext_url' => '', 'check' => false,
      'status' => 'new', 'demo' => st_demo(), 'created' => date('c'), 'ip' => $ip, 'free' => false];
    $j = st_submit($j);
    if ($j['status'] === 'failed') { $back += $j['cost']; $j['refunded'] = true; }
    st_save_job($j); $out[] = $j;
  }
  if ($vp !== '') {
    $who = (string)$mine[$vp]['name']; $script = st_adv_script($name, $about, $offer);
    $j = ['id' => st_id(12), 'uid' => $u['id'], 'tool' => ST_ADV_TOOL, 'model' => ST_ADV_MODEL, 'kind' => 'video',
      'prompt' => st_adv_prompt($who, $name, $script), 'label' => "Talking video: $name", 'adpack' => $pid, 'style' => 'photo', 'shape' => 'tall', 'photo' => '',
      'cost' => $vprice, 'wholesale' => $vcost, 'secs' => ST_ADV_SECS, 'after' => '', 'shots' => [], 'chars' => [st_char_ref($mine[$vp]), $refs[0]], 'endpic' => '', 'ext_url' => '', 'check' => false,
      'status' => 'new', 'demo' => st_demo(), 'created' => date('c'), 'ip' => $ip, 'free' => false, 'script' => $script];
    $j = st_submit($j);
    if ($j['status'] === 'failed') { $back += $j['cost']; $j['refunded'] = true; }
    st_save_job($j); $out[] = $j;
  }
  if ($back) st_credit($u['id'], $back, 'refund: Ad Pack ads not accepted', 'refund:pack:' . $pid);
  st_locked('credits', function () use ($u, $out) { $x = st_user($u['id']); foreach ($out as $j) $x['jobs'][] = $j['id']; $x['jobs'] = array_slice($x['jobs'], -1000); st_save_user($x); });
  st_log('ad pack started', ['pack' => $pid, 'n' => $n, 'failed' => $back ? 1 : 0]);
  st_json(['ok' => true, 'jobs' => array_map('st_public_job', $out), 'credits' => st_user($u['id'])['credits'], 'chars' => st_char_list(st_user($u['id'])), 'back' => $back]);

case 'rocket':
  // Rocket Ads (rocket.php): one product + a line about it -> 10, 20 or 30 finished UGC and/or voiceover video ads.
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  if (!$cfg['open']) st_json(['ok' => false, 'error' => 'The studio is closed for a short break. Please try again soon.'], 503);
  if (!st_rate_ok('rocket:' . $u['id'] . ':' . $ip, 4, 3600)) st_json(['ok' => false, 'error' => 'That is a lot at once. Please wait a little while.'], 429);
  $clean = fn($k, $max) => mb_substr(trim(preg_replace('/\s+/', ' ', preg_replace('/[\x00-\x1f<>"\x{201C}\x{201D}]/u', '', (string)($in[$k] ?? '')))), 0, $max);
  $name = $clean('name', 60); $about = $clean('about', 240); $offer = $clean('offer', 40); $endtext = $clean('endtext', 50); $style = $clean('style', 400);
  $n = (int)($in['count'] ?? 10); if (!in_array($n, ST_RK_COUNTS, true)) $n = 10;
  $type = in_array($in['type'] ?? '', ST_RK_TYPES, true) ? $in['type'] : 'vo';
  // One set of ads per platform size; each set is its own creation with its own charge (Joseph, 2026-12-28).
  $sizes = array_values(array_unique(array_filter(explode(',', (string)($in['sizes'] ?? $in['size'] ?? 'tall')), fn($x) => isset(ST_RK_SIZES[$x]))));
  if (!$sizes) st_json(['ok' => false, 'error' => 'Pick at least one place to post.'], 422);
  $mood = (string)($in['music'] ?? ''); $music = isset(ST_RK_MOODS[$mood]);
  if ($name === '') st_json(['ok' => false, 'error' => 'Type the product name.'], 422);
  if ($about === '') st_json(['ok' => false, 'error' => 'Add one line about the product: what it is and who it is for.'], 422);
  $mine = array_column($u['chars'] ?? [], null, 'id');
  $prod = (string)($in['product'] ?? '');
  if ($prod === '' && ($f = $_FILES['photo'] ?? null) && $f['error'] === UPLOAD_ERR_OK) {
    // A new product photo: checked, then saved in the Brand Vault (same as the Ad Pack).
    if (empty($in['consent'])) st_json(['ok' => false, 'error' => 'Please confirm you own this photo (the box that appears when you add it).'], 422);
    if ($f['size'] > 8 * 1024 * 1024) st_json(['ok' => false, 'error' => 'That photo is too big. Please use one under 8 MB.'], 422);
    $info = @getimagesize($f['tmp_name']);
    if (!$info || !in_array($info[2], [IMAGETYPE_JPEG, IMAGETYPE_PNG, IMAGETYPE_WEBP], true)) st_json(['ok' => false, 'error' => 'Please add a JPG, PNG or WebP photo.'], 422);
    if ($info[0] < 300 || $info[1] < 300) st_json(['ok' => false, 'error' => 'Please use a bigger photo (at least 300 by 300).'], 422);
    if (($bad = st_safety($u, "$name. $about. $offer. $endtext. $style", ['data:' . $info['mime'] . ';base64,' . base64_encode((string)file_get_contents($f['tmp_name']))], 'rocket')) !== null) st_json(['ok' => false, 'error' => $bad, 'blocked' => true], 422);
    $ext = [IMAGETYPE_JPEG => 'jpg', IMAGETYPE_PNG => 'png', IMAGETYPE_WEBP => 'webp'][$info[2]];
    $sv = st_char_add($u['id'], $name, $f['tmp_name'], $ext, 'product');
    if (empty($sv['ok'])) st_json($sv, 422);
    $u = st_user($u['id']); $mine = array_column($u['chars'] ?? [], null, 'id');
    foreach (array_reverse($u['chars']) as $c) if (($c['kind'] ?? '') === 'product' && $c['name'] === $name) { $prod = $c['id']; break; }
    $checked = true;
  }
  if ($prod === '' || !isset($mine[$prod]) || !is_file(ST_PUB . '/' . $mine[$prod]['file'])) st_json(['ok' => false, 'error' => 'Add a photo of the product, or pick one from your Brand Vault.'], 422);
  $pref = st_char_ref($mine[$prod]) + ['kind' => 'product']; $refs = [$pref];
  $lid = (string)($in['logo'] ?? '');
  if ($lid !== '' && isset($mine[$lid]) && is_file(ST_PUB . '/' . $mine[$lid]['file'])) $refs[] = st_char_ref($mine[$lid]) + ['kind' => 'logo'];
  $kinds = st_rk_plan($type, $n);
  $who = null;
  if (in_array('ugc', $kinds, true)) {
    $pp = (string)($in['person'] ?? '');
    if (!isset($mine[$pp]) || st_vault_kind((string)($mine[$pp]['kind'] ?? '')) !== 'char' || !is_file(ST_PUB . '/' . $mine[$pp]['file']))
      st_json(['ok' => false, 'error' => 'Pick a saved person from your Brand Vault to present the UGC ads.'], 422);
    $who = $mine[$pp];
  }
  [$voice, $voiceUrl] = st_pick_voice($u, (string)($in['voice'] ?? 'evie'));
  // Their own music (Joseph, 2026-12-29: "add the music upload with check box"): free, one track under every ad, rights confirmed.
  $own = '';
  if ($mood === 'own') {
    $sf = $_FILES['song'] ?? null;
    if (!$sf || $sf['error'] !== UPLOAD_ERR_OK) st_json(['ok' => false, 'error' => 'Add your music file, or pick one of our music styles.'], 422);
    if (empty($in['song_ok'])) st_json(['ok' => false, 'error' => 'Please confirm you own this music or have the right to use it in ads (the box under the music file).'], 422);
    if ($sf['size'] > 15 * 1024 * 1024) st_json(['ok' => false, 'error' => 'That music file is too big. Please use one under 15 MB.'], 422);
    if (!in_array(strtolower(pathinfo((string)$sf['name'], PATHINFO_EXTENSION)), ['mp3', 'm4a', 'aac', 'wav'], true)) st_json(['ok' => false, 'error' => 'Please add an MP3, M4A or WAV music file.'], 422);
    $own = 'rkm_' . st_id(12) . '.m4a';
    try { st_ep_sh(escapeshellarg(st_ffmpeg()) . ' -y -v error -i ' . escapeshellarg($sf['tmp_name']) . ' -t 60 -vn -ac 2 -ar 48000 -c:a aac -b:a 160k ' . escapeshellarg(ST_PUB . "/$own")); }
    catch (Throwable $e) { @unlink(ST_PUB . "/$own"); st_json(['ok' => false, 'error' => 'We could not read that music file. Please try an MP3.'], 422); }
    if (st_ep_probe(ST_PUB . "/$own")['dur'] < 3) { @unlink(ST_PUB . "/$own"); st_json(['ok' => false, 'error' => 'That music is too short. Please use at least a few seconds.'], 422); }
  }
  if (empty($checked) && ($bad = st_safety($u, "$name. $about. $offer. $endtext. $style", [], 'rocket')) !== null) st_json(['ok' => false, 'error' => $bad, 'blocked' => true], 422);
  // The first platform set creates every part; each other set is the same ads in another size (same words, scenes, voice and music),
  // so it reuses the first set's voiceover and music and pays only for its own pictures and video.
  $each = []; $setP = []; $cost = 0; $total = 0;
  foreach ($sizes as $si => $size) { $setP[$si] = 0;
    foreach ($kinds as $i => $k) { $each[$si][$i] = st_rk_price($u, $k, $music, $si > 0); $setP[$si] += $each[$si][$i][0]; $cost += $each[$si][$i][1]; }
    $total += $setP[$si]; }
  if (!st_demo() && !st_at_cost($u) && st_spent_today() + $cost > (int)$cfg['daily_spend_cap_cents']) st_json(['ok' => false, 'error' => 'The studio is very busy today. Please try again tomorrow.'], 503);
  if ((int)$u['credits'] < $total) st_json(['ok' => false, 'error' => st_need_msg($total), 'topup' => true], 402);
  $rid = st_id(9); $paid = [];
  foreach ($sizes as $si => $size) {   // a separate charge for each platform set
    if (!st_credit($u['id'], -$setP[$si], 'Rocket Ads (' . $n . ' ads, ' . ST_RK_SIZES[$size][0] . ')', "rocket:$rid:$size")) {
      foreach ($paid as $pi => $p) st_credit($u['id'], $setP[$pi], 'Rocket Ads refund (not started)', "rocket-back:$rid:$p");
      st_json(['ok' => false, 'error' => st_need_msg($total), 'topup' => true], 402);
    }
    $paid[$si] = $size;
  }
  $shareN = count($sizes) > 1; $shared = [];
  @set_time_limit(300);
  $brand = st_brand($u); $sc = st_rk_scripts($name, $about, $offer, $kinds, $style);
  $moodTxt = $music ? ST_RK_MOODS[$mood] : '';
  $out = []; $back = 0;
  foreach ($sizes as $si => $size) { [$where, , , $shape, $orient] = ST_RK_SIZES[$size];
  foreach ($kinds as $i => $k) {
    $s = $sc[$i]; $spec = [];
    if ($k === 'ugc') {
      $spec['talk'] = ['tool' => 'video', 'model' => 'seed25', 'kind' => 'video', 'secs' => ST_RK_UGC_SECS, 'style' => 'photo', 'script' => $s['s'],
        'shape' => $shape, 'prompt' => st_rk_ugc_prompt((string)$who['name'], $name, $s['s'], ST_RK_PLACES[intdiv($i, 2) % count(ST_RK_PLACES)]), 'chars' => [st_char_ref($who), $pref],
        'wholesale' => st_price(st_model('video', 'seed25'), ST_RK_UGC_SECS)[1]];
    } else {
      $spec['pic'] = ['tool' => 'image', 'model' => 'gptimg', 'kind' => 'image', 'shape' => $shape, 'prompt' => st_rk_pic_prompt($name, $brand, ST_AD_SCENES[$i % count(ST_AD_SCENES)], $style, $orient),
        'chars' => $refs, 'wholesale' => (int)st_model('image', 'gptimg')['cost']];
      $spec['vid'] = ['tool' => 'video', 'model' => 'kling3pro', 'kind' => 'video', 'secs' => ST_RK_VO_SECS, 'style' => 'photo', 'shape' => $shape,
        'prompt' => "Almost still shot: a very slight, slow sideways camera drift, no zoom in, the product $name stays the same size in the frame. Gentle natural movement in the background, soft light shifting. The product, its label and any screen stay exactly the same, sharp and unchanged. No text, no people talking.",   // check 3: zooming in garbles screens and labels
        'wholesale' => st_price(st_model('video', 'kling3pro'), ST_RK_VO_SECS)[1]];
      $spec['voice'] = ['tool' => 'voice', 'model' => 'speech', 'kind' => 'audio', 'prompt' => $s['s'], 'voice' => $voice, 'voice_url' => $voiceUrl, 'speed' => 'normal',
        'wholesale' => (int)st_model('voice', 'speech')['cost']];
    }
    if ($music) $spec['music'] = ['tool' => 'voice', 'model' => 'music', 'kind' => 'audio', 'secs' => ST_RK_MUSIC_SECS,
      'prompt' => "Instrumental background music for a short social media ad: $moodTxt. No vocals, no singing, steady beat from the first second.", 'wholesale' => st_price(st_model('voice', 'music'), ST_RK_MUSIC_SECS)[1]];
    $j = ['id' => st_id(12), 'uid' => $u['id'], 'tool' => 'rocket', 'model' => $k, 'kind' => 'video', 'prompt' => $s['s'],
      'label' => 'Rocket ad ' . ($i + 1) . "/$n (" . ($k === 'ugc' ? 'UGC' : 'voiceover') . ", $where): {$s['h']}", 'rocket' => $rid, 'size' => $size, 'headline' => $s['h'], 'endtext' => $endtext, 'ownmusic' => $own,
      'form' => ['name' => $name, 'about' => $about, 'style' => $style, 'offer' => $offer, 'endtext' => $endtext, 'type' => $type, 'product' => $prod, 'count' => $n, 'music' => $music ? $mood : '', 'sizes' => $sizes],
      'cost' => $each[$si][$i][0], 'wholesale' => $each[$si][$i][1], 'secs' => $k === 'ugc' ? ST_RK_UGC_SECS : ST_RK_VO_SECS, 'chars' => [], 'spec' => $spec, 'parts' => [],
      'status' => 'new', 'demo' => st_demo(), 'created' => date('c'), 'ip' => $ip, 'free' => false];
    if ($si > 0) { unset($j['spec']['voice'], $j['spec']['music']); }   // the first set's voiceover and music are used instead
    $j = st_rk_start($j);
    if ($shareN) { $j['shared'] = true;
      if ($si === 0) $shared[$i] = array_intersect_key($j['parts'], ['voice' => 1, 'music' => 1]);
      else foreach ($shared[$i] ?? [] as $pk => $px) $j['parts'][$pk] = ['id' => $px['id'], 'tries' => 2]; }
    st_save_job($j); $out[] = $j;
  }
  }
  st_locked('credits', function () use ($u, $out) { $x = st_user($u['id']); foreach ($out as $j) $x['jobs'][] = $j['id']; $x['jobs'] = array_slice($x['jobs'], -1000); st_save_user($x); });
  st_log('rocket ads started', ['run' => $rid, 'n' => $n, 'type' => $type, 'sizes' => implode(',', $sizes), 'music' => $music ? 1 : ($own !== '' ? 'own' : 0)]);
  st_json(['ok' => true, 'jobs' => array_map('st_public_job', $out), 'credits' => st_user($u['id'])['credits'], 'chars' => st_char_list(st_user($u['id']))]);

case 'rocket_vault':
  // Rocket Ads vault: every Rocket ad of this account (newest first, up to 500), so they can find and reuse them.
  $u = need_user(); $list = [];
  foreach (array_reverse($u['jobs'] ?? []) as $id) {
    $j = st_job($id);
    if (!$j || ($j['tool'] ?? '') !== 'rocket' || !empty($j['archived'])) continue;
    if ($j['status'] === 'running') continue;   // still being created: shown on the Create tab
    $list[] = ['id' => $j['id'], 'run' => (string)($j['rocket'] ?? ''), 'status' => $j['status'], 'created' => $j['created'], 'kind' => $j['model'],
      'size' => (string)($j['size'] ?? 'tall'), 'headline' => (string)($j['headline'] ?? ''), 'words' => (string)($j['prompt'] ?? ''),
      'url' => $j['status'] === 'done' ? st_media_url($j) : '', 'dl' => $j['status'] === 'done' ? 'media.php?id=' . $j['id'] . '&dl=1' : '', 'form' => $j['form'] ?? null];
    if (count($list) >= 500) break;
  }
  st_json(['ok' => true, 'ads' => $list]);

case 'issue':
  // "Something's wrong?" on a finished video: goes on the problem desk and emails the owner (desk.php).
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  if (!st_rate_ok('issue:' . $u['id'] . ':' . $ip, 10, 3600)) st_json(['ok' => false, 'error' => 'That is a lot at once. Please wait a little while.'], 429);
  $res = st_desk_report($u, (string)($in['id'] ?? ''), (string)($in['why'] ?? ''), (string)($in['note'] ?? ''));
  st_json($res, $res['ok'] ? 200 : 422);

case 'pic_redo':
  // "Free redo" on a finished picture: once per picture, 3 a day per account, the studio pays (desk.php).
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  if (!$cfg['open']) st_json(['ok' => false, 'error' => 'The studio is closed for a short break. Please try again soon.'], 503);
  if (!st_rate_ok('picredo:' . $u['id'] . ':' . $ip, 10, 3600)) st_json(['ok' => false, 'error' => 'That is a lot at once. Please wait a little while.'], 429);
  $res = st_pic_redo($u, (string)($in['id'] ?? ''));
  st_json($res, $res['ok'] ? 200 : 422);

case 'ad_redo':
  // "Fix this ad": the same ad made again with the same product and logo pictures, the same size and scene, with a new headline
  // and/or a short note. (The general Fix it would send it to the plain picture tool, which has no product picture.) Normal ad price.
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  if (!$cfg['open']) st_json(['ok' => false, 'error' => 'The studio is closed for a short break. Please try again soon.'], 503);
  $o = st_job((string)($in['id'] ?? ''));
  if (!$o || $o['uid'] !== $u['id'] || empty($o['pack']) || !empty($o['deleted'])) st_json(['ok' => false, 'error' => 'Not found.'], 404);
  $head = trim(preg_replace('/\s+/u', ' ', str_replace('"', '', (string)($in['headline'] ?? ''))));
  $note = trim(preg_replace('/\s+/u', ' ', (string)($in['note'] ?? '')));
  if (mb_strlen($head) > 80 || mb_strlen($note) > 300) st_json(['ok' => false, 'error' => 'Please keep the headline under 80 letters and the note short.'], 422);
  if ($head === '' && $note === '') st_json(['ok' => false, 'error' => 'Type the new headline, or what to change.'], 422);
  if (!st_rate_ok('create:' . $u['id'] . ':' . $ip, 30, 600)) st_json(['ok' => false, 'error' => 'That is a lot at once. Please wait a few minutes.'], 429);
  if (($bad = st_safety($u, "$head. $note", [], 'adpack')) !== null) st_json(['ok' => false, 'error' => $bad, 'blocked' => true], 422);
  $prompt = (string)$o['prompt'];
  if ($head !== '') $prompt = preg_replace('/spelled exactly: "[^"]*"/u', 'spelled exactly: "' . addcslashes($head, '\\$') . '"', $prompt, 1);
  if ($note !== '') $prompt .= " Also: $note";
  [$price, $cost] = st_ad_price($u, 1);
  $label = preg_replace('/^(Ad \d+\/\d+): .*/u', '$1', (string)($o['label'] ?? 'Ad')) . ' (fixed): ' . ($head !== '' ? $head : preg_replace('/^Ad \d+\/\d+: /u', '', (string)($o['label'] ?? '')));
  if (!st_credit($u['id'], -$price, 'Ad fix', 'adfix:' . $o['id'] . ':' . st_id(6))) st_json(['ok' => false, 'error' => st_need_msg($price), 'topup' => true], 402);
  $j = ['id' => st_id(12), 'uid' => $u['id'], 'tool' => ST_AD_TOOL, 'model' => ST_AD_MODEL, 'kind' => 'image', 'prompt' => $prompt, 'label' => mb_substr($label, 0, 160),
    'pack' => $o['pack'], 'style' => 'none', 'shape' => $o['shape'], 'photo' => '', 'cost' => $price, 'wholesale' => $cost, 'secs' => 0, 'after' => '', 'shots' => [],
    'chars' => $o['chars'] ?? [], 'endpic' => '', 'ext_url' => '', 'check' => false, 'status' => 'new', 'demo' => st_demo(), 'created' => date('c'), 'ip' => $ip, 'free' => false];
  $j = st_submit($j);
  if ($j['status'] === 'failed') { st_credit($u['id'], $price, 'refund: ad fix not accepted', 'refund:' . $j['id']); $j['refunded'] = true; }
  st_save_job($j);
  st_locked('credits', function () use ($u, $j) { $x = st_user($u['id']); $x['jobs'][] = $j['id']; $x['jobs'] = array_slice($x['jobs'], -1000); st_save_user($x); });
  if ($j['status'] === 'failed') st_json(['ok' => false, 'error' => 'That did not start. Your credits are back. Please try again.'], 502);
  st_json(['ok' => true, 'job' => st_public_job($j), 'credits' => st_user($u['id'])['credits']]);

case 'kit_change':
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  $res = st_locked('job-' . (string)($in['id'] ?? ''), function () use ($u, $in) {
    $j = st_job((string)($in['id'] ?? ''));
    if (!$j || $j['uid'] !== $u['id'] || ($j['tool'] ?? '') !== 'kit') return ['ok' => false, 'error' => 'Not found.'];
    if ((int)($j['changes'] ?? 0) >= ST_KIT_CHANGES) return ['ok' => false, 'error' => 'Both free change rounds are used. Please use Contact us for more changes.'];
    try { [$j, $err] = st_kit_change($j, $in); } catch (Throwable $e) { return ['ok' => false, 'error' => 'Something went wrong. Please try again.']; }
    if ($err !== '') return ['ok' => false, 'error' => $err];
    st_save_job($j);
    st_kit_email($j, $u, st_kit_account($u), true);
    return ['ok' => true, 'job' => st_public_job($j)];
  });
  st_json($res, $res['ok'] ? 200 : 422);

case 'episode':
  // Episode builder (episode.php): joins the person's own clips into one video on our server.
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  if (!$cfg['open']) st_json(['ok' => false, 'error' => 'The studio is closed for a short break. Please try again soon.'], 503);
  $ep = st_ep_plan($u, $in);
  if (is_string($ep)) st_json(['ok' => false, 'error' => $ep], 422);
  if (!st_rate_ok('create:' . $u['id'] . ':' . $ip, 30, 600)) st_json(['ok' => false, 'error' => 'That is a lot at once. Please wait a few minutes.'], 429);
  $price = st_at_cost($u) ? 0 : ST_EP_PRICE;
  $j = ['id' => st_id(12), 'uid' => $u['id'], 'tool' => 'episode', 'model' => 'episode', 'kind' => 'video', 'prompt' => $ep['title'] . ' · Episode',
    'ep' => $ep, 'style' => 'none', 'shape' => 'tall', 'cost' => $price, 'wholesale' => 0, 'secs' => 0, 'after' => '',
    'status' => 'new', 'demo' => false, 'created' => date('c'), 'ip' => $ip, 'free' => false];
  if ($price > 0 && !st_credit($u['id'], -$price, 'episode', 'job:' . $j['id']))
    st_json(['ok' => false, 'error' => st_need_msg((int)$price), 'topup' => true], 402);
  $j = st_ep_launch($j);
  st_save_job($j);
  st_locked('credits', function () use ($u, $j) { $x = st_user($u['id']); $x['jobs'][] = $j['id']; $x['jobs'] = array_slice($x['jobs'], -1000); st_save_user($x); });
  st_log('job started', ['job' => $j['id'], 'tool' => 'episode', 'clips' => count($ep['clips'])]);
  st_json(['ok' => true, 'job' => st_public_job($j), 'credits' => st_user($u['id'])['credits']]);

case 'drama':
  // Mini Dramas (drama.php). Private build: st_beta() decides who can open it until Joseph's OK.
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  if (!$cfg['open']) st_json(['ok' => false, 'error' => 'The studio is closed for a short break. Please try again soon.'], 503);
  $res = st_drama_api($u, $in);
  $code = (int)($res['code'] ?? 200); unset($res['code']);
  st_json($res, $res['ok'] ? 200 : $code);

case 'up_start':   // the person's own video or song, sent in 8 MB pieces (episode.php, "Your own uploads"); free
case 'up_chunk':
case 'up_done':
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  if (!$cfg['open']) st_json(['ok' => false, 'error' => 'The studio is closed for a short break. Please try again soon.'], 503);
  $r = $a === 'up_start' ? st_up_start($u, $in) : ($a === 'up_chunk' ? st_up_chunk($u, $_POST, $_FILES['part'] ?? null) : st_up_done($u, $in, $ip));
  st_json($r, $r['ok'] ? 200 : 422);

case 'jobs_older':   // the next page of older creations (the 'me' answer carries only the newest 60)
  $u = need_user();
  $all = array_reverse($u['jobs'] ?? []); $skip = max(0, (int)($_GET['skip'] ?? 0)); $older = [];
  foreach (array_slice($all, $skip, 100) as $id) { $j = st_job($id); if ($j) $older[] = st_public_job($j); }
  st_json(['ok' => true, 'jobs' => $older, 'more' => $skip + 100 < count($all), 'next' => $skip + 100]);

case 'pic_review':
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  $res = st_pic_review($u, (string)($in['id'] ?? ''), (string)($in['do'] ?? ''), (string)($in['change'] ?? ''));
  if (!$res['ok']) st_json($res, 422);
  st_json($res + ['credits' => (int)st_user($u['id'])['credits']]);

case 'book_review':
  // A picture book's story is written: make the pictures (with the person's edits), write it again (free, 3 times), or cancel (refund).
  if (!$post) st_json(['ok' => false], 405);
  $u = need_user();
  $do = (string)($in['do'] ?? '');
  $res = st_locked('job-' . (string)($in['id'] ?? ''), function () use ($u, $in, $do) {
    $j = st_job((string)($in['id'] ?? ''));
    if (!$j || $j['uid'] !== $u['id'] || ($j['tool'] ?? '') !== 'book' || $j['status'] !== 'review') return ['ok' => false, 'error' => 'Not found.'];
    if ($do === 'go') {
      $j = st_book_approve($j, is_array($in['texts'] ?? null) ? array_values($in['texts']) : []);
      st_log('book approved', ['job' => $j['id']]);
    } elseif ($do === 'redo') {
      if ((int)($j['redos'] ?? 0) >= 3) return ['ok' => false, 'error' => 'You can have the story written again 3 times. Edit the words yourself, or cancel for a refund.'];
      $j['redos'] = (int)($j['redos'] ?? 0) + 1; unset($j['plan']);
      $j = st_book_start($j);
    } elseif ($do === 'cancel') {
      $j['status'] = 'failed'; $j['error'] = 'Cancelled.'; $j['finished'] = date('c');
      if (empty($j['refunded']) && $j['cost'] > 0) { st_credit($j['uid'], $j['cost'], 'refund: book cancelled', 'refund:' . $j['id']); $j['refunded'] = true; }
    } else return ['ok' => false, 'error' => 'Unknown.'];
    st_save_job($j);
    return ['ok' => true, 'job' => st_public_job($j)];
  });
  if (!$res['ok']) st_json($res, 422);
  st_json($res + ['credits' => (int)st_user($u['id'])['credits']]);

case 'job':
  $id = (string)($_GET['id'] ?? '');
  $j = st_job($id);
  st_session_start();
  $mine = $j && ($j['uid'] === st_uid() || ($j['uid'] === 'guest' && ($_SESSION['free_job'] ?? '') === $id));
  if (!$mine) st_json(['ok' => false, 'error' => 'Not found.'], 404);
  if ($j['status'] === 'running') $j = st_advance($id);
  $u = st_user(st_uid());
  st_json(['ok' => true, 'job' => st_public_job($j), 'credits' => (int)($u['credits'] ?? 0)]);

default:
  st_json(['ok' => false, 'error' => 'Unknown action.'], 404);
}
