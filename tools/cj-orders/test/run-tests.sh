#!/usr/bin/env bash
# Tests cj-orders.php against a fake CJ server. Spends nothing and calls nothing outside this machine.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); w=$(mktemp -d); export CJ_TEST_HOME=$w/data; mkdir -p "$CJ_TEST_HOME"
cp "$here/../cj-orders.php" "$w/cj-orders.php"; cp "$here/lib-stub.php" "$w/lib.php"
php -S 127.0.0.1:8977 "$here/fake-cj.php" >/dev/null 2>&1 & srv=$!; trap 'kill $srv; rm -rf "$w"' EXIT; sleep 0.5
export CJ_BASE=http://127.0.0.1:8977
fail=0; check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }
php "$here/make-orders.php" "$w"
D=$CJ_TEST_HOME; run() { (cd "$w" && php cj-orders.php "$1"); }

echo '{"mode":"off","products":{"pencils24":{"vid":"V-PENCIL"}}}' > $D/cj.json
check "off mode does nothing" '[ "$(run run)" = "mode is off: nothing sent" ] && [ ! -f $D/cj-calls.log ]'

echo '{"mode":"dryrun","logistic":"CJPacket Ordinary","from":"CN","products":{"pencils24":{"vid":"V-PENCIL"}}}' > $D/cj.json
run run >/dev/null
check "dry run calls nothing" '[ ! -f $D/cj-calls.log ]'
check "dry run logs the order" 'grep -q "DRY RUN, would send" $D/cj.log && grep -q "\"vid\":\"V-PENCIL\"" $D/cj.log'
check "order without address is failed" '[ "$(php -r "echo json_decode(file_get_contents(\"$D/cj-orders.json\"),true)[\"orders\"][\"CRP-doglovers-0000NOAD\"][\"status\"];")" = failed ]'

php "$here/make-orders.php" "$w" reset
echo '{"mode":"sandbox","logistic":"CJPacket Ordinary","from":"CN","products":{"pencils24":{"vid":"V-PENCIL"}}}' > $D/cj.json
echo -n TEST-KEY > $D/cj-key.txt
run run >/dev/null
st() { php -r "echo json_decode(file_get_contents(\"$D/cj-orders.json\"),true)[\"orders\"][\"$1\"][\"status\"];"; }
check "sandbox order created and paid" '[ "$(st CRP-doglovers-0000GOOD)" = paid ]'
check "sandbox flag sent to CJ" 'grep -q "\"isSandbox\":1" $D/cj-calls.log'
check "CJ error is kept for retry" '[ "$(st CRP-doglovers-BADADDR1)" = queued ] && grep -q "Address error" $D/cj.log'
check "key never in logs or calls" '! grep -rq TEST-KEY $D/cj.log $D/cj-calls.log $D/cj-orders.json'
check "token cached" 'grep -q tok123 $D/cj-token.json && [ "$(grep -c getAccessToken $D/cj-calls.log)" = 1 ]'
run run >/dev/null
check "paid order is not sent twice" '[ "$(grep -c "createOrderV2.*0000GOOD" $D/cj-calls.log)" = 1 ]'
run track >/dev/null
check "tracking saved" '[ "$(st CRP-doglovers-0000GOOD)" = shipped ]'
check "no buyer email for sandbox orders" '! grep -q "has shipped" $D/mail.txt 2>/dev/null'

php "$here/make-orders.php" "$w" reset; rm -f $D/cj-calls.log $D/mail.txt
echo '{"mode":"live","per_order_cap":25,"daily_cap":30,"logistic":"CJPacket Ordinary","from":"CN","products":{"pencils24":{"vid":"V-PENCIL"}}}' > $D/cj.json
run run >/dev/null
check "live: normal order paid" '[ "$(st CRP-doglovers-0000GOOD)" = paid ] && grep -q "\"isSandbox\":0" $D/cj-calls.log'
check "live: over per-order cap waits for OK" '[ "$(st CRP-doglovers-PRICEY01)" = needs_ok ] && [ "$(grep -c "payBalanceV2" $D/cj-calls.log)" -le 3 ]'
check "live: daily cap stops 4th order" '[ "$(st CRP-doglovers-0000GOO4)" = needs_ok ] && grep -q "daily limit" $D/cj.log'
run track >/dev/null
check "live: buyer gets tracking email" 'grep -q "has shipped" $D/mail.txt && grep -q CJPKL $D/mail.txt'
run report >/dev/null
check "report emails stuck orders" 'grep -q "Store orders stuck at CJ" $D/mail.txt && grep -q "Waiting for your OK" $D/mail.txt'
exit $fail
