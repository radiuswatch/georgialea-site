<?php
// Fake CJ API for tests (php -S 127.0.0.1:8977 fake-cj.php). Logs each call to $CJ_TEST_HOME/cj-calls.log.
$home = getenv('CJ_TEST_HOME'); $path = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
$body = json_decode((string)file_get_contents('php://input'), true) ?: [];
$tok = $_SERVER['HTTP_CJ_ACCESS_TOKEN'] ?? '';
file_put_contents("$home/cj-calls.log", $_SERVER['REQUEST_METHOD'] . " $path token=" . ($tok ? 'yes' : 'no') . ' ' . json_encode(array_diff_key($body, ['apiKey' => 1])) . "\n", FILE_APPEND);
header('Content-Type: application/json');
$ok = fn($d) => print json_encode(['code' => 200, 'result' => true, 'message' => 'Success', 'data' => $d]);
$bad = fn($m) => print json_encode(['code' => 1600100, 'result' => false, 'message' => $m, 'data' => null]);
if ($path === '/authentication/getAccessToken') { ($body['apiKey'] ?? '') === 'TEST-KEY' ? $ok(['accessToken' => 'tok123', 'accessTokenExpiryDate' => date('c', time() + 180 * 86400)]) : $bad('bad key'); return; }
if ($tok !== 'tok123') { $bad('not authorized'); return; }
if ($path === '/shopping/order/createOrderV2') {
  if (str_contains($body['orderNumber'], 'BADADDR')) { $bad('Address error'); return; }
  $cost = str_contains($body['orderNumber'], 'PRICEY') ? 40.0 : 9.85;
  $ok(['orderId' => 'CJ' . substr(md5($body['orderNumber']), 0, 8), 'shipmentOrderId' => 'SH' . substr(md5($body['orderNumber']), 0, 8), 'orderAmount' => $cost]); return;
}
if ($path === '/shopping/pay/payBalanceV2') { $ok(null); return; }
if ($path === '/shopping/order/getOrderDetail') { $ok(['orderId' => $_GET['orderId'], 'trackNumber' => 'CJPKL' . strtoupper(substr($_GET['orderId'], 2, 6)), 'logisticName' => 'CJPacket Ordinary']); return; }
$bad('unknown path');
