<?php
/* Tips emails for new Spark Studios accounts (beginner review, 2026-12-22).
 * Run once a day by the server's schedule:  php followup.php        (add --dry to list who would get what, sending nothing)
 * Sends tip 1, 3 and 7 days after an account is made, each once (kept in the account as "tips"), only within 3 days of
 * its due day so old accounts are never flooded. Every email has an unsubscribe link; on the web this file only handles
 * that link: followup.php?u=<account>&k=<key> turns the tips off ("no_tips").
 * Also sends one "How did we do?" email the day after an account's first finished creation (see below). */
declare(strict_types=1);
require __DIR__ . '/lib.php';

function fu_key(string $uid): string { return st_hook_key('tips:' . $uid); }

if (PHP_SAPI !== 'cli') {
  header('Content-Type: text/html; charset=UTF-8'); header('Cache-Control: no-store');
  $uid = preg_replace('/[^A-Za-z0-9]/', '', (string)($_GET['u'] ?? '')); $k = (string)($_GET['k'] ?? '');
  $ok = $uid !== '' && hash_equals(fu_key($uid), $k) && st_user($uid);
  if ($ok) st_locked('credits', function () use ($uid) { $u = st_user($uid); if ($u) { $u['no_tips'] = date('c'); st_save_user($u); } });
  if ($ok) st_log('tips unsubscribed');
  $msg = $ok ? "You're unsubscribed. We won't send you any more tips emails. You'll still get sign-in codes and receipts."
             : 'That link did not work. Please use the link from your latest email, or contact us from the Help page.';
  echo '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">'
     . '<title>Spark Studios</title><body style="margin:0;background:#F7F8FC;font:18px/1.6 Arial,sans-serif;color:#0F172A">'
     . '<div style="max-width:560px;margin:60px auto;padding:0 16px"><h1 style="font-size:28px">Spark Studios</h1><p>' . htmlspecialchars($msg)
     . '</p><p><a href="' . ST_SITE . '/" style="color:#2563EB">Back to the studio</a></p></div></body>';
  exit;
}

$dry = in_array('--dry', $argv, true);
$TIPS = [
  1 => ['3 easy things to create first', [
        'Welcome to Spark Studios! Not sure where to start? Open the studio and tap <b>Start here</b>. Pick what you want and we set everything up:',
        '<b>A picture from your words</b>, from 5¢: describe a scene the way you\'d tell a friend.',
        '<b>Bring a photo to life</b>, from 70¢: add any photo and it becomes a short moving video.',
        '<b>A talking photo</b>, from $2.45: a face photo says your message out loud. Great for birthdays.',
        'You always see the price before anything is created, and if a creation fails, your credits come back automatically.'],
        'Open Start here', '/#create'],
  3 => ['How to get better results', [
        'Three quick tips for much better results:',
        '<b>1. Say who, where and the feeling.</b> "A golden retriever puppy in a red scarf, playing in the snow, cozy and bright" beats "a dog".',
        '<b>2. Pick the size for where you\'ll post it.</b> Tall for TikTok, Reels and Shorts. Square for Instagram and Facebook posts. Wide for YouTube.',
        '<b>3. Use Fix it.</b> Under every result, tap <b>Fix it</b> and pick what\'s wrong, like "Faces or hands look wrong". We set up a new try for you.'],
        'Create something now', '/#create'],
  7 => ['Ideas people love creating', [
        'Looking for your next idea? These are favorites:',
        '<b>A birthday video</b> with cake, candles and confetti, and their name in it.',
        '<b>A product photo</b> on a clean, pro background, ready for your shop or ads.',
        '<b>Your pet as a cartoon</b>: a cute 3D movie character from one photo.',
        '<b>A kids\' book or coloring book</b>, ready to print or sell on Amazon.',
        'Your credits never expire, so create something whenever you\'re ready.'],
        'See all the ideas', '/#create'],
];

