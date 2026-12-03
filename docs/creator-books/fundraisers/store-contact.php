<?php
// Contact form on the Dog Lovers and Cat Lovers stores (Joseph, 2026-12-03: "Add a contact form on both store for questions").
// Emails the owner (PORTAL_NOTIFY) with Reply-To set to the person asking, then goes back to the store.
require_once __DIR__ . '/fundraiser-lib.php';
require_once __DIR__ . '/ratelimit.php';
$cid = in_array($_POST['c'] ?? '', FR_STORES, true) ? $_POST['c'] : '';
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST' || $cid === '') { http_response_code(404); exit('Not found'); }
form_rate_guard('store-contact', 6);
$back = '/' . $cid . '/store/';
if (!empty($_POST['website'])) { header('Location: ' . $back . '?sent=1#contact', true, 303); exit; }   // honeypot: pretend it worked
$name = clean($_POST['name'] ?? '', 80); $em = norm_email($_POST['email'] ?? '');
$msg = trim(preg_replace('/[^\P{C}\n\t]/u', '', str_replace("\r", '', cut((string)($_POST['msg'] ?? ''), 2000))));
$topic = FR_TOPICS[$_POST['topic'] ?? ''] ?? FR_TOPICS['other'];
if ($name === '' || !$em || $msg === '') { header('Location: ' . $back . '?sent=0#contact', true, 303); exit; }
$c = cs_creator($cid);
$ok = send_mail_text(PORTAL_NOTIFY, $c['name'] . ' store question: ' . $topic, "A question from the " . $c['name'] . " store (" . CS_SITE . $back . ").\n\nFrom: $name <$em>\nAbout: $topic\n\n$msg\n\nReply to this email to answer them.", $em);
header('Location: ' . $back . '?sent=' . ($ok ? '1' : '0') . '#contact', true, 303);
