# Security checklist for every build (rule 26)

Joseph, 2026-12-31: "All builds we create for inhouse or a customer should cover all of these possible issues so we don't
have to ever go back to check them." Every new site, page, app, tool or customer build passes each item below before it
goes live. Copy the working examples named here rather than writing new versions.

## Sign-in and admin
1. Admin pages check a long secret with `hash_equals` or an emailed one-time code. Never trust a header, cookie value or
   query flag on its own (no "skip login with a header"). Example: movie/admin/api.php, studio/admin/index.php.
2. Sign-in tokens are checked on the server every time (signature + expiry). Never decode a token without verifying it.
3. New accounts prove the email first (emailed code) before they get a session or anything free. Example: studio/api.php.
4. Login, code requests, sign-up and "forgot" forms give the same answer whether or not the email exists (no email
   enumeration). Say what happened in the email itself. Example: movie/start.php duplicate preview.
5. Password reset and sign-in links are built from a fixed site address constant, never from the Host header.

## Money and free things
6. Prices, plan amounts and credit amounts come from the server, never from the page. After checkout, fetch the payment
   from the provider (Stripe) and check paid status, amount, currency and our own order reference. Example: st_settle_checkout.
7. Each payment can be used for one order only (keep the used ids).
8. Free offers, trials, first-month discounts and referral rewards are once per person: check email AND card fingerprint
   (and network address where it helps). Referral rewards never go to the referrer's own card or email.
9. Promo codes are single-use or limited, and checked server-side.
10. Anything that costs us money per use (AI calls, previews, emails, texts) has a per-visitor limit per hour and per day and
    a site-wide daily cap.

## Data and files
11. Databases: row-level security on every table; functions that bypass it check who is calling; nothing callable by the
    public that should not be. Storage buckets private unless the files are meant to be public.
12. Every file name or path from a visitor is cleaned (basename / whitelist / hex id). No "../".
13. The server never fetches a web address a visitor typed, unless it is on a fixed allow-list.
14. Private data lives outside public_html. .git, .env, backups, logs, settings and README files are never downloadable
    (.htaccess deny). Secret files are mode 600.
15. Redirects only go to our own pages or an exact allow-list (no open redirects).

## Pages
16. HTTPS forced (HSTS), nosniff, and frame protection (X-Frame-Options or CSP frame-ancestors).
17. No outside scripts from a CDN: host our own copy (movie/vendor/). Payment and bot-check scripts are the only exception.
18. No source maps or debug output in production.
19. Chatbots and AI helpers hold only public facts in their instructions, accept only the user's own turns, and are rate-limited.
20. Forms have a honeypot and rate limit; webhooks check the provider's signature and a timestamp window.

## Watching
21. Report attack signs to the security log (sec_event) so the hourly security alert emails Joseph, and add the site's
    pages to the daily tools check (studio/health.php).
22. No subdomain points at a service we no longer use.
