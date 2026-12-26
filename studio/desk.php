<?php
/* Spark Studios problem desk (Joseph, 2026-12-26: "a live terminal that these customer roadblocks can come through as they
 * are creating ... corrected on the fly"; approved: free remake button, automatic name stripping, problem desk with remakes up
 * to 1,100 credits each and automatic checks on every talking video).
 *
 * 1. No name stripping: checked 2026-12-26, the only place the AI maker's name appears in a delivered video is its signed
 *    C2PA "content credentials" label (the uuid box), which tells TikTok, Instagram and others the video is AI-generated.
 *    Changing it would break that label and remove the AI disclosure, so customer videos keep it untouched.
 * 2. Free remake: a finished talking video (saved people, top talking model) can be created again once, free, within 7 days,
 *    at most ST_REMAKE_DAY a day per account. The studio pays the AI price; the daily spending cap still applies.
 * 3. The desk (studio-data/desk.json): every finished talking video is added for an automatic check ('auto'), and anything a
 *    person reports with "Something's wrong?" is added as 'customer' (the owner gets an email). A scheduled Claude run
 *    (docs/spark-studio/problem-desk/RUNBOOK.md) checks each one with tools/video-qa/qa.py, fixes what it can (sound timing,
 *    captions), or remakes it, then puts the fixed file back on the person's creation and closes the entry. */
declare(strict_types=1);

const ST_REMAKE_DAYS = 7;
const ST_REMAKE_DAY = 3;
const ST_DESK_WHY = ['lips' => 'Lips don\'t match the voice', 'face' => 'Face or body changed', 'words' => 'Wrong or missing words',
  'look' => 'Looks wrong (hands, room, glitches)', 'other' => 'Something else'];

/** A talking video the studio can check and remake: saved people (their voices) on a reference-to-video talking model. */
function st_is_talking(array $j): bool {
  if (($j['kind'] ?? '') !== 'video' || empty($j['chars'])) return false;
  $m = st_model((string)($j['tool'] ?? ''), (string)($j['model'] ?? ''));
  return ($m['in'] ?? '') === 'seedref';
}
function st_remake_ok(array $j): bool {
  return st_is_talking($j) && ($j['status'] ?? '') === 'done' && empty($j['remade']) && empty($j['remake_of']) && empty($j['free'])
    && empty($j['ext_url']) && strtotime((string)($j['finished'] ?? $j['created'])) > time() - ST_REMAKE_DAYS * 86400;
}

/* ---------- the desk ---------- */
function st_desk_read(): array { return (array)st_read(ST_DATA . '/desk.json', []); }
/** Add (or update) the desk entry for a creation. $by: 'auto' (finished talking video) or 'customer' (a report). */
function st_desk_add(array $j, string $by, string $why = '', string $note = ''): void {
  st_locked('desk', function () use ($j, $by, $why, $note) {
    $d = st_desk_read(); $id = (string)$j['id'];
    $e = $d[$id] ?? ['id' => $id, 'uid' => $j['uid'], 'tool' => $j['tool'], 'model' => $j['model'], 'label' => mb_substr((string)($j['label'] ?? $j['prompt'] ?? ''), 0, 120),
      'created' => date('c'), 'status' => 'open', 'log' => []];
    if ($by === 'customer') { $e['by'] = 'customer'; $e['why'] = $why; $e['note'] = $note; $e['status'] = 'open'; $e['reported'] = date('c'); }
    else $e['by'] = $e['by'] ?? 'auto';
    $e['log'][] = date('c') . ' ' . ($by === 'customer' ? 'reported: ' . (ST_DESK_WHY[$why] ?? $why) : 'added for the automatic check');
    $d[$id] = $e;
    if (count($d) > 2000) $d = array_slice($d, -2000, null, true);
    @file_put_contents(ST_DATA . '/desk.json', json_encode($d, JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT), LOCK_EX);
  });
}
/** Change a desk entry (the fixer run): status open|fixing|fixed|remade|ok|wont, plus a line for its log. */
function st_desk_set(string $id, string $status, string $line): bool {
  return (bool)st_locked('desk', function () use ($id, $status, $line) {
    $d = st_desk_read(); if (!isset($d[$id])) return false;
    $d[$id]['status'] = $status; $d[$id]['log'][] = date('c') . ' ' . mb_substr($line, 0, 300); $d[$id]['updated'] = date('c');
    @file_put_contents(ST_DATA . '/desk.json', json_encode($d, JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT), LOCK_EX);
    return true;
  });
}

