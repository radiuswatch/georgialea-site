<?php
/* "Contact us" form (Joseph, 2026-12-22: never show an email address on a site; always "Contact us" with a form behind it).
 * POST {name, email, msg, hp, page}: saves the message to studio-data/messages.jsonl and emails it to the studio's admin
 * address(es) from config.json (admin_emails), with the sender's address in the text so the owner can reply. Answers JSON. */
declare(strict_types=1);
require __DIR__ . '/lib.php';
header('Cache-Control: no-store');
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') st_json(['ok' => false, 'error' => 'Please use the form.'], 405);
$in = json_decode((string)file_get_contents('php://input', false, null, 0, 12000), true);
if (!is_array($in)) st_json(['ok' => false, 'error' => 'Please try again.'], 400);
if (trim((string)($in['hp'] ?? '')) !== '') st_json(['ok' => true]);   // hidden bot field filled: say thanks, keep nothing
// "Report a creation" (Joseph's safety list, 2026-12-23): anyone can report a shared link; no name or email needed.
if (($in['kind'] ?? '') === 'report') {
  $link = trim((string)($in['link'] ?? ''));
  $why = substr(preg_replace('/[^a-z_]/', '', (string)($in['why'] ?? '')), 0, 20);
  $more = mb_substr(trim(str_replace("\r", '', (string)($in['msg'] ?? ''))), 0, 2000);
  $from = strtolower(trim((string)($in['email'] ?? '')));
  if ($from !== '' && !filter_var($from, FILTER_VALIDATE_EMAIL)) st_json(['ok' => false, 'error' => 'Please check your email address, or leave it empty.'], 400);
  if (!preg_match('~[?&]id=([A-Za-z0-9_-]{8,40})~', $link, $m) && !preg_match('~/m/([A-Za-z0-9_-]{8,40})[^/]*$~', $link, $m) && !preg_match('/^([A-Za-z0-9_-]{8,40})$/', $link, $m))
    st_json(['ok' => false, 'error' => 'Please paste the link to the creation.'], 400);
  if (!st_rate_ok('report:' . st_ip(), 6, 3600)) st_json(['ok' => false, 'error' => 'Too many reports. Please wait a little and try again.'], 429);
  $id = $m[1]; $j = st_job($id);
  $reasons = ['sexual' => 'Sexual or nude', 'child' => 'Involves a child', 'person' => 'Uses my photo or likeness without permission',
    'hate' => 'Hate or harassment', 'violence' => 'Violence or gore', 'copyright' => 'Copies my work or brand', 'other' => 'Something else'];
  @file_put_contents(ST_DATA . '/reports.jsonl', json_encode(['t' => date('c'), 'id' => $id, 'found' => (bool)$j, 'why' => $why, 'msg' => $more,
    'email' => $from, 'ip' => hash('sha256', st_ip())], JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE) . "\n", FILE_APPEND | LOCK_EX);
  $text = "Someone reported a creation on Spark Studios.\n\nReason: " . ($reasons[$why] ?? 'Not given') . "\nCreation: " . $link
    . ($j ? "\nMade with: " . ($j['tool'] ?? '') . "\nRequest: " . mb_substr((string)($j['prompt'] ?? ''), 0, 400) : "\n(No creation with that id was found.)")
    . ($more !== '' ? "\n\nWhat they said:\n$more" : '') . ($from !== '' ? "\n\nReply to $from to answer." : '')
    . "\n\nTo take it down, paste the link into \"Take down a creation\" on the studio admin page.";
  foreach ((array)st_config()['admin_emails'] as $to) st_mail((string)$to, 'Spark Studios: a creation was reported' . ($why === 'child' ? ' (URGENT)' : ''), $text);
  st_log('creation reported', ['why' => $why]);
  st_json(['ok' => true]);
}
$name = trim(preg_replace('/\s+/', ' ', (string)($in['name'] ?? '')));
$email = strtolower(trim((string)($in['email'] ?? '')));
$msg = trim(str_replace("\r", '', (string)($in['msg'] ?? '')));
$page = substr(preg_replace('/[^a-z0-9 ._:\/-]/i', '', (string)($in['page'] ?? '')), 0, 60);
if ($name === '' || strlen($name) > 100) st_json(['ok' => false, 'error' => 'Please type your name.'], 400);
if (strlen($email) > 200 || !filter_var($email, FILTER_VALIDATE_EMAIL)) st_json(['ok' => false, 'error' => 'Please check your email address.'], 400);
if (mb_strlen($msg) < 5 || mb_strlen($msg) > 4000) st_json(['ok' => false, 'error' => 'Please type your message (up to 4,000 characters).'], 400);
if (!st_rate_ok('contact:' . st_ip(), 4, 3600)) st_json(['ok' => false, 'error' => 'Too many messages. Please wait a little and try again.'], 429);
@file_put_contents(ST_DATA . '/messages.jsonl', json_encode(['t' => date('c'), 'name' => $name, 'email' => $email, 'msg' => $msg, 'page' => $page],
  JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE) . "\n", FILE_APPEND | LOCK_EX);
$text = "New message from the Spark Studios contact form" . ($page !== '' ? " ($page)" : '') . ":\n\nName: $name\nEmail: $email\n\n$msg\n\nReply to $email to answer.";
foreach ((array)st_config()['admin_emails'] as $to) st_mail((string)$to, 'Spark Studios: message from ' . mb_substr($name, 0, 60), $text);
st_log('contact message');
st_json(['ok' => true]);
