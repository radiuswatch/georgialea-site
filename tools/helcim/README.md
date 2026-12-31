# Helcim card checkout (switched off)

> **Status 2026-12-31: Helcim declined the application, so this checkout will not be used.** It stays switched off. Stripe stays the
> payment service; Joseph may apply to Square later (much of this code, server-side confirm and webhook checks, would carry over).


Built 2026-12-31 at Joseph's request ("Build the Helcim checkout switched off for now"). Account: Pegasus Community Health
Services LLC, DBA App Planet USA. Stripe stays on everywhere; nothing here is live or uploaded yet.

## Files
- `helcim.php`: shared library. `helcim_on($site)` is false unless the server config has an API token AND `"enabled": {"<site>": true}`.
  `helcim_start()` opens Helcim's card form, `helcim_confirm()` checks the payment with Helcim itself (APPROVED, purchase, USD,
  at least the order amount, transaction used once), `helcim_webhook_ok()` checks webhook signatures, `helcim_refund()`, `helcim_cleanup()`.
- `helcim-pay.js`: the page side. `HelcimPay.open({endpoint, ref, onPaid, onError})` loads Helcim's secure card window
  (card numbers never reach our servers).
- `pay-example.php`: the endpoint each site copies as its own `pay.php`; the site supplies `site_order()` (price from its own
  order record, never from the browser) and `site_paid()`. Also takes Helcim's webhook and logs payments a page never confirmed.

## Server config (never in this repo)
`/home1/thrypjmy/portal-data/helcim.json`, mode 600:
`{"api_token": "...", "webhook_verifier_token": "...", "enabled": {"movie": false}}`
Working files: `/home1/thrypjmy/portal-data/helcim/` (open checkouts, used transactions, unmatched.log).

## Plan (Joseph, 2026-12-31: "All sites will move at the same time keeping stripe as a backup")
Every App Planet site moves to Helcim on the same day; Stripe stays as the backup button. Stripe checkouts to switch:
- One-time: Spark credits (studio/api.php), AI books (studio/books.php), studio/watch.php, the movie site (movie/lib.php),
  single Home Tours (appplanetusa portal listing-video.php, server only).
- Monthly: Studio Pass (studio/pass.php), Coloring Club (docs/creator-books/coloring-club), Home Tours plans (listing-video.php).
  These need Helcim's recurring payments, not just the card form: build that before switch day, or keep these on Stripe.
- Not included: ClipNow (clipper/) belongs to CLIP NOW LLC, not Pegasus, so it needs its own Helcim account or stays on Stripe.
  The Shopify store uses Shopify's own checkout.

## Turning it on (after Helcim approves the account)
1. Joseph creates an API token in Helcim (All Tools > Integrations > API Access) and saves it through the secure credential form
   (never in chat). Webhook: All Tools > Integrations > Webhooks, event cardTransaction, URL = the site's pay.php (the URL must not
   contain the word "Helcim"); its verifier token goes in the config too.
2. Joseph picks the sites. For each: copy pay-example.php as the site's pay.php, fill in the two functions, add a "Pay by card"
   button that calls HelcimPay.open. Keep the Stripe button as the backup.
3. Test with one small real payment, refund it, check the money reaches the bank, then set `"enabled": {"<site>": true}`.

## Notes
- Sales tax: the movie site's Stripe checkout uses Stripe Managed Payments, which handles sales tax. Helcim does not, so check
  the tax side before moving those sales.
- Tests: a fake Helcim server checked off/on switching, start, declined, underpaid, approved with hash, replay, webhook
  signatures and refunds (all pass). The browser card window itself is first tried for real at step 3.
- Docs: https://devdocs.helcim.com/docs/overview-of-helcimpayjs