function fu_send(array $u, int $day, array $t): bool {
  [$subject, $lines, $btn, $path] = $t;
  $unsub = ST_SITE . '/followup.php?u=' . rawurlencode($u['id']) . '&k=' . fu_key($u['id']);
  $url = ST_SITE . $path;
  $html = '<div style="font-family:Arial,sans-serif;font-size:16px;line-height:1.6;color:#0F172A;max-width:560px">'
    . '<p style="font-size:20px;font-weight:700;margin:0 0 12px">Spark Studios</p>';
  foreach ($lines as $l) $html .= '<p style="margin:0 0 12px">' . $l . '</p>';
  $html .= '<p style="margin:20px 0"><a href="' . $url . '" style="background:#2563EB;color:#fff;text-decoration:none;font-weight:700;padding:12px 20px;border-radius:10px;display:inline-block">'
    . htmlspecialchars($btn) . '</a></p><p style="color:#64748B;font-size:13px;margin-top:28px">You\'re getting this because you created a Spark Studios account. '
    . '<a href="' . $unsub . '" style="color:#64748B">Unsubscribe from tips</a></p></div>';
  $text = "Spark Studios\n\n" . implode("\n\n", array_map(fn($l) => html_entity_decode(strip_tags($l), ENT_QUOTES), $lines))
    . "\n\n$btn: $url\n\nUnsubscribe from tips: $unsub\n";
  return st_mail($u['email'], $subject, $text, $html);
}

/* "How did we do?" (Joseph, 2026-12-24): once, the day after an account's first finished creation, ask for one sentence we
 * may share. Replies go to our inbox; a quote goes on the site only if the person says yes. Not sent to our own or review accounts. */
function fu_first_done(array $u): int {
  $t = 0;
  foreach ((array)($u['jobs'] ?? []) as $id) {
    if (!is_string($id) || !preg_match('/^[A-Za-z0-9]+$/', $id)) continue;
    $j = st_read(st_dir('jobs') . "/$id.json", []);
    if (($j['status'] ?? '') !== 'done' || !empty($j['demo'])) continue;
    $w = strtotime((string)($j['finished'] ?? $j['created'] ?? '')) ?: 0;
    if ($w && (!$t || $w < $t)) $t = $w;
  }
  return $t;
}
$REVIEW = ['How did we do?', [
  'Thank you for trying Spark Studios! We\'re a small team and we read every reply.',
  '<b>How was it?</b> Just hit reply and tell us in a sentence or two what you created and what you thought, good or bad.',
  'If you\'re happy for us to share your words on our website, add <b>"Yes, you can share it"</b> and the first name you\'d like us to use. We never share anything without your OK.'],
  'Create something new', '/#create'];
$sent = 0; $now = time();
$own = array_map('strtolower', (array)(st_config()['admin_emails'] ?? []));
foreach (glob(st_dir('users') . '/*.json') ?: [] as $f) {
  $u = st_read($f, []);
  if (empty($u['id']) || empty($u['email']) || !empty($u['no_tips']) || !empty($u['review_asked'])) continue;
  $em = strtolower((string)$u['email']);
  if (in_array($em, $own, true) || str_ends_with($em, '@sparkstudiosai.com') || !empty($u['review_credits'])) continue;
  $first = fu_first_done($u);
  if (!$first || $now - $first < 20 * 3600 || $now - $first > 30 * 86400) continue;
  if ($dry) { echo "would ask account {$u['id']} for a review\n"; continue; }
  if (!fu_send($u, 0, $REVIEW)) { st_log('review email failed'); continue; }
  st_locked('credits', function () use ($u) { $x = st_user($u['id']); if ($x) { $x['review_asked'] = date('c'); st_save_user($x); } });
  $u['review_asked'] = 1; $sent++;
}

foreach (glob(st_dir('users') . '/*.json') ?: [] as $f) {
  $u = st_read($f, []);
  if (empty($u['id']) || empty($u['email']) || !empty($u['no_tips']) || empty($u['created']) || !empty($u['review_asked']) && date('Y-m-d', strtotime((string)$u['review_asked'])) === date('Y-m-d')) continue;
  $age = ($now - strtotime((string)$u['created'])) / 86400;
  foreach ($TIPS as $day => $t) {
    if ($age < $day || $age >= $day + 3 || in_array($day, $u['tips'] ?? [], true)) continue;
    if ($dry) { echo "would send day $day to account {$u['id']}\n"; break; }
    if (!fu_send($u, $day, $t)) { st_log('tips email failed', ['day' => $day]); break; }
    st_locked('credits', function () use ($u, $day) { $x = st_user($u['id']); if ($x) { $x['tips'] = array_values(array_unique(array_merge($x['tips'] ?? [], [$day]))); st_save_user($x); } });
    $sent++; break;   // at most one tip per account per run
  }
}
if ($sent) st_log('tips emails sent', ['count' => $sent]);
echo ($dry ? 'dry run' : "sent $sent") . "\n";
