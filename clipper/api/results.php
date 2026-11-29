<?php
// Results wall (2026-11-29). See cn_wall_* in admin/lib.php.
// GET                 → {ok, items:[…]} approved results for the home page (empty until at least CN_WALL_MIN are approved)
// POST action=submit  → a signed-in member sends their result for review {name, handle, platform, quote, views, earned, link, consent}
declare(strict_types=1);
require __DIR__ . '/../admin/lib.php';
try {
  if ($_SERVER['REQUEST_METHOD'] === 'GET') { header('Cache-Control: public, max-age=300'); echo json_encode(['ok' => true, 'items' => cn_wall_public()]); exit; }
  header('Cache-Control: no-store');
  if ($_SERVER['REQUEST_METHOD'] !== 'POST' || !cn_same_origin()) cn_json_out(['ok' => false, 'error' => 'bad request'], 400);
  $m = cn_current_member();
  if (!$m || empty($m['email'])) cn_json_out(['ok' => false, 'error' => 'Please sign in first.'], 401);
  $in = json_decode((string)file_get_contents('php://input'), true) ?: [];
  if (($in['action'] ?? '') !== 'submit') cn_json_out(['ok' => false, 'error' => 'Unknown action.'], 400);
  if (!cn_rate_ok('wall:' . strtolower($m['email']), 5)) cn_json_out(['ok' => false, 'error' => 'Thanks! You’ve sent a few already. Try again later.'], 429);
  [$row, $err] = cn_wall_row($in);
  if (!$row) cn_json_out(['ok' => false, 'error' => $err], 422);
  $em = strtolower((string)$m['email']);
  $ok = cn_wall_update(function (array &$l) use ($row, $em) {
    $mine = count(array_filter($l, fn($r) => ($r['email'] ?? '') === $em && ($r['status'] ?? '') === 'pending'));
    if ($mine >= 3) return false;
    $l[] = $row + ['id' => 'w' . bin2hex(random_bytes(6)), 'email' => $em, 'source' => 'member', 'status' => 'pending', 'created' => time()];
    return true;
  });
  if (!$ok) cn_json_out(['ok' => false, 'error' => 'You have 3 results waiting for review already. We’ll look at those first.'], 422);
  foreach (cn_admin_emails() as $to) cn_send_mail($to, 'New ClipNow result to review', $row['name'] . ($row['handle'] ? ' (' . $row['handle'] . ')' : '') . " sent a result for the website:\n\n\"" . $row['quote'] . "\"\n\nApprove or hide it in Admin → Results wall: " . CN_SITE . '/admin/?view=wall', 'Open Admin');
  cn_json_out(['ok' => true]);
} catch (Throwable $e) {
  cn_json_out(['ok' => false, 'error' => 'Something went wrong. Please try again.'], 500);
}
