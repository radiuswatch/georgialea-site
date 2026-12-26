<?php
/* Spark Studios problem desk (Joseph, 2026-12-26: "a live terminal that these customer roadblocks can come through as they
 * are creating ... corrected on the fly"; approved: free remake button, automatic name stripping, problem desk with remakes up
 * to 1,100 credits each and automatic checks on every talking video).
 *
 * 1. No name stripping: checked 2026-12-26, the only place the AI maker's name appears in a delivered video is its signed
 *    C2PA "content credentials" label (the uuid box), which tells TikTok, Instagram and others the video is AI-generated.
 *    Changing it would break that label and remove the AI disclosure, so customer videos keep it untouched.
 * 2. Free redo only when the checking tool registers a problem (Joseph, 2026-12-26: "only honor a redo if the system flags
 *    that something with the video is off ... if not redo is rejected with the note why"). There is no customer remake
 *    button: the person taps "Something's wrong?", the hourly check runs tools/video-qa/qa.py, and only a FAIL leads to a
 *    fix or a free remake; a PASS closes it as 'rejected' with a note on the creation saying what was checked.
 * 3. The desk (studio-data/desk.json): every finished talking video is added for an automatic check ('auto'), and anything a
 *    person reports with "Something's wrong?" is added as 'customer' (the owner gets an email). A scheduled Claude run
 *    (docs/spark-studio/problem-desk/RUNBOOK.md) checks each one with tools/video-qa/qa.py, fixes what it can (sound timing,
 *    captions), or remakes it, then puts the fixed file back on the person's creation and closes the entry. */
declare(strict_types=1);

const ST_DESK_WHY = ['lips' => 'Lips don\'t match the voice', 'face' => 'Face or body changed', 'words' => 'Wrong or missing words',
  'look' => 'Looks wrong (hands, room, glitches)', 'other' => 'Something else'];

/** A talking video the studio can check and remake: saved people (their voices) on a reference-to-video talking model. */
function st_is_talking(array $j): bool {
  if (($j['kind'] ?? '') !== 'video' || empty($j['chars'])) return false;
  $m = st_model((string)($j['tool'] ?? ''), (string)($j['model'] ?? ''));
  return ($m['in'] ?? '') === 'seedref';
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

/** Create a finished talking video again, free for the person (the studio pays the AI price). Only $by 'desk': the fixer run,
 *  after qa.py registered a problem, within the owner's per-fix limit. Returns ['ok' => true, 'job' => new job] or an error. */
/** One free redo per item (Joseph, 2026-12-26: "There is only one redo per item if the redo comes back not to their liking
 *  they have to pay for it again"). Used up once the item was fixed, redone or checked and turned down, and a redo never
 *  gets another one. */
function st_redo_used(array $j): bool {
  return !empty($j['remake_of']) || !empty($j['remade']) || !empty($j['fixed']) || !empty($j['desk_status']);
}
const ST_REDO_USED_NOTE = 'This creation already had its one free redo. To change it, use Fix it to create a new version.';
function st_remake(array $u, string $id, string $by): array {
  $orig = st_job($id);
  if (!$orig || $orig['uid'] !== $u['id']) return ['ok' => false, 'error' => 'Not found.'];
  if ($by !== 'desk') return ['ok' => false, 'error' => 'Free redos happen only after our check finds a problem.'];
  if (!st_is_talking($orig)) return ['ok' => false, 'error' => 'Not a talking video.'];
  if (st_redo_used($orig)) return ['ok' => false, 'error' => ST_REDO_USED_NOTE];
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
  st_locked('credits', function () use ($u, $j) { $x = st_user($u['id']); $x['jobs'][] = $j['id']; $x['jobs'] = array_slice($x['jobs'], -1000); st_save_user($x); });
  st_log('free remake', ['job' => $j['id'], 'of' => $orig['id'], 'by' => $by]);
  return ['ok' => true, 'job' => $j];
}

/** A finished job: talking videos go on the desk for the automatic check. */
function st_after_done(array $j): void {
  if (st_is_talking($j) && empty($j['demo']) && empty($j['remake_of'])) st_desk_add($j, 'auto');   // a redo gets no second free redo
}

/** Close a desk entry and leave the person a short note on their creation (shown under the video). */
function st_desk_close(string $id, string $status, string $line, string $note): bool {
  if (!st_desk_set($id, $status, $line)) return false;
  st_locked('job-' . $id, function () use ($id, $status, $note) { $j = st_job($id); if (!$j) return;
    $j['desk_note'] = mb_substr($note, 0, 400); $j['desk_status'] = $status; st_save_job($j); });
  return true;
}
/** "Something's wrong?" from the person who created it. */
function st_desk_report(array $u, string $id, string $why, string $note): array {
  $j = st_job($id);
  if (!$j || $j['uid'] !== $u['id'] || $j['status'] !== 'done') return ['ok' => false, 'error' => 'Not found.'];
  if (st_redo_used($j)) return ['ok' => false, 'error' => ST_REDO_USED_NOTE];
  if (!isset(ST_DESK_WHY[$why])) $why = 'other';
  $note = trim(mb_substr(preg_replace('/\s+/u', ' ', strip_tags($note)), 0, 400));
  st_desk_add($j, 'customer', $why, $note);
  $text = "A customer reported a problem with a creation.\n\nWhat: " . ST_DESK_WHY[$why] . "\nCreation: " . ST_SITE . '/m/' . basename((string)($j['file'] ?? '')) . "\nTool: {$j['tool']} / {$j['model']}\nNote: " . ($note !== '' ? $note : '(none)')
    . "\n\nIt is on the problem desk (admin page). The hourly check will look at it and fix it.";
  foreach ((array)st_config()['admin_emails'] as $to) st_mail((string)$to, 'Spark Studios: problem desk — ' . ST_DESK_WHY[$why], $text);
  st_log('desk report', ['job' => $id, 'why' => $why]);
  return ['ok' => true];
}
