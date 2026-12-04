<?php
// Test stand-in for portal/lib.php: same function names, data in $CJ_TEST_HOME, emails written to a file.
const PORTAL_NOTIFY = 'owner@example.test';
function pd_dir(): string { return getenv('CJ_TEST_HOME'); }
function norm_email($e): string { $e = strtolower(trim((string)$e)); return filter_var($e, FILTER_VALIDATE_EMAIL) ? $e : ''; }
function store_read(string $n): array { $j = json_decode((string)@file_get_contents(pd_dir() . "/$n.json"), true); return is_array($j) ? $j : []; }
function store_update(string $n, callable $fn) { $d = store_read($n); $r = $fn($d); file_put_contents(pd_dir() . "/$n.json", json_encode($d, JSON_PRETTY_PRINT)); return $r; }
function send_mail_text(string $to, string $subject, string $body, string $replyTo = '', string $fromName = ''): bool {
  file_put_contents(pd_dir() . '/mail.txt', "TO: $to\nSUBJECT: $subject\n$body\n-----\n", FILE_APPEND); return true; }
