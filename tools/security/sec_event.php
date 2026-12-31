<?php
/* Security event log shared by every site (Joseph, 2026-12-31: "Can I also get alerts if someone tries any of these attacks").
 * Server copy: /home1/thrypjmy/security/sec_event.php. Sites call it through a small wrapper that does nothing when the file
 * is missing (local tests). Each call adds one line to /home1/thrypjmy/security/events.log (outside the web folders, mode 600);
 * studio/sec-watch.php reads it every hour and emails the owner about anything serious.
 *   sec_event('movie', 'admin_key_bad', 'detail', 'high');   levels: info (counted in the daily report), high (alert email) */
declare(strict_types=1);
if (!function_exists('sec_event')) {
  function sec_event(string $site, string $kind, string $detail = '', string $level = 'info'): void {
    try {
      $dir = getenv('SEC_DIR') ?: '/home1/thrypjmy/security';
      if (!is_dir($dir)) return;
      $f = "$dir/events.log";
      $line = json_encode(['t' => time(), 'site' => substr($site, 0, 20), 'kind' => substr($kind, 0, 40), 'level' => $level === 'high' ? 'high' : 'info',
        'ip' => substr((string)($_SERVER['REMOTE_ADDR'] ?? 'cli'), 0, 45), 'path' => substr((string)strtok((string)($_SERVER['REQUEST_URI'] ?? ''), '?'), 0, 120),
        'ua' => substr((string)($_SERVER['HTTP_USER_AGENT'] ?? ''), 0, 80), 'detail' => mb_substr($detail, 0, 200)], JSON_UNESCAPED_SLASHES) . "\n";
      $new = !is_file($f);
      @file_put_contents($f, $line, FILE_APPEND | LOCK_EX);
      if ($new) @chmod($f, 0600);
    } catch (Throwable $e) { /* never break a page */ }
  }
}
