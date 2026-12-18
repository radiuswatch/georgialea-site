<?php
// Direct YouTube access (Joseph 2026-12-18: "Set up the YouTube API option"): the portal talks to the YouTube Data API v3 with
// Joseph's own Google Cloud OAuth client, as a second route next to Upload-Post. Admin → YouTube: paste the client ID + secret
// (never shown again), press Connect, sign in with Google once; the refresh token is kept in portal-data/youtube.json (never shown).
// Library: yt_api() for any call, yt_playlist_create(), yt_playlist_add(), yt_upload() (resumable upload from a server file).
if (basename($_SERVER['SCRIPT_FILENAME'] ?? '') === 'youtube.php') { http_response_code(404); exit; }

const YT_SCOPES = 'https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.upload';
function yt_redirect_uri(): string { return 'https://appplanetusa.com/portal/youtube-callback.php'; }
function yt_cfg(): array { return store_read('youtube') + ['client_id' => '', 'client_secret' => '', 'refresh' => '', 'access' => '', 'access_exp' => 0, 'channel' => [], 'log' => []]; }
function yt_log(string $what): void { store_update('youtube', function (&$d) use ($what) { $d['log'] = array_slice(array_merge($d['log'] ?? [], [['at' => date('c'), 'what' => $what]]), -60); }); }
function yt_ready(): bool { $c = yt_cfg(); return $c['client_id'] !== '' && $c['client_secret'] !== '' && $c['refresh'] !== ''; }

