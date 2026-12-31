<?php
// "✨ Let AI help me write it" under the movie's end message box (Joseph, 2026-12-31). Free for parents, no sign-in.
// Uses the studio's AI writing service; its key is read on the server from studio-data/config.json and never sent out.
// Limits: 8 tries per visitor per 15 minutes and 400 a day for the whole site.
declare(strict_types=1);
require __DIR__ . '/lib.php';
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
function out(int $code, array $a): never { http_response_code($code); echo json_encode($a); exit; }
if ($_SERVER['REQUEST_METHOD'] !== 'POST') out(405, ['ok' => false, 'error' => 'POST only']);

// rate limits (one locked file)
@mkdir(data_dir(), 0700, true);
$fh = fopen(data_dir() . '/write-rate.json', 'c+');
if (!$fh || !flock($fh, LOCK_EX)) out(503, ['ok' => false, 'error' => 'Please try again.']);
$hits = json_decode((string)stream_get_contents($fh), true) ?: [];
$now = time(); $me = substr(hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . 'movie-write'), 0, 16);
$hits = array_values(array_filter($hits, fn($x) => is_array($x) && $x[0] > $now - 86400));
$mine = count(array_filter($hits, fn($x) => $x[1] === $me && $x[0] > $now - 900));
if ($mine >= 8 || count($hits) >= 400) { flock($fh, LOCK_UN); out(429, ['ok' => false, 'error' => 'Please wait a few minutes and try again.']); }
$hits[] = [$now, $me];
ftruncate($fh, 0); rewind($fh); fwrite($fh, json_encode($hits)); fflush($fh); flock($fh, LOCK_UN); fclose($fh);

$name = clean_line((string)($_POST['name'] ?? ''), 40);
$rel = clean_line((string)($_POST['relationship'] ?? ''), 40);
$occ = clean_line((string)($_POST['occasion'] ?? ''), 60);
$text = clean_line((string)($_POST['text'] ?? ''), 150);

$cfg = json_decode((string)@file_get_contents('/home1/thrypjmy/studio-data/config.json'), true) ?: [];
$key = (string)($cfg['fal_key'] ?? '');
if ($key === '') out(503, ['ok' => false, 'error' => 'Sorry, that did not work. Please try again.']);

$rules = 'You write the short loving message shown at the end of a personalized children\'s movie, from a family member to the child. '
  . 'One or two short, warm sentences, at most 140 characters, easy for a child to understand. Use the child\'s first name once if it is given. '
  . 'Fit the occasion if one is given. If they already wrote something, keep their meaning and words where you can and only make it warmer and clearer. '
  . 'Never sign it with a name, never invent facts, plain words, one emoji at most, no quotation marks, no hashtags. Reply with the message only.';
$prompt = ($name !== '' ? "Child's first name: $name\n" : '') . ($rel !== '' ? "From: the child's $rel\n" : '')
  . ($occ !== '' ? "Occasion: $occ\n" : '') . 'What they wrote: ' . ($text !== '' ? $text : '(nothing yet)');

$ch = curl_init('https://fal.run/fal-ai/any-llm');
curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 40, CURLOPT_POST => true,
  CURLOPT_HTTPHEADER => ['Authorization: Key ' . $key, 'Content-Type: application/json'],
  CURLOPT_POSTFIELDS => json_encode(['model' => 'google/gemini-2.5-flash', 'system_prompt' => $rules, 'prompt' => $prompt])]);
$r = json_decode((string)curl_exec($ch), true); $code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
$t = trim(preg_replace(['/["\x{201C}\x{201D}#*]/u', '/^(here is|here\'s)[^:\n]*:\s*/i', '/\s+/u'], ['', '', ' '], (string)($r['output'] ?? '')));
if ($code !== 200 || $t === '') out(502, ['ok' => false, 'error' => 'Sorry, that did not work. Please try again.']);
if (mb_strlen($t) > 150) { $t = mb_substr($t, 0, 150); if (preg_match('/^(.*[.!?])\s/su', $t, $m) && mb_strlen($m[1]) > 60) $t = $m[1]; }
out(200, ['ok' => true, 'text' => $t]);
