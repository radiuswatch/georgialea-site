<?php
/* A shared link /m/<file> whose file was moved to cloud storage (see st_offload in lib.php): send the browser there.
   m/.htaccess sends here only when the file is not in m/. */
declare(strict_types=1);
require __DIR__ . '/lib.php';
$f = basename((string)($_GET['f'] ?? ''));
if ($f !== '' && preg_match('/^[A-Za-z0-9._-]+$/', $f) && isset(st_r2_index()[$f]) && st_r2()) {
  header('Cache-Control: public, max-age=86400');
  header('Location: ' . rtrim(st_config()['r2_public'], '/') . '/' . rawurlencode($f), true, 302);
  exit;
}
http_response_code(404);
header('Content-Type: text/plain');
echo 'Not found';