/** Create a finished talking video again, free for the person (the studio pays the AI price). $by: 'customer' (the button,
 *  limited) or 'desk' (the fixer run, within the owner's per-fix limit). Returns ['ok' => true, 'job' => new job] or an error. */
function st_remake(array $u, string $id, string $by): array {
  $orig = st_job($id);
  if (!$orig || $orig['uid'] !== $u['id']) return ['ok' => false, 'error' => 'Not found.'];
  if ($by === 'customer' && !st_remake_ok($orig)) return ['ok' => false, 'error' => 'This one can\'t be remade for free (one free remake per talking video, within 7 days).'];
  if ($by === 'desk' && !st_is_talking($orig)) return ['ok' => false, 'error' => 'Not a talking video.'];
  if ($by === 'customer') {
    $today = array_filter((array)($u['remakes'] ?? []), fn($t) => $t > time() - 86400);
    if (count($today) >= ST_REMAKE_DAY) return ['ok' => false, 'error' => 'That\'s the most free remakes for today. Please use "Something\'s wrong?" and we\'ll fix it for you.'];
  }
  $m = st_model($orig['tool'], $orig['model']);
  [, $cost] = st_price($m, (int)($orig['secs'] ?? 0) ?: (int)array_key_first($m['secs'] ?? [5 => 0]));
  if (!st_demo() && st_spent_today() + $cost > (int)st_config()['daily_spend_cap_cents']) return ['ok' => false, 'error' => 'The studio is very busy today. Please try again tomorrow, or use "Something\'s wrong?".'];
  $keep = ['tool', 'model', 'kind', 'prompt', 'style', 'shape', 'secs', 'shots', 'chars', 'adpack', 'script'];
  $j = array_intersect_key($orig, array_flip($keep)) + ['id' => st_id(12), 'uid' => $u['id'], 'label' => 'Remake: ' . mb_substr((string)($orig['label'] ?? $orig['prompt']), 0, 100),
    'photo' => '', 'after' => '', 'endpic' => '', 'ext_url' => '', 'check' => false, 'cost' => 0, 'wholesale' => $cost, 'status' => 'new', 'demo' => st_demo(),
    'created' => date('c'), 'ip' => (string)($_SERVER['REMOTE_ADDR'] ?? ''), 'free' => false, 'remake_of' => $orig['id'], 'remake_by' => $by];
  $j = st_submit($j);
  st_save_job($j);
  if ($j['status'] === 'failed') return ['ok' => false, 'error' => 'The remake could not start. Please try again in a little while.'];
  st_locked('job-' . $orig['id'], function () use ($orig, $j) { $o = st_job($orig['id']); if ($o) { $o['remade'] = $j['id']; st_save_job($o); } });
  st_locked('credits', function () use ($u, $j, $by) { $x = st_user($u['id']); $x['jobs'][] = $j['id']; $x['jobs'] = array_slice($x['jobs'], -1000);
    if ($by === 'customer') { $x['remakes'] = array_values(array_filter((array)($x['remakes'] ?? []), fn($t) => $t > time() - 86400)); $x['remakes'][] = time(); }
    st_save_user($x); });
  st_log('free remake', ['job' => $j['id'], 'of' => $orig['id'], 'by' => $by]);
  return ['ok' => true, 'job' => $j];
}

/** A finished job: talking videos go on the desk for the automatic check. */
function st_after_done(array $j): void {
  if (st_is_talking($j) && empty($j['demo'])) st_desk_add($j, 'auto');
}

/** "Something's wrong?" from the person who created it. */
function st_desk_report(array $u, string $id, string $why, string $note): array {
  $j = st_job($id);
  if (!$j || $j['uid'] !== $u['id'] || $j['status'] !== 'done') return ['ok' => false, 'error' => 'Not found.'];
  if (!isset(ST_DESK_WHY[$why])) $why = 'other';
  $note = trim(mb_substr(preg_replace('/\s+/u', ' ', strip_tags($note)), 0, 400));
  st_desk_add($j, 'customer', $why, $note);
  $text = "A customer reported a problem with a creation.\n\nWhat: " . ST_DESK_WHY[$why] . "\nCreation: " . ST_SITE . '/m/' . basename((string)($j['file'] ?? '')) . "\nTool: {$j['tool']} / {$j['model']}\nNote: " . ($note !== '' ? $note : '(none)')
    . "\n\nIt is on the problem desk (admin page). The hourly check will look at it and fix it.";
  foreach ((array)st_config()['admin_emails'] as $to) st_mail((string)$to, 'Spark Studios: problem desk — ' . ST_DESK_WHY[$why], $text);
  st_log('desk report', ['job' => $id, 'why' => $why]);
  return ['ok' => true];
}
