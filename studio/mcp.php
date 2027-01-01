<?php
/* Spark Studios connector for AI assistants (MCP), so people can create with their Spark Studios credits from
 * Claude, ChatGPT and other apps that take "custom connectors". Joseph, 2026-12-20.
 *
 *   Connector address:  <site>/mcp            (appplanetusa.com/studio/mcp, later sparkstudiosai.com/mcp)
 *   Sign-in (OAuth 2.1 with PKCE and app registration, as those apps expect):
 *     <site>/.well-known/oauth-protected-resource      what the connector is and who signs people in
 *     <site>/.well-known/oauth-authorization-server    sign-in addresses (also at /.well-known/openid-configuration)
 *     <site>/oauth/register   an app registers itself (gets a client id)
 *     <site>/oauth/authorize  the person signs in with their email code and taps Allow
 *     <site>/oauth/token      the app swaps the code (or a refresh token) for an access token
 *   Addresses without ".php" on purpose: the host's bot check stops servers at .php addresses (.htaccess maps them here).
 *
 * Safety: every creation needs `max_credits` (what the person agreed to spend); a connection can spend at most
 * mcp_daily_credits a day (config, default 2000); credits come off and failed creations are refunded exactly as on the site.
 * Saved characters (`characters` on create_image/create_video) use the same reference-picture method as the site.
 * Tokens are stored only as hashes in studio-data/oauth/. People see and disconnect apps on the studio page (api.php?a=apps). */
declare(strict_types=1);
require __DIR__ . '/lib.php';

const MCP_VERSIONS = ['2025-11-25', '2025-06-18', '2025-03-26', '2024-11-05'];
const MCP_ACCESS_TTL = 7 * 86400;
const MCP_REFRESH_TTL = 180 * 86400;

function mcp_out($data, int $code = 200, array $headers = []): never {
  http_response_code($code);
  header('Content-Type: application/json');
  header('Cache-Control: no-store');
  foreach ($headers as $h) header($h);
  echo json_encode($data, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE);
  exit;
}
function mcp_cors(): void {
  header('Access-Control-Allow-Origin: *');
  header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
  header('Access-Control-Allow-Headers: Authorization, Content-Type, Mcp-Protocol-Version, Mcp-Session-Id');
  header('Access-Control-Expose-Headers: WWW-Authenticate, Mcp-Session-Id');
}
function mcp_h($s): string { return htmlspecialchars((string)$s, ENT_QUOTES, 'UTF-8'); }
function mcp_file(string $kind, string $key): string { return st_dir('oauth') . '/' . $kind . '-' . hash('sha256', $key) . '.json'; }
function mcp_resource(): string { return ST_SITE . '/mcp'; }

mcp_cors();
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') { http_response_code(204); exit; }
$cfg = st_config();

/* ---------- discovery ---------- */
if (isset($_GET['wk'])) {
  if ($_GET['wk'] === 'oauth-protected-resource') mcp_out([
    'resource' => mcp_resource(), 'authorization_servers' => [ST_SITE], 'scopes_supported' => ['studio'],
    'bearer_methods_supported' => ['header'], 'resource_name' => ST_BRAND]);
  mcp_out([
    'issuer' => ST_SITE,
    'authorization_endpoint' => ST_SITE . '/oauth/authorize',
    'token_endpoint' => ST_SITE . '/oauth/token',
    'registration_endpoint' => ST_SITE . '/oauth/register',
    'response_types_supported' => ['code'], 'grant_types_supported' => ['authorization_code', 'refresh_token'],
    'code_challenge_methods_supported' => ['S256'], 'token_endpoint_auth_methods_supported' => ['none'],
    'scopes_supported' => ['studio'], 'subject_types_supported' => ['public'], 'id_token_signing_alg_values_supported' => ['RS256']]);
}

/* ---------- OAuth ---------- */
$o = (string)($_GET['oauth'] ?? '');
function oauth_err(string $err, string $desc, int $code = 400): never { mcp_out(['error' => $err, 'error_description' => $desc], $code); }
function oauth_redirect_ok(string $u): bool {
  // Browsers and PHP can read an odd address as two different sites, so only plain characters, no backslash and no
  // user@ part are allowed (security fix 2026-12-26). Checked when an app registers and again on the Allow page.
  if (!preg_match('/^[\x21-\x5B\x5D-\x7E]+$/D', $u)) return false;
  $p = parse_url($u);
  if (!$p || empty($p['scheme']) || isset($p['fragment']) || isset($p['user']) || isset($p['pass'])) return false;
  if (isset($p['host']) && !preg_match('/^([A-Za-z0-9._-]+|\[[0-9A-Fa-f:.]+\])$/D', $p['host'])) return false;
  if ($p['scheme'] === 'https') return !empty($p['host']);
  if ($p['scheme'] === 'http') return in_array($p['host'] ?? '', ['localhost', '127.0.0.1', '[::1]'], true);
  return (bool)preg_match('/^[a-z][a-z0-9+.-]*\.[a-z0-9+.-]+$/', $p['scheme']);   // app links like com.example.app:/callback
}
/** The known app every return address belongs to ('Claude', 'ChatGPT', ...), or '' when any of them is somewhere else. */
function mcp_verified(array $uris): string {
  $known = ['claude.ai' => 'Claude', 'claude.com' => 'Claude', 'chatgpt.com' => 'ChatGPT', 'chat.openai.com' => 'ChatGPT',
    'platform.openai.com' => 'ChatGPT', 'kimi.com' => 'Kimi', 'www.kimi.com' => 'Kimi'];
  $loc = ['localhost', '127.0.0.1', '[::1]'];   // Claude Code and other apps on the person's own computer
  $seen = '';
  foreach ($uris as $u) {
    $p = parse_url($u); $h = strtolower((string)($p['host'] ?? ''));
    if (($p['scheme'] ?? '') === 'http' && in_array($h, $loc, true)) { $n = 'App on this computer'; }
    elseif (($p['scheme'] ?? '') === 'https' && isset($known[$h])) { $n = $known[$h]; }
    else return '';
    if ($seen !== '' && $seen !== $n) return '';
    $seen = $n;
  }
  return $seen === 'App on this computer' ? '' : $seen;
}
function oauth_client(string $id): array { return $id === '' ? [] : st_read(mcp_file('client', $id), []); }

