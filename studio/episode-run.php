<?php
/* Episode builder background process (see episode.php). Started by the studio with: php episode-run.php <job id>.
 * Never runs from the web: the folder's .htaccess blocks it and it stops if not started from the command line. */
if (PHP_SAPI !== 'cli' || !isset($argv[1]) || !preg_match('/^[A-Za-z0-9_-]{8,24}$/', $argv[1])) { http_response_code(404); exit; }
require __DIR__ . '/lib.php';
set_time_limit(0);
$id = $argv[1];
try {
  if (($argv[2] ?? '') === 'upload') st_up_process($id);
  elseif (($argv[2] ?? '') === 'rocket') st_rk_build($id);   // Rocket Ads (rocket.php)   // a person's own video or song (episode.php, "Your own uploads")
  else st_ep_build($id);
} catch (Throwable $e) {
  if (($argv[2] ?? '') === 'rocket') st_write(st_dir('rk/' . $id) . '/status.json', ['state' => 'failed', 'step' => 'Failed', 'error' => mb_substr($e->getMessage(), 0, 700), 't' => time()]);
  else st_ep_status($id, ['state' => 'failed', 'step' => 'Failed', 'error' => mb_substr($e->getMessage(), 0, 700)]);
}
