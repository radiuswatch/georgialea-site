<?php
/* Private cloud archive (Cloudflare R2 bucket "server-archive", no public address). Joseph, 2026-12-26: "I want to save a
 * copy of everything not just delete it and a nightly clean up would be great". Uses the studio's R2 key (studio config);
 * a file is only ever deleted from the server after its archive copy is confirmed (same size). */
const AR_BUCKET = 'server-archive';
const AR_CONFIG = '/home1/thrypjmy/studio-data/config.json';

function ar_keys(): array {
  static $c = null;
  if ($c === null) { $c = json_decode((string)@file_get_contents(AR_CONFIG), true) ?: []; }
  return $c;
}

function ar_call(string $method, string $name, string $file = '', $out = null): array {
  $c = ar_keys();
  foreach (['r2_account', 'r2_key', 'r2_secret'] as $k) if (trim((string)($c[$k] ?? '')) === '') return [0, [], 'no key'];
  $host = $c['r2_account'] . '.r2.cloudflarestorage.com';
  $path = '/' . AR_BUCKET . '/' . implode('/', array_map('rawurlencode', explode('/', $name)));
  $t = time(); $amz = gmdate('Ymd\THis\Z', $t); $day = gmdate('Ymd', $t); $pay = 'UNSIGNED-PAYLOAD';
  $canon = "$method\n$path\n\nhost:$host\nx-amz-content-sha256:$pay\nx-amz-date:$amz\n\nhost;x-amz-content-sha256;x-amz-date\n$pay";
  $scope = "$day/auto/s3/aws4_request";
  $k = hash_hmac('sha256', 'aws4_request', hash_hmac('sha256', 's3', hash_hmac('sha256', 'auto', hash_hmac('sha256', $day, 'AWS4' . $c['r2_secret'], true), true), true), true);
  $sig = hash_hmac('sha256', "AWS4-HMAC-SHA256\n$amz\n$scope\n" . hash('sha256', $canon), $k);
  $hdr = ['x-amz-date: ' . $amz, 'x-amz-content-sha256: ' . $pay,
    'Authorization: AWS4-HMAC-SHA256 Credential=' . $c['r2_key'] . "/$scope, SignedHeaders=host;x-amz-content-sha256;x-amz-date, Signature=$sig"];
  $ch = curl_init("https://$host$path"); $got = [];
  curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 900, CURLOPT_CUSTOMREQUEST => $method,
    CURLOPT_HEADERFUNCTION => function ($ch, $h) use (&$got) { $p = explode(':', $h, 2); if (count($p) === 2) $got[strtolower(trim($p[0]))] = trim($p[1]); return strlen($h); }]);
  if ($method === 'HEAD') curl_setopt($ch, CURLOPT_NOBODY, true);
  if ($out) curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => false, CURLOPT_FILE => $out]);
  $fh = null;
  if ($method === 'PUT') { $fh = fopen($file, 'rb'); $hdr[] = 'Content-Type: application/octet-stream';
    curl_setopt_array($ch, [CURLOPT_UPLOAD => true, CURLOPT_INFILE => $fh, CURLOPT_INFILESIZE => filesize($file)]); }
  curl_setopt($ch, CURLOPT_HTTPHEADER, $hdr);
  $body = (string)curl_exec($ch); $code = (int)curl_getinfo($ch, CURLINFO_RESPONSE_CODE);
  curl_close($ch); if ($fh) fclose($fh);
  return [$code, $got, $body];
}
/** Upload $file as $name and confirm the archive holds the same number of bytes. */
function ar_save(string $file, string $name): bool {
  $n = filesize($file);
  $h = ar_call('HEAD', $name);
  if ($h[0] === 200 && (int)($h[1]['content-length'] ?? -1) === $n) return true;   // already archived
  for ($i = 0; $i < 2; $i++) {
    $p = ar_call('PUT', $name, $file);
    if ($p[0] === 200) { $h = ar_call('HEAD', $name); if ($h[0] === 200 && (int)($h[1]['content-length'] ?? -1) === $n) return true; }
  }
  return false;
}
/** Bring an archived file back to $dest (used when an archived video is booked again). True when it is back whole. */
function ar_restore(string $name, string $dest): bool {
  $h = ar_call('HEAD', $name); if ($h[0] !== 200) return false;
  $want = (int)($h[1]['content-length'] ?? -1); $tmp = $dest . '.restore';
  $fh = fopen($tmp, 'wb'); if (!$fh) return false;
  $r = ar_call('GET', $name, '', $fh); fclose($fh);
  if ($r[0] === 200 && filesize($tmp) === $want) return rename($tmp, $dest);
  @unlink($tmp); return false;
}
