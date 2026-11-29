<?php
// Whop & other outside campaigns (2026-11-29). Clipping campaigns that live on Whop (Content Rewards) or anywhere else
// can't be joined or submitted through an API, so members save each one here once: link, pay per 1,000 views,
// required tags and allowed platforms. ClipNow then adds the tags in the Studio, tags the posts in My stats with the
// campaign's rate, checks the platform before posting, and gives each published clip a "Submit on Whop" button.
//
// GET                       → the member's outside campaigns
// POST action=save          → {id?, title, url, rate, tags, platforms[], rules}
// POST action=delete        → {id}
declare(strict_types=1);
require __DIR__ . '/../admin/lib.php';
header('Cache-Control: no-store');

const OC_MAX = 50;
const OC_PLATFORMS = ['tiktok', 'youtube', 'instagram', 'facebook', 'x', 'snapchat'];

function oc_file(array $m): string { return cn_dir('outside-campaigns') . '/' . hash('sha256', cn_data_id($m)) . '.json'; }
/** The member's outside campaigns, newest first. */
function oc_list(array $m): array { $l = cn_json_file(oc_file($m), []); usort($l, fn($a, $b) => $b['created'] <=> $a['created']); return array_values($l); }
function oc_clean(string $s, int $max): string { return mb_substr(trim(preg_replace('/\s+/u', ' ', $s)), 0, $max); }
/** Where a campaign link points: 'whop' for whop.com links, otherwise 'other'. */
function oc_source(string $url): string { $h = strtolower((string)parse_url($url, PHP_URL_HOST)); return ($h === 'whop.com' || str_ends_with($h, '.whop.com')) ? 'whop' : 'other'; }

try {
  $m = cn_current_member();
  if (!$m || cn_data_id($m) === '') cn_json_out(['ok' => false, 'error' => 'Please sign in with your ClipNow plan.'], 401);
  if ($_SERVER['REQUEST_METHOD'] === 'GET') cn_json_out(['ok' => true, 'campaigns' => oc_list($m), 'platforms' => OC_PLATFORMS]);
  if ($_SERVER['REQUEST_METHOD'] !== 'POST' || !cn_same_origin()) cn_json_out(['ok' => false, 'error' => 'bad request'], 400);
  if (!cn_rate_ok('outside:' . cn_data_id($m), 60)) cn_json_out(['ok' => false, 'error' => 'Too many changes. Wait a few minutes.'], 429);
  $in = json_decode((string)file_get_contents('php://input'), true) ?: [];
  $act = (string)($in['action'] ?? '');
  $f = oc_file($m);
  $h = cn_lock_open($f);
  try {
    $list = cn_json_file($f, []);
    if ($act === 'save') {
      $title = oc_clean((string)($in['title'] ?? ''), 80);
      $url = trim((string)($in['url'] ?? ''));
      $rate = (int)round((float)str_replace([',', '$'], '', (string)($in['rate'] ?? '0')) * 100);
      $tags = oc_clean((string)($in['tags'] ?? ''), 300);
      $rules = mb_substr(trim((string)($in['rules'] ?? '')), 0, 1500);
      $plats = array_values(array_intersect(OC_PLATFORMS, array_map('strval', (array)($in['platforms'] ?? []))));
      if ($title === '') cn_json_out(['ok' => false, 'error' => 'Give the campaign a name (for example the creator or show).'], 422);
      if (!preg_match('~^https://[^\s<>"]+$~i', $url) || !filter_var($url, FILTER_VALIDATE_URL)) cn_json_out(['ok' => false, 'error' => 'Paste the campaign link (it starts with https://).'], 422);
      if ($rate < 1 || $rate > 100000) cn_json_out(['ok' => false, 'error' => 'Enter what the campaign pays per 1,000 views (for example 1.50).'], 422);
      $id = (string)($in['id'] ?? '');
      $row = ['title' => $title, 'url' => $url, 'source' => oc_source($url), 'rate_cents' => $rate, 'tags' => $tags, 'platforms' => $plats, 'rules' => $rules, 'updated' => time()];
      $found = false;
      foreach ($list as &$c) if ($id !== '' && $c['id'] === $id) { $c = $row + $c; $found = true; }
      unset($c);
      if (!$found) {
        if (count($list) >= OC_MAX) cn_json_out(['ok' => false, 'error' => 'You can keep up to ' . OC_MAX . ' outside campaigns. Delete an old one first.'], 422);
        $list[] = $row + ['id' => 'o' . bin2hex(random_bytes(6)), 'created' => time()];
      }
    } elseif ($act === 'delete') {
      $id = (string)($in['id'] ?? '');
      $list = array_values(array_filter($list, fn($c) => $c['id'] !== $id));
    } else cn_json_out(['ok' => false, 'error' => 'Unknown action.'], 400);
    file_put_contents($f, json_encode(array_values($list), JSON_UNESCAPED_SLASHES), LOCK_EX); @chmod($f, 0600);
  } finally { cn_lock_close($h); }
  cn_json_out(['ok' => true, 'campaigns' => oc_list($m)]);
} catch (Throwable $e) {
  cn_json_out(['ok' => false, 'error' => 'Something went wrong. Please try again.'], 500);
}
