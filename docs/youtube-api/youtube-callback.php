<?php
// Google sends Joseph back here after he signs in (Admin → YouTube → Connect). Owners and admins only; checks the state.
require_once __DIR__ . '/lib.php';
start_session();
if (!me() || !is_admin_email(me())) { header('Location: index.php?admin=1'); exit; }
require_once __DIR__ . '/youtube.php';
$st = (string)($_GET['state'] ?? ''); $want = (string)($_SESSION['yt_state'] ?? ''); unset($_SESSION['yt_state']);
if (!empty($_GET['error'])) $m = 'Google sign-in was cancelled (' . clean((string)$_GET['error'], 60) . ').';
elseif ($want === '' || !hash_equals($want, $st)) $m = 'That sign-in link expired. Press Connect YouTube again.';
else $m = yt_finish((string)($_GET['code'] ?? ''));
header('Location: admin.php?' . http_build_query(['tab' => 'youtube', 'm' => $m])); exit;
