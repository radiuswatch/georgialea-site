<?php
// Test helper: queue sample paid orders through cj_queue() (as cs_deliver would). Arg 2 "reset" clears earlier orders.
putenv('CJ_TEST_HOME=' . $argv[1] . '/data');
require $argv[1] . '/cj-orders.php';
if (($argv[2] ?? '') === 'reset') @unlink(pd_dir() . '/cj-orders.json');
if (!is_file(pd_dir() . '/cj.json')) file_put_contents(pd_dir() . '/cj.json', '{"products":{"pencils24":{"vid":"V-PENCIL"}}}');
$addr = ['name' => 'Test Buyer', 'address' => ['line1' => '1 Main St', 'line2' => '', 'city' => 'Atlanta', 'state' => 'GA', 'postal_code' => '30301', 'country' => 'US']];
$mk = fn($ref, $cents, $ship = true) => ['id' => 'cs_test_' . $ref, 'client_reference_id' => $ref, 'amount_total' => $cents, 'payment_status' => 'paid',
  'customer_details' => ['email' => 'buyer@example.test', 'name' => 'Test Buyer'], 'collected_information' => $ship ? ['shipping_details' => $addr] : null];
foreach (['CRP-doglovers-0000GOOD' => 2499, 'CRP-doglovers-0000GOO2' => 2499, 'CRP-doglovers-PRICEY01' => 2499, 'CRP-doglovers-BADADDR1' => 2499,
  'CRP-doglovers-0000GOO3' => 2499, 'CRP-doglovers-0000GOO4' => 2499] as $ref => $c) cj_queue($mk($ref, $c), 'pencils24');
cj_queue($mk('CRP-doglovers-0000NOAD', 2499, false), 'pencils24');
cj_queue($mk('CRP-doglovers-0000GOOD', 2499), 'pencils24');   // duplicate webhook: must not double-queue
cj_queue($mk('CRP-doglovers-OTHER001', 999), 'ebook1');       // digital item: not a CJ product