if ($o === 'register') {
  if ($_SERVER['REQUEST_METHOD'] !== 'POST') oauth_err('invalid_request', 'POST only', 405);
  if (!st_rate_ok('oauth-reg:' . st_ip(), 30, 3600)) oauth_err('invalid_request', 'Too many registrations. Try again later.', 429);
  $in = json_decode((string)file_get_contents('php://input'), true) ?: [];
  $uris = array_values(array_filter((array)($in['redirect_uris'] ?? []), 'is_string'));
  if (!$uris || count($uris) > 10) oauth_err('invalid_redirect_uri', 'redirect_uris is required');
  foreach ($uris as $u) if (strlen($u) > 500 || !oauth_redirect_ok($u)) oauth_err('invalid_redirect_uri', 'Not allowed: ' . $u);
  // A name like "Claude" or "ChatGPT" is only kept when every return address really belongs to that app (review 2026-12-25:
  // anyone could register "Claude" with their own address and trick a person into tapping Allow).
  $name = mb_substr(trim(preg_replace('/[\x00-\x1F\x7F]+/u', ' ', (string)($in['client_name'] ?? 'AI app'))), 0, 60) ?: 'AI app';
  $verified = mcp_verified($uris);
  if ($verified !== '') $name = $verified;
  elseif (preg_match('/claude|anthropic|chat\s*gpt|open\s*ai|spark\s*studio|kimi|moonshot|gemini|google|microsoft|copilot|cursor/i', $name)) $name = 'Unverified app';
  $c = ['client_id' => 'sc_' . st_id(18), 'client_name' => $name, 'verified' => $verified,
    'redirect_uris' => $uris, 'created' => time(), 'ip' => st_ip()];
  st_write(mcp_file('client', $c['client_id']), $c);
  st_log('mcp app registered', ['client' => $c['client_name']]);
  mcp_out(['client_id' => $c['client_id'], 'client_id_issued_at' => $c['created'], 'client_name' => $c['client_name'], 'redirect_uris' => $uris,
    'grant_types' => ['authorization_code', 'refresh_token'], 'response_types' => ['code'], 'token_endpoint_auth_method' => 'none'], 201);
}