/** POST a form to Google; returns [status, decoded json]. */
function yt_post_form(string $url, array $f): array {
  $ch = curl_init($url);
  curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 40, CURLOPT_POST => true, CURLOPT_POSTFIELDS => http_build_query($f)]);
  $raw = (string)curl_exec($ch); $st = (int)curl_getinfo($ch, CURLINFO_RESPONSE_CODE); curl_close($ch);
  return [$st, json_decode($raw, true) ?: []];
}
function yt_auth_url(string $state): string {
  $c = yt_cfg();
  return 'https://accounts.google.com/o/oauth2/v2/auth?' . http_build_query(['client_id' => $c['client_id'], 'redirect_uri' => yt_redirect_uri(), 'response_type' => 'code',
    'scope' => YT_SCOPES, 'access_type' => 'offline', 'prompt' => 'consent', 'include_granted_scopes' => 'true', 'state' => $state]);
}
/** Callback: swap the code for tokens and remember the channel. Returns a message for the admin page. */
function yt_finish(string $code): string {
  $c = yt_cfg();
  [$st, $j] = yt_post_form('https://oauth2.googleapis.com/token', ['code' => $code, 'client_id' => $c['client_id'], 'client_secret' => $c['client_secret'], 'redirect_uri' => yt_redirect_uri(), 'grant_type' => 'authorization_code']);
  if ($st !== 200 || empty($j['access_token'])) { yt_log('connect failed (' . $st . ' ' . ($j['error'] ?? '') . ')'); return 'Google did not accept the sign-in (' . ($j['error_description'] ?? $j['error'] ?? $st) . '). Check the client ID and secret, then try again.'; }
  if (empty($j['refresh_token']) && $c['refresh'] === '') return 'Google did not send a long-term key. Remove App Planet from your Google account\'s third-party access, then press Connect again.';
  store_update('youtube', function (&$d) use ($j) { if (!empty($j['refresh_token'])) $d['refresh'] = $j['refresh_token']; $d['access'] = $j['access_token']; $d['access_exp'] = time() + (int)($j['expires_in'] ?? 3600) - 60; $d['connected'] = date('c'); });
  [$s2, $ch] = yt_api('GET', 'channels', ['part' => 'snippet,statistics', 'mine' => 'true']);
  $it = $ch['items'][0] ?? null;
  if (!$it) { yt_log('connected, but no channel found'); return 'Connected to Google, but that account has no YouTube channel. Press Connect again and pick the Google account (or brand account) that owns the channel.'; }
  store_update('youtube', function (&$d) use ($it) { $d['channel'] = ['id' => $it['id'], 'title' => $it['snippet']['title'] ?? '', 'subs' => $it['statistics']['subscriberCount'] ?? '', 'videos' => $it['statistics']['videoCount'] ?? '']; });
  yt_log('connected to ' . ($it['snippet']['title'] ?? $it['id']));
  return 'Connected to YouTube: ' . ($it['snippet']['title'] ?? $it['id']) . '.';
}
function yt_token(): string {
  $c = yt_cfg(); if ($c['refresh'] === '') return '';
  if ($c['access'] !== '' && (int)$c['access_exp'] > time()) return $c['access'];
  [$st, $j] = yt_post_form('https://oauth2.googleapis.com/token', ['client_id' => $c['client_id'], 'client_secret' => $c['client_secret'], 'refresh_token' => $c['refresh'], 'grant_type' => 'refresh_token']);
  if ($st !== 200 || empty($j['access_token'])) { yt_log('token refresh failed (' . $st . ' ' . ($j['error'] ?? '') . ')'); return ''; }
  store_update('youtube', function (&$d) use ($j) { $d['access'] = $j['access_token']; $d['access_exp'] = time() + (int)($j['expires_in'] ?? 3600) - 60; });
  return $j['access_token'];
}
/** Any YouTube Data API call. $path like 'playlists'. Returns [status, decoded json]. */
function yt_api(string $method, string $path, array $query = [], ?array $json = null): array {
  $t = yt_token(); if ($t === '') return [0, ['error' => ['message' => 'YouTube is not connected.']]];
  $ch = curl_init('https://www.googleapis.com/youtube/v3/' . $path . ($query ? '?' . http_build_query($query) : ''));
  $h = ['Authorization: Bearer ' . $t, 'Accept: application/json'];
  curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 60, CURLOPT_CUSTOMREQUEST => $method]);
  if ($json !== null) { $h[] = 'Content-Type: application/json'; curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($json)); }
  curl_setopt($ch, CURLOPT_HTTPHEADER, $h);
  $raw = (string)curl_exec($ch); $st = (int)curl_getinfo($ch, CURLINFO_RESPONSE_CODE); curl_close($ch);
  return [$st, json_decode($raw, true) ?: []];
}
function yt_err(array $j): string { return (string)($j['error']['message'] ?? 'unknown error'); }
/** New playlist. Returns [playlist id or '', message]. */
function yt_playlist_create(string $title, string $desc = '', string $privacy = 'public'): array {
  [$st, $j] = yt_api('POST', 'playlists', ['part' => 'snippet,status'], ['snippet' => ['title' => $title, 'description' => $desc, 'defaultLanguage' => 'en'], 'status' => ['privacyStatus' => $privacy]]);
  if ($st === 200 && !empty($j['id'])) { yt_log('playlist created: ' . $title . ' (' . $j['id'] . ')'); return [$j['id'], 'ok']; }
  return ['', 'Playlist not created: ' . yt_err($j)];
}
/** Add a video to a playlist (position optional, 0 = first). Returns [ok, message]. */
function yt_playlist_add(string $pl, string $video, ?int $pos = null): array {
  $sn = ['playlistId' => $pl, 'resourceId' => ['kind' => 'youtube#video', 'videoId' => $video]]; if ($pos !== null) $sn['position'] = $pos;
  [$st, $j] = yt_api('POST', 'playlistItems', ['part' => 'snippet'], ['snippet' => $sn]);
  return [$st === 200, $st === 200 ? 'ok' : yt_err($j)];
}
/** Upload a server file. $meta: title, description, tags[], privacy (public|unlisted|private), kids (bool), ai (bool: altered/synthetic),
 *  publish_at (RFC3339, needs privacy private), category (default 22). Returns [video id or '', message]. */
