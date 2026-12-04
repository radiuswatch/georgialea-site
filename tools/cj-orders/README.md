# CJ auto-orders for the Dog Lovers store (TEST MODE, not deployed)

Joseph, 2026-12-04: "Can we have this all one process without me doing it manually". The Emma & Bailey pencils and
crayons are drop shipped by CJ Dropshipping. This module turns a paid store order into a paid CJ order and emails the buyer
the tracking number, with no manual steps.

```
Stripe checkout (with shipping address)  ->  cs_deliver() -> cj_queue()       [portal/creator-shop.php, 2 lines to add]
cron every 15 min: php cj-orders.php run    ->  CJ createOrderV2 (payType=3) -> money checks -> payBalanceV2
cron hourly:       php cj-orders.php track  ->  CJ getOrderDetail -> tracking number -> email to buyer (once)
cron daily:        php cj-orders.php report ->  email to Joseph only if an order is stuck
```

Modes (`portal-data/cj.json`, no secrets): `off`, `dryrun` (logs the exact order, calls nothing), `sandbox` (real CJ API
with `isSandbox=1`: CJ's fake payment, no wallet money, nothing ships), `live`. Live mode pays only when the CJ cost is under
the per-order limit, under the daily limit, and not more than the customer paid; otherwise the order waits as `needs_ok`
and shows in the daily email.

The API key goes in `portal-data/cj-key.txt`. Joseph pastes it himself. The code only sends it to CJ, and the tests check
that it never reaches a log or an order record.

Test: `tools/cj-orders/test/run-tests.sh` (fake CJ server on localhost, 17 checks; spends nothing).

## Before it can go live
1. **Stripe:** the store uses Stripe Managed Payments, which covers digital products only (physical goods are excluded;
   https://docs.stripe.com/payments/managed-payments/eligibility). The pencils need a normal Stripe Payments checkout with
   `shipping_address_collection` (US) and a physical-goods tax code, and Joseph decides how sales tax is handled
   (Stripe Tax or his accountant). Joseph's decision.
2. CJ quotes approved, product `vid`s filled into `cj.json` `products` (store item id -> CJ variant id).
3. Joseph pastes the API key, then one sandbox order end to end.
4. CJ wallet funded; set `per_order_cap` and `daily_cap`; switch to `live`.
5. Deploy: back up, copy `cj-orders.php` to `portal/`, add the `cj_queue()` call to `cs_deliver()` for physical items, add
   the three cron lines. Physical items are skipped by the digital download email.
