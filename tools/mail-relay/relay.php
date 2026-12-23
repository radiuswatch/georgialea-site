#!/usr/local/bin/php -q
<?php
// Creator mail relay (Joseph, 2026-12-03). A cPanel "pipe" forwarder for <creator>@appplanetusa.com runs this with the email on stdin.
// Plain forwarders pass mail on unchanged, and Gmail silently drops forwarded mail from senders with strict DMARC (his tests from a
// Titan address never arrived, while TikTok/Shopify mail did). This re-sends it FROM the creator address (which this server is allowed
// to send for), with the original sender as Reply-To and a fresh Message-ID, so it always lands. The owner inbox is read from
// to.txt next to this file (server only, never in the repo). It always exits 0 so a sender never gets a bounce from us.
$dir = __DIR__; $log = fn(string $m) => @file_put_contents("$dir/relay.log", date('c') . " $m\n", FILE_APPEND);
try {
  $raw = stream_get_contents(STDIN); if ($raw === '' || $raw === false) exit(0);
  $to = trim((string)@file_get_contents("$dir/to.txt")); if (!filter_var($to, FILTER_VALIDATE_EMAIL)) { $log('no target'); exit(0); }
  $local = strtolower((string)(getenv('LOCAL_PART') ?: '')); $domain = strtolower((string)(getenv('DOMAIN') ?: 'appplanetusa.com'));
  if (!preg_match('/^[a-z0-9._-]{1,40}$/', $local)) $local = 'catlovers';
  $me = "$local@$domain";
  $names = ['catlovers' => 'Cat Lovers', 'catlovershq' => 'Cat Lovers', 'doglovers' => 'Dog Lovers', 'studio' => 'Spark Studios'];
  $brand = $names[$local] ?? ucfirst($local);
  $p = preg_split('/\r?\n\r?\n/', $raw, 2); $head = $p[0]; $body = $p[1] ?? '';
  $lines = preg_split('/\r?\n(?![ \t])/', $head);   // unfold: one entry per header
  $keep = []; $from = ''; $reply = '';
  foreach ($lines as $l) {
    if (!preg_match('/^([!-9;-~]+):\s?(.*)$/s', $l, $m)) continue;
    $k = strtolower($m[1]);
    if ($k === 'x-relayed-by') exit(0);   // loop guard
    if ($k === 'from') { $from = $m[2]; continue; }
    if ($k === 'reply-to') { $reply = $m[2]; continue; }
    if (in_array($k, ['subject', 'date', 'mime-version', 'content-type', 'content-transfer-encoding', 'in-reply-to', 'references', 'cc'], true)) $keep[] = $l;
  }
  $fromName = trim(preg_replace('/\s*<[^>]*>\s*$/', '', $from), " \"'"); if ($fromName === '' || str_contains($fromName, '@')) $fromName = trim(preg_replace('/^.*<|>.*$/', '', $from));
  $fromName = preg_replace('/[\r\n"<>]/', '', $fromName ?: 'Someone');
  $hdr = 'From: "' . $fromName . ' via ' . $brand . '" <' . $me . ">\r\n" . 'Reply-To: ' . ($reply ?: $from ?: $me) . "\r\n" . "To: $to\r\n"
    . 'Message-ID: <' . bin2hex(random_bytes(12)) . '@' . $domain . ">\r\n" . "X-Relayed-By: appplanetusa-relay\r\nX-Original-To: $me\r\n" . implode("\r\n", $keep);
  if (!preg_grep('/^subject:/i', $keep)) $hdr .= "\r\nSubject: (no subject)";
  $sm = @popen('/usr/sbin/sendmail -i -f ' . escapeshellarg($me) . ' ' . escapeshellarg($to), 'w');
  if (!$sm) { $log("sendmail failed for $me"); exit(0); }
  fwrite($sm, $hdr . "\r\n\r\n" . $body); $rc = pclose($sm);
  $log("relayed to owner for $me rc=$rc from=" . substr(preg_replace('/[^\x20-\x7e]/', '', $fromName), 0, 40));
} catch (Throwable $e) { $log('error ' . $e->getMessage()); }
exit(0);
