<?php
/* Stripe sends people here after paying: add the credits (once) and go back to the studio. */
declare(strict_types=1);
require __DIR__ . '/lib.php';
$ok = st_settle_checkout((string)($_GET['sid'] ?? ''));
header('Cache-Control: no-store');
header('Location: ' . ST_SITE . '/' . ($ok ? '?paid=1#create' : '?paid=wait#create'), true, 303);