if ($o === 'authorize') {
  header('Content-Type: text/html; charset=utf-8');
  header('X-Frame-Options: DENY');
  $q = $_SERVER['REQUEST_METHOD'] === 'POST' ? $_POST : $_GET;
  $client = oauth_client((string)($q['client_id'] ?? ''));
  $redirect = (string)($q['redirect_uri'] ?? '');
  $page = function (string $title, string $body) { ?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title><?= mcp_h($title) ?> · Spark Studios</title><link rel="icon" href="<?= mcp_h(ST_SITE) ?>/img/favicon.svg">
<style>:root{color-scheme:dark;--bg:#05070F;--card:#0F1629;--ink:#F1F5F9;--mut:#A8B3C7;--line:#26314A;--acc:#3B82F6}
@media (prefers-color-scheme:dark){:root{--bg:#0B1220;--card:#111A2E;--ink:#F1F5F9;--mut:#A8B3C7;--line:#2A3754}}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,Segoe UI,sans-serif;display:grid;place-items:center;min-height:100vh;padding:16px;box-sizing:border-box}
.c{background:var(--card);border:2px solid var(--acc);border-radius:18px;max-width:420px;width:100%;padding:26px;box-sizing:border-box}
h1{font-size:22px;margin:0 0 10px}p{color:var(--mut);margin:0 0 14px}b{color:var(--ink)}ul{color:var(--mut);padding-left:20px;margin:0 0 18px}
.row{display:flex;gap:10px}button,a.b{flex:1;font:inherit;font-weight:700;border-radius:12px;padding:12px;border:2px solid var(--acc);cursor:pointer;text-align:center;text-decoration:none}
.y{background:var(--acc);color:#fff}.n{background:transparent;color:var(--acc)}.logo{font-weight:800;color:var(--acc);margin-bottom:14px}</style></head>
<body><main class="c"><div class="logo">✦ Spark Studios</div><h1><?= mcp_h($title) ?></h1><?= $body ?></main></body></html>
<?php exit; };
  if (!$client || !in_array($redirect, $client['redirect_uris'], true) || !oauth_redirect_ok($redirect))
    $page('This link is not right', '<p>The app that sent you here is not set up correctly. Go back to it and try connecting again.</p>');
  $back = function (array $params) use ($redirect) {
    header('Location: ' . $redirect . (str_contains($redirect, '?') ? '&' : '?') . http_build_query($params), true, 302); exit;
  };
  $state = (string)($q['state'] ?? '');
  if (($q['response_type'] ?? '') !== 'code') $back(['error' => 'unsupported_response_type', 'state' => $state]);
  $challenge = (string)($q['code_challenge'] ?? '');
  if (($q['code_challenge_method'] ?? '') !== 'S256' || !preg_match('/^[A-Za-z0-9_-]{43,128}$/', $challenge))
    $back(['error' => 'invalid_request', 'error_description' => 'PKCE S256 is required', 'state' => $state]);
  $uid = st_uid();
  if ($uid === '' || !st_user($uid)) {
    // Sign in on the studio page, which sends the person back here.
    header('Location: ' . ST_SITE . '/?connect=1&next=' . rawurlencode('oauth/authorize?' . http_build_query(array_intersect_key($q, array_flip(
      ['response_type', 'client_id', 'redirect_uri', 'code_challenge', 'code_challenge_method', 'state', 'scope', 'resource'])))), true, 302);
    exit;
  }
  $u = st_user($uid);
  st_session_start();
  if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (!hash_equals((string)($_SESSION['oauth_csrf'] ?? ''), (string)($q['csrf'] ?? ''))) $page('Please try again', '<p>That page was open too long. Go back to the app and connect again.</p>');
    unset($_SESSION['oauth_csrf']);
    if (($q['allow'] ?? '') !== '1') $back(['error' => 'access_denied', 'state' => $state]);
    $code = st_id(24);
    st_write(mcp_file('code', $code), ['uid' => $uid, 'client' => $client['client_id'], 'redirect' => $redirect, 'challenge' => $challenge,
      'resource' => (string)($q['resource'] ?? ''), 'until' => time() + 600]);
    st_log('mcp app allowed', ['uid' => $uid, 'client' => $client['client_name']]);
    $rh = (string)(parse_url($redirect, PHP_URL_HOST) ?: parse_url($redirect, PHP_URL_SCHEME));
    st_mail((string)$u['email'], 'An app was connected to your Spark Studios account',
      "\"{$client['client_name']}\" ($rh) can now create with your Spark Studios credits.\n\nIf this wasn't you, open " . ST_SITE . "/ , sign in and tap Disconnect next to the app, then reply to this email.");
    $back(['code' => $code, 'state' => $state, 'iss' => ST_SITE]);
  }
  $_SESSION['oauth_csrf'] = $csrf = st_id(16);
  $hidden = '';
  foreach (['response_type', 'client_id', 'redirect_uri', 'code_challenge', 'code_challenge_method', 'state', 'scope', 'resource'] as $k)
    if (isset($q[$k])) $hidden .= '<input type="hidden" name="' . $k . '" value="' . mcp_h($q[$k]) . '">';
  $limit = st_at_cost($u) ? (int)($cfg['mcp_owner_daily_credits'] ?? 20000) : (int)($cfg['mcp_daily_credits'] ?? 2000);
  $rp = parse_url($redirect); $dest = mcp_h(($rp['scheme'] ?? '') === 'https' || ($rp['scheme'] ?? '') === 'http' ? (string)($rp['host'] ?? '') : (string)($rp['scheme'] ?? '') . ' app');
  $warn = !empty($client['verified']) ? '<p>✓ Verified ' . mcp_h($client['verified']) . ' address.</p>'
    : '<p style="color:#F87171"><b>This app is not verified.</b> Only tap Allow if you started connecting it yourself just now. If someone sent you this link, tap Cancel.</p>';
  $page('Connect ' . $client['client_name'] . '?', '<p><b>' . mcp_h($client['client_name']) . '</b> wants to use your Spark Studios account <b>' . mcp_h($u['email']) . '</b>.</p>'
    . '<ul><li>See your credit balance and creations</li><li>Create pictures and videos with your credits (it tells you the price first)</li><li>At most ' . number_format($limit) . ' credits a day</li></ul>'
    . '<p>You have <b>' . number_format((int)$u['credits']) . ' credits</b>. You can disconnect it any time on the studio page.</p>'
    . '<p>After you tap Allow you go back to <b>' . $dest . '</b>.</p>' . $warn
    . '<form method="post"><input type="hidden" name="csrf" value="' . mcp_h($csrf) . '">' . $hidden
    . '<div class="row"><button class="n" name="allow" value="0">Cancel</button><button class="y" name="allow" value="1">Allow</button></div></form>');
}

if ($o === 'token') {
  if ($_SERVER['REQUEST_METHOD'] !== 'POST') oauth_err('invalid_request', 'POST only', 405);
  if (!st_rate_ok('oauth-token:' . st_ip(), 120, 900)) oauth_err('invalid_request', 'Too many requests', 429);
  $in = $_POST ?: (json_decode((string)file_get_contents('php://input'), true) ?: []);
  $grant = (string)($in['grant_type'] ?? '');
  $issue = function (string $uid, string $client, string $old = '') {
    $access = 'sa_' . st_id(30); $refresh = 'sr_' . st_id(30);
    st_write(mcp_file('access', $access), ['uid' => $uid, 'client' => $client, 'until' => time() + MCP_ACCESS_TTL]);
    st_write(mcp_file('refresh', $refresh), ['uid' => $uid, 'client' => $client, 'until' => time() + MCP_REFRESH_TTL]);
    // The person's list of connected apps (one entry per app; disconnecting removes the app's tokens).
    st_locked('credits', function () use ($uid, $client, $access, $refresh) {
      $u = st_user($uid); $apps = $u['apps'] ?? [];
      $a = $apps[$client] ?? ['name' => oauth_client($client)['client_name'] ?? 'AI app', 'since' => date('c'), 'tokens' => []];
      $a['tokens'][] = hash('sha256', $access); $a['tokens'][] = hash('sha256', $refresh);
      $a['tokens'] = array_slice($a['tokens'], -20); $a['last'] = date('c');
      $apps[$client] = $a; $u['apps'] = $apps; st_save_user($u);
    });
    mcp_out(['access_token' => $access, 'token_type' => 'Bearer', 'expires_in' => MCP_ACCESS_TTL, 'refresh_token' => $refresh, 'scope' => 'studio']);
  };
  if ($grant === 'authorization_code') {
    $code = (string)($in['code'] ?? '');
    $f = mcp_file('code', $code);
    $c = $code === '' || !preg_match('/^[A-Za-z0-9_-]{8,80}$/', $code) ? [] : st_read($f, []);
    if (!$c || !@unlink($f)) oauth_err('invalid_grant', 'The code is not right or has run out');   // a code works once, even when sent twice at the same moment
    if ($c['until'] < time()) oauth_err('invalid_grant', 'The code is not right or has run out');
    if (($in['client_id'] ?? '') !== $c['client'] || ($in['redirect_uri'] ?? '') !== $c['redirect']) oauth_err('invalid_grant', 'Wrong app');
    $v = (string)($in['code_verifier'] ?? '');
    if (!hash_equals($c['challenge'], rtrim(strtr(base64_encode(hash('sha256', $v, true)), '+/', '-_'), '='))) oauth_err('invalid_grant', 'PKCE check failed');
    $issue($c['uid'], $c['client']);
  }
  if ($grant === 'refresh_token') {
    $rt = (string)($in['refresh_token'] ?? '');
    $f = mcp_file('refresh', $rt);
    $r = $rt === '' ? [] : st_read($f, []);
    if (!$r || $r['until'] < time() || (isset($in['client_id']) && $in['client_id'] !== $r['client'])) oauth_err('invalid_grant', 'Please connect again');
    $u = st_user($r['uid']);
    if (!isset($u['apps'][$r['client']]) || !in_array(hash('sha256', $rt), $u['apps'][$r['client']]['tokens'] ?? [], true)) { @unlink($f); oauth_err('invalid_grant', 'This app was disconnected. Please connect again'); }
    if (!@unlink($f)) oauth_err('invalid_grant', 'Please connect again');   // refresh tokens are swapped for new ones each time, and only once
    $issue($r['uid'], $r['client']);
  }
  oauth_err('unsupported_grant_type', 'Use authorization_code or refresh_token');
}

/* ---------- the connector (MCP over HTTP, JSON replies) ---------- */
$unauth = fn(string $why) => mcp_out(['jsonrpc' => '2.0', 'id' => null, 'error' => ['code' => -32001, 'message' => $why]], 401,
  ['WWW-Authenticate: Bearer resource_metadata="' . ST_SITE . '/.well-known/oauth-protected-resource", scope="studio"']);
// Someone opened the connector address in a browser: show what it is for instead of the machine reply.
if ($_SERVER['REQUEST_METHOD'] === 'GET' && str_contains((string)($_SERVER['HTTP_ACCEPT'] ?? ''), 'text/html')) {
  header('Content-Type: text/html; charset=utf-8'); header('Cache-Control: no-store'); $a = mcp_h(mcp_resource()); ?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>Spark Studios connector</title><link rel="icon" href="<?= mcp_h(ST_SITE) ?>/img/favicon.svg">
<style>:root{color-scheme:dark;--bg:#05070F;--card:#0F1629;--ink:#F1F5F9;--mut:#A8B3C7;--line:#26314A;--acc:#3B82F6}
@media (prefers-color-scheme:dark){:root{--bg:#0B1220;--card:#111A2E;--ink:#F1F5F9;--mut:#A8B3C7;--line:#2A3754}}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 system-ui,-apple-system,Segoe UI,sans-serif;padding:16px}
.c{background:var(--card);border:2px solid var(--acc);border-radius:18px;max-width:520px;margin:24px auto;padding:24px}
h1{font-size:23px;margin:0 0 10px}p,li{color:var(--mut)}b{color:var(--ink)}code{display:block;padding:12px;border:1px solid var(--line);border-radius:10px;overflow-wrap:anywhere;color:var(--ink);margin:8px 0 6px}
button,a.b{font:inherit;font-weight:700;border-radius:12px;padding:11px 16px;border:2px solid var(--acc);background:var(--acc);color:#fff;cursor:pointer;text-decoration:none;display:inline-block}
ol{padding-left:22px}li{margin:8px 0}.logo{font-weight:800;color:var(--acc);margin-bottom:12px}</style></head>
<body><main class="c"><div class="logo">✦ Spark Studios</div><h1>This is the connector address</h1>
<p>It doesn't open as a page. Copy it and paste it into your AI app, so you can create pictures and videos just by asking.</p>
<code id="a"><?= $a ?></code><p><button type="button" onclick="navigator.clipboard.writeText(document.getElementById('a').textContent).then(()=>this.textContent='Copied')">Copy address</button></p>
<ol><li><b>Claude:</b> Settings → Connectors → Add custom connector. Name it <b>Spark Studios</b> and paste the address. Then tap Connect.</li>
<li><b>ChatGPT:</b> Settings → Apps &amp; Connectors → Advanced → turn on Developer mode, then Create, and paste the address.</li>
<li>Sign in with your email code and tap <b>Allow</b>. Then ask: "Create a picture of a puppy in a teacup with Spark Studios."</li></ol>
<p><a class="b" href="<?= mcp_h(ST_SITE) ?>/">Open Spark Studios</a></p></main></body></html>
<?php exit;
}
if ($_SERVER['REQUEST_METHOD'] === 'GET' || $_SERVER['REQUEST_METHOD'] === 'DELETE') {
  if (!preg_match('/^Bearer\s+(\S+)/i', (string)($_SERVER['HTTP_AUTHORIZATION'] ?? $_SERVER['REDIRECT_HTTP_AUTHORIZATION'] ?? ''))) $unauth('Sign in needed');
  http_response_code(405); header('Allow: POST'); exit;
}
if ($_SERVER['REQUEST_METHOD'] !== 'POST') { http_response_code(405); exit; }
$auth = (string)($_SERVER['HTTP_AUTHORIZATION'] ?? $_SERVER['REDIRECT_HTTP_AUTHORIZATION'] ?? '');
$tok = preg_match('/^Bearer\s+(\S+)$/i', $auth, $mm) ? $mm[1] : '';
$t = $tok === '' ? [] : st_read(mcp_file('access', $tok), []);
if (!$t || $t['until'] < time()) $unauth('Sign in needed');
$u = st_user($t['uid']);
if (!$u || !in_array(hash('sha256', $tok), $u['apps'][$t['client']]['tokens'] ?? [], true)) $unauth('This app was disconnected');
$client = $t['client'];

$req = json_decode((string)file_get_contents('php://input'), true);
if (!is_array($req) || !isset($req['method'])) mcp_out(['jsonrpc' => '2.0', 'id' => null, 'error' => ['code' => -32700, 'message' => 'Parse error']], 400);
$id = $req['id'] ?? null;
$method = (string)$req['method'];
$params = (array)($req['params'] ?? []);
if (!array_key_exists('id', $req)) { http_response_code(202); exit; }   // notifications need no reply
$reply = fn($result) => mcp_out(['jsonrpc' => '2.0', 'id' => $id, 'result' => $result]);
$fail = fn(int $code, string $msg) => mcp_out(['jsonrpc' => '2.0', 'id' => $id, 'error' => ['code' => $code, 'message' => $msg]]);
$text = fn(string $s, bool $err = false, $data = null) => $reply(['content' => [['type' => 'text', 'text' => $s]], 'isError' => $err]
  + ($data !== null ? ['structuredContent' => $data] : []));

function mcp_tools(): array {
  $models = fn(string $tool) => array_keys(st_open_models($tool));
  $plain = fn(string $n) => trim(preg_replace('/\s*\((most|best|better|top)[^)]*\)/i', '', $n));
  $price = fn(string $tool) => implode(', ', array_map(fn($k, $m) => "$k (" . $plain($m['name']) . "): " . (isset($m['secs'])
    ? implode(' / ', array_map(fn($s, $p) => "{$s}s {$p[0]}", array_keys($m['secs']), $m['secs'])) : $m['price']) . ' credits', array_keys(st_open_models($tool)), st_open_models($tool)));
  $styles = array_keys(ST_STYLES); $shapes = array_keys(ST_SHAPES);
  $agree = ['type' => 'integer', 'minimum' => 1, 'description' => 'The most credits the person agreed to spend on this one creation. Tell them the price first; if it costs more than this, nothing is created.'];
  // Spends the person's credits on a new creation; never deletes or changes anything they already have.
  $spend = ['readOnlyHint' => false, 'destructiveHint' => false, 'idempotentHint' => false, 'openWorldHint' => true];
  $read = ['readOnlyHint' => true, 'destructiveHint' => false, 'idempotentHint' => true, 'openWorldHint' => false];
  return [
    ['name' => 'get_balance', 'title' => 'Credit balance', 'description' => 'How many Spark Studios credits the person has (1 credit = 1 US cent) and how many this app may still spend today.',
      'inputSchema' => ['type' => 'object', 'properties' => new stdClass()], 'annotations' => $read],
    ['name' => 'list_prices', 'title' => 'Tools and prices', 'description' => 'Every tool, model, style and shape with its price in credits. Check this before quoting a price.',
      'inputSchema' => ['type' => 'object', 'properties' => new stdClass()], 'annotations' => $read],
    ['name' => 'create_image', 'title' => 'Create a picture', 'description' => 'Create a picture from a description. Prices: ' . $price('image') . '. Ask the person before spending credits. Returns a creation id: then call check_creation until it is done (usually 5-30 seconds).',
      'inputSchema' => ['type' => 'object', 'required' => ['prompt', 'max_credits'], 'properties' => [
        'prompt' => ['type' => 'string', 'description' => 'What to draw, in plain words (up to 1,500 characters).'],
        'model' => ['type' => 'string', 'enum' => $models('image'), 'description' => 'Default: ' . $models('image')[0]],
        'style' => ['type' => 'string', 'enum' => $styles], 'shape' => ['type' => 'string', 'enum' => $shapes, 'description' => 'square, tall (9:16) or wide (16:9)'],
        'characters' => ['type' => 'array', 'items' => ['type' => 'string'], 'maxItems' => 6, 'description' => 'Optional: names from the person\'s Brand Vault: saved characters, products, logos, places and things (see my_characters) to keep them looking exactly the same. Up to 6 with Seedance (talking scenes), 3 with other models. Pictures with characters use GPT Image 2; Kling videos add 10 credits for the opening picture; Seedance takes them directly (put spoken lines in quotes).'],
        'max_credits' => $agree]], 'annotations' => $spend],
    ['name' => 'edit_photo', 'title' => 'Change a photo', 'description' => 'Change a photo the way the person describes (new background, outfit, style...). Prices: ' . $price('edit') . '. The photo must be a public https link to a JPG, PNG or WebP. Then call check_creation.',
      'inputSchema' => ['type' => 'object', 'required' => ['prompt', 'photo_url', 'max_credits'], 'properties' => [
        'prompt' => ['type' => 'string', 'description' => 'What to change.'], 'photo_permission' => ['type' => 'boolean', 'description' => 'Set true only after the person confirms they own the photo and anyone in it agreed to its use.'], 'photo_url' => ['type' => 'string', 'description' => 'Public https link to the photo.'],
        'model' => ['type' => 'string', 'enum' => $models('edit'), 'description' => 'Default: ' . $models('edit')[0]], 'max_credits' => $agree]], 'annotations' => $spend],
    ['name' => 'create_video', 'title' => 'Create a video', 'description' => 'Create a short video from a description, or bring a photo to life. Prices: ' . $price('video') . '. Ask the person before spending credits. Then call check_creation every 20-30 seconds (videos take 1-6 minutes).',
      'inputSchema' => ['type' => 'object', 'required' => ['prompt', 'max_credits'], 'properties' => [
        'prompt' => ['type' => 'string', 'description' => 'What happens in the video: who, where, what moves, camera.'],
        'model' => ['type' => 'string', 'enum' => $models('video'), 'description' => 'Default: ' . $models('video')[0]],
        'seconds' => ['type' => 'integer', 'enum' => [5, 10, 15, 20, 30], 'description' => 'Length. Default 5. Kling: 5, 10 or 15. Budget model: 5 or 10. Seedance (talking scenes, with sound and speech): 5, 10, 15, 20 or 30.'],
        'shape' => ['type' => 'string', 'enum' => $shapes], 'style' => ['type' => 'string', 'enum' => $styles],
        'photo_permission' => ['type' => 'boolean', 'description' => 'Set true only after the person confirms they own the photo and anyone in it agreed to its use.'], 'photo_url' => ['type' => 'string', 'description' => 'Optional: public https link to a picture to start from.'],
        'check_picture' => ['type' => 'boolean', 'description' => 'Optional, Seedance with characters: create the opening picture first (' . ST_CHECK_PRICE . ' credits more) and wait. check_creation then shows status review with the picture; show it to the person, then call approve_picture. Use it for talking scenes so people face the right way before the video is paid for.'],
        'continue_from' => ['type' => 'string', 'description' => 'Optional, Seedance only: the creation id of one of the person\'s finished videos. The new clip carries on from its end with the same voices and movement (priced on its last 5 seconds plus the new seconds; the error message gives the price).'],
        'characters' => ['type' => 'array', 'items' => ['type' => 'string'], 'maxItems' => 6, 'description' => 'Optional: names from the person\'s Brand Vault: saved characters, products, logos, places and things (see my_characters) to keep them looking exactly the same. Up to 6 with Seedance (talking scenes), 3 with other models. Pictures with characters use GPT Image 2; Kling videos add 10 credits for the opening picture; Seedance takes them directly (put spoken lines in quotes).'],
        'max_credits' => $agree]], 'annotations' => $spend],
    ['name' => 'create_audio', 'title' => 'Create a voiceover, song or sound', 'description' => 'Create a voiceover (speech) from words, a song or music, or a sound effect. Prices: ' . $price('voice') . ' (voiceover up to 900 characters). Ask the person before spending credits. Then call check_creation (usually 10-60 seconds).',
      'inputSchema' => ['type' => 'object', 'required' => ['prompt', 'max_credits'], 'properties' => [
        'kind' => ['type' => 'string', 'enum' => $models('voice'), 'description' => 'speech = voiceover of the exact words; music = song or music described in prompt; sfx = a sound effect. Default: speech.'],
        'prompt' => ['type' => 'string', 'description' => 'speech: the exact words to say. music or sfx: what it should sound like.'],
        'voice' => ['type' => 'string', 'description' => 'speech only. The name of a saved character that has a voice (see my_characters) speaks in their own saved voice. Or a stock voice: ' . implode(', ', array_map(fn($k, $v) => "$k = {$v[0]}", array_keys(ST_VOICES), ST_VOICES))],
        'speed' => ['type' => 'string', 'enum' => array_keys(ST_SPEEDS), 'description' => 'speech only. Default normal.'],
        'seconds' => ['type' => 'integer', 'enum' => [30, 60, 120], 'description' => 'music only: length. Default 30.'],
        'max_credits' => $agree]], 'annotations' => $spend],
    ['name' => 'talking_avatar', 'title' => 'Create a talking avatar', 'description' => 'A face photo says the given words in a chosen voice. Prices: ' . $price('avatar') . '. Words: up to 230 characters for 15 s, 450 for 30 s, 900 for 60 s; at least 40. Ask the person before spending credits. Then call check_creation every 30 seconds (2-6 minutes).',
      'inputSchema' => ['type' => 'object', 'required' => ['prompt', 'photo_url', 'max_credits'], 'properties' => [
        'prompt' => ['type' => 'string', 'description' => 'The exact words the person in the photo says.'],
        'photo_permission' => ['type' => 'boolean', 'description' => 'Set true only after the person confirms they own the photo and anyone in it agreed to its use.'], 'photo_url' => ['type' => 'string', 'description' => 'Public https link to a clear, front-facing face photo.'],
        'model' => ['type' => 'string', 'enum' => $models('avatar'), 'description' => 'omni, the only talking-photo model; see the prices above.'],
        'voice' => ['type' => 'string', 'description' => 'Default evie. A stock voice id (' . implode(', ', array_keys(ST_VOICES)) . ') or the name of a saved character with a voice.'], 'speed' => ['type' => 'string', 'enum' => array_keys(ST_SPEEDS)],
        'seconds' => ['type' => 'integer', 'enum' => [15, 30, 60], 'description' => 'Longest the video can be. Default 15.'],
        'max_credits' => $agree]], 'annotations' => $spend],
    ['name' => 'fix_photo', 'title' => 'Upscale a photo or remove its background', 'description' => 'upscale = bigger and sharper; cutout = remove the background (see-through PNG). Prices: upscale ' . ST_TOOLS['upscale']['models']['crisp']['price'] . ', cutout ' . ST_TOOLS['cutout']['models']['bria']['price'] . ' credits. Ask the person before spending credits.',
      'inputSchema' => ['type' => 'object', 'required' => ['action', 'photo_url', 'max_credits'], 'properties' => [
        'action' => ['type' => 'string', 'enum' => ['upscale', 'cutout']], 'photo_permission' => ['type' => 'boolean', 'description' => 'Set true only after the person confirms they own the photo and anyone in it agreed to its use.'], 'photo_url' => ['type' => 'string', 'description' => 'Public https link to the photo.'],
        'max_credits' => $agree]], 'annotations' => $spend],
    ['name' => 'approve_picture', 'title' => 'Approve the opening picture', 'description' => 'For a video created with check_picture, after the person has looked at its opening picture. make_video: create the video from this picture (already paid). new_picture: create a new picture (' . ST_CHECK_PRICE . ' credits; up to ' . ST_CHECK_REDOS . ' times), with `change` saying what to fix, e.g. "Emma faces James". cancel: stop; the video credits come back (the pictures are kept).',
      'inputSchema' => ['type' => 'object', 'required' => ['id', 'action'], 'properties' => ['id' => ['type' => 'string'], 'action' => ['type' => 'string', 'enum' => ['make_video', 'new_picture', 'cancel']],
        'change' => ['type' => 'string', 'description' => 'Optional: words added to the description, for the new picture and the video.']]], 'annotations' => ['readOnlyHint' => false, 'destructiveHint' => true, 'idempotentHint' => false, 'openWorldHint' => true]],
    ['name' => 'my_characters', 'title' => 'My characters', 'description' => "The person's saved characters (people, pets, mascots), places and things. Pass their names in `characters` on create_image or create_video so they look the same every time.",
      'inputSchema' => ['type' => 'object', 'properties' => new stdClass()], 'annotations' => $read],
    ['name' => 'check_creation', 'title' => 'Check a creation', 'description' => 'Status of a creation: running, done (with the link to the picture or video) or failed (credits are given back automatically).',
      'inputSchema' => ['type' => 'object', 'required' => ['id'], 'properties' => ['id' => ['type' => 'string']]], 'annotations' => $read],
    ['name' => 'my_creations', 'title' => 'My creations', 'description' => "The person's latest creations with links.",
      'inputSchema' => ['type' => 'object', 'properties' => ['limit' => ['type' => 'integer', 'minimum' => 1, 'maximum' => 30]]], 'annotations' => $read],
    ['name' => 'top_up', 'title' => 'Add credits', 'description' => 'A link to the Spark Studios checkout page where the person can buy more credits.',
      'inputSchema' => ['type' => 'object', 'properties' => new stdClass()], 'annotations' => ['readOnlyHint' => true, 'destructiveHint' => false, 'idempotentHint' => true, 'openWorldHint' => true]],
  ];
}
function mcp_spent_today(array $u, string $client): int { $s = $u['apps'][$client]['spent'] ?? []; return (int)($s[date('Y-m-d')] ?? 0); }
function mcp_job_view(array $j): array {
  $p = st_public_job($j);
  return ['id' => $p['id'], 'kind' => $p['kind'], 'model' => $p['model'], 'status' => $p['status'], 'credits' => $p['cost'], 'prompt' => $p['prompt'],
    'url' => $p['url'] !== '' ? ST_SITE . '/' . $p['url'] : '', 'created' => $p['created'], 'note' => $p['error'] ?: ($p['status'] === 'running' ? 'Still creating it. Check again soon.' : '')];
}

switch ($method) {
case 'initialize':
  $v = (string)($params['protocolVersion'] ?? '');
  $reply(['protocolVersion' => in_array($v, MCP_VERSIONS, true) ? $v : '2025-06-18',
    'capabilities' => ['tools' => ['listChanged' => false]],
    'serverInfo' => ['name' => 'spark-studios', 'title' => ST_BRAND, 'version' => '1.0.0', 'websiteUrl' => ST_SITE],
    'instructions' => 'Spark Studios creates AI pictures and videos with the person\'s own credits (1 credit = 1 US cent). Always tell the person the price and get a yes before create_image, edit_photo or create_video, and pass that price as max_credits. Creations run in the background: poll check_creation and share the link when it is done. Failed creations are refunded automatically.']);
case 'ping':
  $reply(new stdClass());
case 'tools/list':
  $reply(['tools' => mcp_tools()]);
case 'tools/call':
  $name = (string)($params['name'] ?? '');
  $args = (array)($params['arguments'] ?? []);
  foreach ($args as $k => $v) if ($k !== 'characters' && !is_scalar($v) && $v !== null) unset($args[$k]);   // a list where a word belongs never crashes a paid step
  if (isset($args['characters']) && !is_array($args['characters'])) unset($args['characters']);
  // H3 (review 2026-12-25): the owner's at-cost account gets its own, higher daily limit on apps instead of none.
  $limit = st_at_cost($u) ? (int)($cfg['mcp_owner_daily_credits'] ?? 20000) : (int)($cfg['mcp_daily_credits'] ?? 2000);
  switch ($name) {
  case 'get_balance':
    $d = ['credits' => (int)$u['credits'], 'dollars' => round($u['credits'] / 100, 2), 'app_can_spend_today' => max(0, $limit - mcp_spent_today($u, $client))];
    $text(number_format($d['credits']) . ' credits ($' . number_format($d['dollars'], 2) . '). This app can spend ' . number_format($d['app_can_spend_today']) . ' more today.', false, $d);
  case 'list_prices':
    $c = st_catalog();
    $d = ['tools' => [], 'styles' => array_keys(ST_STYLES), 'shapes' => array_keys(ST_SHAPES), 'packs' => $c['packs']];
    foreach (array_keys(array_filter(ST_TOOLS, fn($t) => empty($t['hidden']))) as $tl) foreach (st_open_models($tl) as $k => $m)
      $d['tools'][$tl][] = ['model' => $k, 'name' => $m['name'], 'credits' => isset($m['secs']) ? array_map(fn($p) => $p[0], $m['secs']) : $m['price']];
    $text(json_encode($d, JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT), false, $d);
  case 'create_image': case 'edit_photo': case 'create_video': case 'create_audio': case 'talking_avatar': case 'fix_photo':
    if (!$cfg['open']) $text('The studio is closed for a short break. Please try again soon.', true);
    $tool = ['create_image' => 'image', 'edit_photo' => 'edit', 'create_video' => 'video', 'create_audio' => 'voice', 'talking_avatar' => 'avatar'][$name]
      ?? (($args['action'] ?? '') === 'cutout' ? 'cutout' : 'upscale');
    $mid = (string)($args['model'] ?? $args['kind'] ?? '');
    if ($tool === 'avatar' && !isset($args['seconds'])) $args['seconds'] = 15;
    if (!empty(ST_TOOLS[$tool]['noprompt'])) $args['prompt'] = ST_TOOLS[$tool]['noprompt'];
    $mid = st_live_model($tool, $mid);
    // Saved characters: keep them the same in every creation (pictures use GPT Image 2 with their reference pictures).
    $chars = [];
    $raw = $args['characters'] ?? [];
    if (is_string($raw)) $raw = is_array($d = json_decode($raw, true)) ? $d : [$raw];   // some apps send the list as text
    $want = array_slice(array_values(array_filter(array_map(fn($x) => trim((string)$x), (array)$raw))), 0, ST_MAX_REFS);
    if ($want && $tool !== 'edit') {
      $mine = [];
      foreach ($u['chars'] ?? [] as $c) if (is_file(ST_PUB . '/' . $c['file'])) $mine[mb_strtolower($c['name'])] = $c;
      foreach ($want as $n) {
        $c = $mine[mb_strtolower($n)] ?? null;
        if (!$c) $text('No saved character called "' . $n . '". Saved: ' . ($mine ? implode(', ', array_map(fn($c) => $c['name'], $mine)) : 'none yet (add them on ' . ST_SITE . '/)') . '.', true);
        $chars[] = st_char_ref($c);
      }
      if (empty(ST_TOOLS[$tool]['models'][$mid]['chars'])) foreach (st_open_models($tool) as $k => $mm) if (!empty($mm['chars'])) { $mid = $k; break; }
    }
    $m = st_model($tool, $mid);
    if (count($chars) > st_max_chars($m)) $text('This model takes up to ' . st_max_chars($m) . ' saved characters, places or things. Seedance (talking scenes) takes up to ' . ST_MAX_REFS . '.', true);
    $secs = st_secs($m, (int)($args['seconds'] ?? 5));
    [$price, $cost] = st_price($m, $secs);
    $prompt = trim(preg_replace('/\s+/', ' ', (string)($args['prompt'] ?? '')));
    if (mb_strlen($prompt) < 3 || mb_strlen($prompt) > 1500) $text('Please describe it in 3 to 1,500 characters.', true);
    if (!empty($m['maxlens'][$secs]) && mb_strlen($prompt) > $m['maxlens'][$secs]) $text("For $secs seconds the words must be under {$m['maxlens'][$secs]} characters. Use a longer length or fewer words.", true);
    if (!empty($m['maxlen']) && mb_strlen($prompt) > $m['maxlen']) $text("Please keep the words under {$m['maxlen']} characters.", true);
    if (($m['in'] ?? '') === 'avatar' && mb_strlen($prompt) < 40) $text('Give at least one full sentence (40 characters or more) to say.', true);
    [$voice, $voiceUrl] = st_pick_voice($u, (string)($args['voice'] ?? ''));
    $speed = isset(ST_SPEEDS[$args['speed'] ?? '']) ? (string)$args['speed'] : 'normal';
    $photo = trim((string)($args['photo_url'] ?? ''));
    if ($photo !== '' && (!preg_match('#^https://#i', $photo) || strlen($photo) > 2000 || ST_TOOLS[$tool]['photo'] === 'no')) $text('photo_url must be a public https link to a picture.', true);
    if (ST_TOOLS[$tool]['photo'] === 'required' && $photo === '') $text('Please give photo_url, the photo to change.', true);
    if ($photo !== '' && empty($args['photo_permission'])) $text('Before using a photo, ask the person to confirm they own it and that anyone in it agreed to its use; then call again with photo_permission: true.', true);
    $cf = trim((string)($args['continue_from'] ?? ''));
    // M1 (review 2026-12-25): the free checks (rate, balance, daily limit) come before the paid safety check.
    $p0 = st_at_cost($u) ? max(1, $cost) : $price;   // lowest it can cost; extras are checked again below
    if (!st_rate_ok('create:' . $u['id'] . ':mcp', 30, 600)) $text('That is a lot at once. Please wait a few minutes.', true);
    if ((int)$u['credits'] < $p0 && !(st_at_cost($u) && !empty($u['auto_refill']))) $text("This needs $p0 credits and the person has " . number_format((int)$u['credits']) . '. Top up at ' . ST_SITE . '/#pricing', true, ['price' => $p0, 'credits' => (int)$u['credits']]);
    if (mcp_spent_today($u, $client) + $p0 > $limit) $text("This app has reached today's limit of " . number_format($limit) . ' credits. The person can keep creating on ' . ST_SITE . '/ or try again tomorrow.', true);
    $max = (int)($args['max_credits'] ?? 0);
    if ($max < $p0 && $cf === '' && empty($args['check_picture'])) $text("This costs $p0 credits (" . trim(preg_replace('/\s*\((most|best|better|top)[^)]*\)/i', '', $m['name'])) . ($secs ? ", {$secs}s" : '') . "). Ask the person, then call again with max_credits of at least $p0.", true, ['price' => $p0]);
    if (($bad = st_safety($u, $prompt, [$photo], 'app:' . $tool, !empty($args['photo_permission']) || !empty($args['characters']))) !== null) $text($bad, true);
    // Continue one of the person's talking clips from the video itself (Seedance extension).
    $after = ''; $extUrl = '';
    if ($cf !== '' && $tool === 'video') {
      if (empty($m['ext'])) $text('continue_from works with Seedance 2.5 (seed25) only.', true);
      $prev = st_job($cf);
      if (!$prev || $prev['uid'] !== $u['id'] || $prev['kind'] !== 'video' || $prev['status'] !== 'done' || !empty($prev['deleted'])) $text('No finished video with that creation id.', true);
      st_has((string)$prev['file']); $dur = st_ep_probe(ST_PUB . '/' . basename((string)$prev['file']))['dur'];
      [$price, $cost] = st_ext_price($m, min(ST_EXT_TAIL, $dur), (int)$secs, st_at_cost($u));
      if ($max >= $price) { $x = st_ext_make($prev); if (is_string($x)) $text($x, true); $extUrl = $x[0]; $after = $prev['id']; $photo = ''; }
    }
    if ($chars && $photo === '' && $tool === 'video' && empty($m['noframe'])) { $price += ST_FRAME_PRICE; $cost += ST_FRAME_COST; }
    $check = !empty($args['check_picture']) && !empty($m['check']) && $chars && $photo === '' && $extUrl === '';
    if (!empty($args['check_picture']) && !$check) $text('check_picture works with Seedance 2.5 (seed25), saved characters and no photo_url or continue_from.', true);
    if ($check) { $price += ST_CHECK_PRICE; $cost += ST_CHECK_COST; }
    if (st_at_cost($u)) $price = max(1, $cost);
    if ($max < $price) $text("This costs $price credits (" . trim(preg_replace('/\s*\((most|best|better|top)[^)]*\)/i', '', $m['name'])) . ($secs ? ", {$secs}s" : '') . "). Ask the person, then call again with max_credits of at least $price.", true, ['price' => $price]);
    if ((int)$u['credits'] < $price && !(st_at_cost($u) && !empty($u['auto_refill']))) $text("This needs $price credits and the person has " . number_format((int)$u['credits']) . '. Top up at ' . ST_SITE . '/#pricing', true, ['price' => $price, 'credits' => (int)$u['credits']]);
    // M2 (review 2026-12-25): check and count the app's daily spend in one step under the lock, so parallel calls can't pass it together.
    $reserve = function (int $n) use ($u, $client) { return st_locked('credits', function () use ($u, $client, $n) {
      $x = st_user($u['id']); if (!isset($x['apps'][$client])) return false;
      $d = date('Y-m-d'); $s = $x['apps'][$client]['spent'] ?? []; $x['apps'][$client]['spent'] = [$d => max(0, (int)($s[$d] ?? 0) + $n)]; st_save_user($x); return true; }); };
    if (mcp_spent_today(st_user($u['id']), $client) + $price > $limit || !$reserve($price)) $text("This app has reached today's limit of " . number_format($limit) . ' credits. The person can keep creating on ' . ST_SITE . '/ or try again tomorrow.', true);
    if (!st_demo() && !st_at_cost($u) && st_spent_today() + $cost > (int)$cfg['daily_spend_cap_cents']) { st_log('daily cap reached', ['spent' => st_spent_today()]); $text('The studio is very busy today. Please try again tomorrow.', true); }
    $style = isset(ST_STYLES[$args['style'] ?? '']) ? (string)$args['style'] : 'none';
    $shape = isset(ST_SHAPES[$args['shape'] ?? '']) ? (string)$args['shape'] : ($tool === 'video' ? 'wide' : 'square');
    $appName = $u['apps'][$client]['name'] ?? 'AI app';
    $j = ['id' => st_id(12), 'uid' => $u['id'], 'tool' => $tool, 'model' => $mid, 'kind' => ST_TOOLS[$tool]['kind'], 'prompt' => $prompt,
      'style' => $style, 'shape' => $shape, 'photo' => $photo, 'cost' => $price, 'wholesale' => $cost, 'secs' => $secs, 'after' => $after, 'ext_url' => $extUrl, 'shots' => [], 'chars' => $chars, 'check' => $check,
      'voice' => $voice, 'voice_url' => $voiceUrl, 'speed' => $speed, 'status' => 'new', 'demo' => st_demo(), 'created' => date('c'), 'ip' => st_ip(), 'free' => false, 'via' => $appName];
    if (!st_credit($u['id'], -$price, $tool . ' with ' . $m['name'] . ($secs ? " ({$secs}s)" : '') . ' via ' . $appName, 'job:' . $j['id']))
      { $reserve(-$price); $text(!empty($GLOBALS['st_cap_hit']) ? st_need_msg($price) : "This needs $price credits. Top up at " . ST_SITE . '/#pricing', true); }
    $j = st_submit($j);
    if (($m['in'] ?? '') !== 'avatar' || $j['status'] !== 'running') $j['photo'] = '';   // a talking avatar keeps it until its video step starts
    if ($j['status'] === 'failed') { st_credit($u['id'], $price, 'refund: ' . $tool . ' not accepted', 'refund:' . $j['id']); $j['refunded'] = true; }
    st_save_job($j);
    st_locked('credits', function () use ($u, $j, $client, $price) {
      $x = st_user($u['id']); $x['jobs'][] = $j['id']; $x['jobs'] = array_slice($x['jobs'], -1000);
      if ($j['status'] === 'failed' && isset($x['apps'][$client])) { $d = date('Y-m-d'); $s = $x['apps'][$client]['spent'] ?? []; $x['apps'][$client]['spent'] = [$d => max(0, (int)($s[$d] ?? 0) - $price)]; }   // spend was reserved above
      st_save_user($x);
    });
    st_log('job started', ['job' => $j['id'], 'tool' => $tool, 'model' => $mid, 'via' => $appName, 'status' => $j['status']]);
    if ($j['status'] === 'failed') $text('The AI service did not take it. No credits were used. Please try again.', true);
    $left = (int)st_user($u['id'])['credits'];
    if ($check) $text("Started ($price credits). Creation id: {$j['id']}. The opening picture comes first (about a minute): call check_creation; when its status is review, show the picture to the person and call approve_picture.", false, ['id' => $j['id'], 'status' => 'running', 'credits_used' => $price]);
    $text("Started ($price credits; " . number_format($left) . " left). Creation id: {$j['id']}. Call check_creation with this id " . ($j['kind'] === 'video' ? 'every 20-30 seconds; videos take 1-6 minutes.' : 'in a few seconds.'),
      false, ['id' => $j['id'], 'status' => 'running', 'credits_used' => $price, 'credits_left' => $left]);
  case 'approve_picture':
    $do = ['make_video' => 'go', 'new_picture' => 'again', 'cancel' => 'cancel'][(string)($args['action'] ?? '')] ?? '';
    $r = st_pic_review($u, (string)($args['id'] ?? ''), $do, (string)($args['change'] ?? ''));
    if (!$r['ok']) $text($r['error'] ?? 'That did not work.', true);
    $text($do === 'go' ? 'Creating the video from this picture now. Call check_creation every 20-30 seconds.' : ($do === 'again' ? 'Creating a new opening picture. Call check_creation in about a minute.' : 'Cancelled. ' . (int)($r['back'] ?? 0) . ' credits are back.'), false, ['id' => $r['job']['id'], 'status' => $r['job']['status']]);
  case 'my_characters':
    $list = array_values(array_filter(array_map(fn($c) => is_file(ST_PUB . '/' . $c['file']) ? ['name' => $c['name'], 'picture' => ST_SITE . '/m/' . $c['file'], 'kind' => ['prop' => 'place or thing', 'product' => 'product', 'logo' => 'logo'][$c['kind'] ?? ''] ?? 'character', 'voice' => st_char_voice($c) !== ''] : null, $u['chars'] ?? [])));
    $text($list ? 'Brand Vault (characters, products, logos, places and things): ' . implode(', ', array_map(fn($x) => $x['name'] . ' (' . $x['kind'] . ')', $list)) . '. Pass the names in `characters`.' : 'The Brand Vault is empty. Add characters, products and logos on ' . ST_SITE . '/ (Brand Vault, in the picture or video tool).', false, ['characters' => $list]);
  case 'check_creation':
    $j = st_job((string)($args['id'] ?? ''));
    if (!$j || $j['uid'] !== $u['id']) $text('No creation with that id on this account.', true);
    if ($j['status'] === 'running') $j = st_advance($j['id']);
    $v = mcp_job_view($j);
    if ($v['status'] === 'done') $reply(['content' => [['type' => 'text', 'text' => "Done. " . ($v['kind'] === 'video' ? 'Video' : 'Picture') . ": {$v['url']}"],
      ['type' => 'resource_link', 'uri' => $v['url'], 'name' => $v['id'] . ($v['kind'] === 'video' ? '.mp4' : ''), 'mimeType' => $v['kind'] === 'video' ? 'video/mp4' : 'image/' . (str_ends_with($v['url'], '.png') ? 'png' : 'jpeg')]],
      'structuredContent' => $v, 'isError' => false]);
    if ($v['status'] === 'review' && !empty($j['check'])) $reply(['content' => [['type' => 'text', 'text' => "The opening picture is ready: {$j['frame']} . Show it to the person: are the right people in it, facing the right way? Then call approve_picture with make_video, new_picture (with a change) or cancel."],
      ['type' => 'resource_link', 'uri' => $j['frame'], 'name' => $j['id'] . '-picture.jpg', 'mimeType' => 'image/jpeg']], 'structuredContent' => $v + ['picture' => $j['frame']], 'isError' => false]);
    $text($v['status'] === 'failed' ? 'It did not work this time. The ' . $v['credits'] . ' credits are back on the account.' : 'Still creating it. Check again in ' . ($v['kind'] === 'video' ? '20-30' : 'a few') . ' seconds.', false, $v);
  case 'my_creations':
    $n = max(1, min(30, (int)($args['limit'] ?? 10)));
    $list = [];
    foreach (array_slice(array_reverse($u['jobs'] ?? []), 0, $n) as $jid) if ($j = st_job($jid)) $list[] = mcp_job_view($j);
    $text($list ? implode("\n", array_map(fn($v) => "{$v['created']} {$v['kind']} {$v['status']} {$v['credits']} credits: " . mb_substr($v['prompt'], 0, 80) . ($v['url'] ? " {$v['url']}" : ''), $list)) : 'No creations yet.', false, ['creations' => $list]);
  case 'top_up':
    $text('Add credits here: ' . ST_SITE . '/#pricing ($10 = 1,000 credits, $25 = 2,500, $50 = 5,000, $100 = 10,500).', false, ['url' => ST_SITE . '/#pricing']);
  default:
    $fail(-32602, 'Unknown tool: ' . $name);
  }
default:
  $fail(-32601, 'Unknown method: ' . $method);
}
