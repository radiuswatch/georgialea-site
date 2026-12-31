<?php
// Home Screen manifest for one order page (push notifications on iPhone need the page saved to the Home Screen and opened from there).
declare(strict_types=1);
require __DIR__ . '/lib.php';
header('Content-Type: application/manifest+json; charset=utf-8');
header('X-Robots-Tag: noindex, nofollow');
$key = clean_key((string)($_GET['k'] ?? '')); $o = $key !== '' ? load_order($key) : null;
$first = $o ? (string)($o['child']['name'] ?? '') : '';
echo json_encode([
  'name' => $first !== '' ? "$first's Emma and Bailey Movie" : 'Emma and Bailey Movie',
  'short_name' => $first !== '' ? mb_substr("$first's movie", 0, 18) : 'Emma and Bailey',
  'id' => $o ? "p.php?k=$key" : './', 'start_url' => $o ? "p.php?k=$key" : './', 'scope' => './', 'display' => 'standalone',
  'background_color' => '#fbf6ec', 'theme_color' => '#fbf6ec',
  'icons' => [['src' => 'img/icon-home-180.png', 'sizes' => '180x180', 'type' => 'image/png'],
              ['src' => 'img/icon-home-192.png', 'sizes' => '192x192', 'type' => 'image/png'],
              ['src' => 'img/icon-home-512.png', 'sizes' => '512x512', 'type' => 'image/png']],
], JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE);