function yt_upload(string $file, array $meta): array {
  $t = yt_token(); if ($t === '') return ['', 'YouTube is not connected.'];
  if (!is_file($file)) return ['', 'File not found.'];
  $st = ['privacyStatus' => $meta['privacy'] ?? 'public', 'selfDeclaredMadeForKids' => !empty($meta['kids']), 'containsSyntheticMedia' => !empty($meta['ai'])];
  if (!empty($meta['publish_at'])) { $st['privacyStatus'] = 'private'; $st['publishAt'] = $meta['publish_at']; }
  $body = ['snippet' => ['title' => mb_substr((string)$meta['title'], 0, 100), 'description' => (string)($meta['description'] ?? ''), 'tags' => array_values((array)($meta['tags'] ?? [])), 'categoryId' => (string)($meta['category'] ?? '22'), 'defaultLanguage' => 'en'], 'status' => $st];
  $size = filesize($file);
  $ch = curl_init('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status');
  curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_HEADER => true, CURLOPT_TIMEOUT => 60, CURLOPT_POST => true, CURLOPT_POSTFIELDS => json_encode($body),
    CURLOPT_HTTPHEADER => ['Authorization: Bearer ' . $t, 'Content-Type: application/json; charset=UTF-8', 'X-Upload-Content-Type: video/*', 'X-Upload-Content-Length: ' . $size]]);
  $raw = (string)curl_exec($ch); $code = (int)curl_getinfo($ch, CURLINFO_RESPONSE_CODE); curl_close($ch);
  if ($code !== 200 || !preg_match('/^location:\s*(\S+)/mi', $raw, $m)) { $j = json_decode(substr($raw, strpos($raw, "\r\n\r\n") + 4), true) ?: []; return ['', 'Upload not started: ' . yt_err($j)]; }
  $fh = fopen($file, 'rb');
  $ch = curl_init(trim($m[1]));
  curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 1800, CURLOPT_PUT => true, CURLOPT_INFILE => $fh, CURLOPT_INFILESIZE => $size,
    CURLOPT_HTTPHEADER => ['Authorization: Bearer ' . $t, 'Content-Type: video/*']]);
  $raw = (string)curl_exec($ch); $code = (int)curl_getinfo($ch, CURLINFO_RESPONSE_CODE); curl_close($ch); fclose($fh);
  $j = json_decode($raw, true) ?: [];
  if (($code === 200 || $code === 201) && !empty($j['id'])) { yt_log('uploaded ' . $j['id'] . ': ' . $body['snippet']['title']); return [$j['id'], 'ok']; }
  return ['', 'Upload failed: ' . yt_err($j)];
}

/** A video's status: ['privacy' => public|private|unlisted, 'upload' => uploaded|processed|failed|rejected|deleted, 'publish_at' => ...] or [] when gone. */
function yt_video_status(string $vid): array {
  [$st, $j] = yt_api('GET', 'videos', ['part' => 'status', 'id' => $vid]);
  if ($st !== 200) return ['error' => yt_err($j)];
  $v = $j['items'][0]['status'] ?? null; if (!$v) return [];
  return ['privacy' => $v['privacyStatus'] ?? '', 'upload' => $v['uploadStatus'] ?? '', 'publish_at' => $v['publishAt'] ?? '', 'why' => $v['rejectionReason'] ?? ($v['failureReason'] ?? '')];
}
function yt_video_delete(string $vid): bool { [$st] = yt_api('DELETE', 'videos', ['id' => $vid]); if ($st === 204) yt_log('deleted ' . $vid); return $st === 204; }
/** Set a custom thumbnail from an image URL (JPG/PNG, under 2 MB). Returns [ok, message]. */
function yt_thumb_set(string $vid, string $url): array {
  $t = yt_token(); if ($t === '') return [false, 'YouTube is not connected.'];
  $ch = curl_init($url); curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_FOLLOWLOCATION => true, CURLOPT_TIMEOUT => 40]);
  $img = (string)curl_exec($ch); $ct = (string)curl_getinfo($ch, CURLINFO_CONTENT_TYPE); curl_close($ch);
  if ($img === '' || strlen($img) > 2000000) return [false, 'Thumbnail image missing or over 2 MB.'];
  $ch = curl_init('https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=' . rawurlencode($vid));
  curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 60, CURLOPT_POST => true, CURLOPT_POSTFIELDS => $img,
    CURLOPT_HTTPHEADER => ['Authorization: Bearer ' . $t, 'Content-Type: ' . (stripos($ct, 'png') !== false ? 'image/png' : 'image/jpeg')]]);
  $raw = (string)curl_exec($ch); $code = (int)curl_getinfo($ch, CURLINFO_RESPONSE_CODE); curl_close($ch);
  return [$code === 200, $code === 200 ? 'ok' : yt_err(json_decode($raw, true) ?: [])];
}
function yt_quota_hit(string $msg): bool { return (bool)preg_match('/quota|rateLimit|uploadLimitExceeded/i', $msg); }

