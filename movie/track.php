<?php
// Site tracker beacon (Joseph 2026-12-19: "add the same site tracking as I did for home tours"). Same cookie-free counter as the
// App Planet USA tours page: a visitor is counted once a day by a salted hash of day + IP + browser (nothing is stored that can
// name a person), with where they came from and what they clicked. Data: <data_dir>/stats/<day>.json, read by the admin's Movies tab.
// Always answers 204, so the page never waits on it or learns anything from it.
require __DIR__ . '/lib.php';
http_response_code(204);
if ($_SERVER['REQUEST_METHOD'] !== 'POST') exit;
$in = json_decode((string)file_get_contents('php://input', false, null, 0, 2000), true);
if (is_array($in)) mv_track($in);
