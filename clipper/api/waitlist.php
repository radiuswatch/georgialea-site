<?php
// Launch list for the coming-soon page.
// POST {email} → saves the email (once) so the owner can tell everyone when ClipNow opens.
declare(strict_types=1);
require __DIR__ . '/../admin/lib.php';
header('Cache-Control: no-store');

try {
  if ($_SERVER['REQUEST_METHOD'] !== 'POST' || !cn_same_origin()) cn_json_out(['ok' => false, 'error' => 'bad request'], 400);
  $in = json_decode((string)file_get_contents('php://input'), true) ?: [];
  $email = strtolower(trim((string)($in['email'] ?? '')));
  if (strlen($email) > 120 || !filter_var($email, FILTER_VALIDATE_EMAIL)) cn_json_out(['ok' => false, 'error' => 'Enter a valid email address.'], 422);
  if (!cn_rate_ok('waitlist:' . ($_SERVER['REMOTE_ADDR'] ?? ''), 10)) cn_json_out(['ok' => false, 'error' => 'Too many tries. Please wait a few minutes.'], 429);
  if (!cn_site_cap_ok('waitlist-hour', 5000)) cn_json_out(['ok' => false, 'error' => 'Lots of sign-ups right now. Please try again in a few minutes.'], 429);
  // Load (2026-12-01): one small marker file per email (created atomically) plus a line appended to
  // waitlist.jsonl, instead of rewriting the whole list under one lock on every sign-up.
  $already = isset(cn_read('waitlist.json', [])[$email]);   // the older list (read only)
  if (!$already) {
    $mk = @fopen(cn_dir('waitlist') . '/' . hash('sha256', $email), 'x');
    if ($mk === false) $already = true;
    else {
      fclose($mk);
      $wf = CN_DATA . '/waitlist.jsonl';
      if (!is_file($wf) || filesize($wf) < 8000000)   // ~100,000 entries: the file can't grow forever
        file_put_contents($wf, json_encode(['e' => $email, 't' => time()]) . "\n", FILE_APPEND | LOCK_EX);
    }
  }
  cn_json_out(['ok' => true, 'already' => $already]);
} catch (Throwable $e) {
  cn_json_out(['ok' => false, 'error' => 'Something went wrong. Please try again.'], 500);
}