// ---- Admin → YouTube
function yt_admin_post(string $a): string {
  if (!is_admin_email(me())) return 'Only owners and admins can change the YouTube connection.';
  if ($a === 'yt_save') {
    $id = trim((string)($_POST['client_id'] ?? '')); $sec = trim((string)($_POST['client_secret'] ?? ''));
    if ($id === '') { $id = yt_cfg()['client_id']; if ($sec === '') return 'Nothing to save: both boxes were empty.'; }   // ID box is never prefilled (Joseph)
    if (!preg_match('/^[\w.-]+\.apps\.googleusercontent\.com$/', $id)) return 'That doesn\'t look like a Google client ID (it ends in .apps.googleusercontent.com).';
    $c = yt_cfg(); if ($sec === '' && $c['client_secret'] === '') return 'Please paste the client secret too.';
    store_update('youtube', function (&$d) use ($id, $sec) { if (($d['client_id'] ?? '') !== $id) { $d['refresh'] = ''; $d['access'] = ''; $d['channel'] = []; } $d['client_id'] = $id; if ($sec !== '') $d['client_secret'] = $sec; });
    yt_log('Google keys saved by ' . me());
    return 'Google keys saved. Now press Connect YouTube.';
  }
  if ($a === 'yt_connect') {
    $c = yt_cfg(); if ($c['client_id'] === '' || $c['client_secret'] === '') return 'Paste the Google client ID and secret first.';
    $_SESSION['yt_state'] = bin2hex(random_bytes(16)); return '__go:' . yt_auth_url($_SESSION['yt_state']);
  }
  if ($a === 'yt_paste') {   // Bluehost's firewall (Mod_Security) blocks Google's return link, so Joseph pastes it here; the page's JS sends only state + code
    $st = (string)($_POST['state'] ?? ''); $code = trim((string)($_POST['code'] ?? '')); $want = (string)($_SESSION['yt_state'] ?? '');
    if ($code === '') return 'I couldn\'t find the sign-in code in what you pasted. Press Connect YouTube again, allow access, then copy the whole address of the page you land on.';
    if ($want === '' || !hash_equals($want, $st)) return 'That sign-in link is from an older try. Press Connect YouTube again.';
    unset($_SESSION['yt_state']); return yt_finish($code);
  }
  if ($a === 'yt_disconnect') {
    $c = yt_cfg(); if ($c['refresh'] !== '') yt_post_form('https://oauth2.googleapis.com/revoke', ['token' => $c['refresh']]);
    store_update('youtube', function (&$d) { $d['refresh'] = ''; $d['access'] = ''; $d['access_exp'] = 0; $d['channel'] = []; });
    yt_log('disconnected by ' . me()); return 'YouTube disconnected.';
  }
  if ($a === 'yt_test') {
    [$st, $j] = yt_api('GET', 'playlists', ['part' => 'snippet,contentDetails', 'mine' => 'true', 'maxResults' => 50]);
    if ($st !== 200) return 'Test failed: ' . yt_err($j);
    return 'Working. Your channel has ' . count($j['items'] ?? []) . ' playlist(s): ' . implode(', ', array_map(fn($p) => ($p['snippet']['title'] ?? '') . ' (' . ($p['contentDetails']['itemCount'] ?? 0) . ')', array_slice($j['items'] ?? [], 0, 12))) . '.';
  }
  return 'Unknown action.';
}
function yt_admin_view(): void {
  $c = yt_cfg(); $ok = $c['refresh'] !== ''; $ch = $c['channel'];
  echo '<h1>YouTube <span>direct</span></h1><p class="hint">A direct line from this portal to your YouTube channel (YouTube Data API), next to Upload-Post. Used for playlists, uploads and channel settings.</p>';
  echo '<section class="q"><h3>Status</h3><p>' . ($ok ? '<b style="color:#1a7f37">Connected</b>' . ($ch ? ' to <b>' . h($ch['title']) . '</b>' . ($ch['subs'] !== '' ? ' · ' . h(number_format((int)$ch['subs'])) . ' subscribers' : '') . ($ch['videos'] !== '' ? ' · ' . h(number_format((int)$ch['videos'])) . ' videos' : '') : '') : '<b>Not connected yet.</b>') . '</p>';
  if (!is_admin_email(me())) { echo '<p class="hint">Only owners and admins can change this.</p></section>'; return; }
  if ($ok) echo '<form method="post" style="display:inline">' . csrf_field() . '<input type="hidden" name="a" value="yt_test"><button class="pill" type="submit">Test the connection</button></form> '
    . '<form method="post" style="display:inline">' . csrf_field() . '<input type="hidden" name="a" value="yt_disconnect"><button class="ghostbtn" type="submit" onclick="return confirm(\'Disconnect YouTube?\')">Disconnect</button></form>';
  echo '</section><section class="q"><h3>1. Google keys</h3><p class="hint">From Google Cloud → APIs &amp; Services → Credentials → your OAuth client (Web application). '
    . 'Its <b>Authorized redirect URI</b> must be exactly:</p><p><code style="user-select:all">' . h(yt_redirect_uri()) . '</code></p>'
    . '<form method="post" class="yt-f">' . csrf_field() . '<input type="hidden" name="a" value="yt_save"><label>Client ID' . ($c['client_id'] !== '' ? ' <span class="opt">(saved; leave empty to keep it)</span>' : '') . '<input name="client_id" value="" autocomplete="off" placeholder="' . ($c['client_id'] !== '' ? 'Saved' : '1234…apps.googleusercontent.com') . '"></label>'
    . '<label>Client secret' . ($c['client_secret'] !== '' ? ' <span class="opt">(saved; leave empty to keep it)</span>' : '') . '<input name="client_secret" type="password" autocomplete="off" value=""></label><button class="pill" type="submit">Save keys</button></form></section>';
  echo '<section class="q"><h3>2. Connect</h3><p class="hint">Sign in with the Google account that owns the channel. If Google says the app isn\'t verified, click <b>Advanced</b>, then <b>Go to App Planet (unsafe)</b>: it\'s your own app.</p>'
    . '<form method="post">' . csrf_field() . '<input type="hidden" name="a" value="yt_connect"><button class="pill" type="submit"' . ($c['client_id'] === '' ? ' disabled' : '') . '>' . ($ok ? 'Connect again' : 'Connect YouTube') . '</button></form>'
    . '<h3 style="margin-top:18px">3. If you see "Not Acceptable!"</h3><p class="hint">After you allow access, the site\'s firewall may show a <b>Not Acceptable!</b> page. That\'s fine: tap the address bar on that page, copy the whole address, come back here and paste it below.</p>'
    . '<form method="post" class="yt-f" id="ytP">' . csrf_field() . '<input type="hidden" name="a" value="yt_paste"><input type="hidden" name="state" value=""><input type="hidden" name="code" value="">'
    . '<label>Address of the page you landed on<textarea id="ytU" rows="3" autocomplete="off" placeholder="Paste the address here"></textarea></label><button class="pill" type="submit">Finish connecting</button></form>'
    . '<script>document.getElementById("ytP").addEventListener("submit",function(e){var t=document.getElementById("ytU").value.trim(),q=t.indexOf("?")>=0?t.slice(t.indexOf("?")+1):t;q=q.split("#")[0];var p=new URLSearchParams(q);this.state.value=p.get("state")||"";this.code.value=p.get("code")||"";if(!this.code.value){e.preventDefault();alert("That address has no sign-in code. Copy the whole address of the Not Acceptable page.");}});</script></section>';
  $L = array_reverse(array_slice($c['log'], -8));
  if ($L) { echo '<section class="q"><h3>Recent activity</h3><ul class="dl">'; foreach ($L as $l) echo '<li><span>' . h(date('M j, g:i a', strtotime($l['at']))) . ' · ' . h($l['what']) . '</span></li>'; echo '</ul></section>'; }
  echo '<style>.yt-f{display:grid;gap:10px;max-width:560px}.yt-f input,.yt-f textarea{display:block;width:100%;margin-top:4px;font:inherit}</style>';
}
