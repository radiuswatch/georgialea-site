<?php
/* Spark Studios: the AI service calls this the moment a creation is finished (address <site>/hook, see .htaccess),
 * so the picture or video is saved and the person's list shows it at once, even if nobody is checking.
 * It only nudges st_advance(), which asks the AI service itself, so a fake call can't change anything. 2026-12-20. */
declare(strict_types=1);
require __DIR__ . '/lib.php';

$id = (string)($_GET['job'] ?? '');
if ($id === '' || !hash_equals(st_hook_key($id), (string)($_GET['k'] ?? ''))) { http_response_code(404); exit; }
// Answer straight away (the service only needs a 200), then save the result.
ignore_user_abort(true);
set_time_limit(300);
http_response_code(200);
header('Content-Type: application/json');
header('Content-Length: 11');
header('Connection: close');
echo '{"ok":true}';
while (ob_get_level()) ob_end_flush();
flush();
if (function_exists('fastcgi_finish_request')) fastcgi_finish_request();
for ($i = 0; $i < 3; $i++) {   // the job file may still be being saved for very fast creations
  $j = st_job($id);
  if ($j && $j['status'] === 'running') { if (st_advance($id)['status'] !== 'running') break; sleep(2); continue; }
  if ($j && $j['status'] !== 'new') break;
  sleep(2);
}
