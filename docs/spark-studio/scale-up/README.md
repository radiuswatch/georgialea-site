# Spark Studios scale-up kit (on standby)

Joseph, 2026-12-25: "add to our todo list the registration to the larger usage companies so when I hit 15k a month that we
are ready to go if that's something that can be built and placed on standby let's do it". He mentioned "Mimi's suggestions";
that message was not found in the session, so ask him to paste it and merge it in here.

Trigger: studio sales reach about $12,000 in a month (80% of $15k) → start these, in this order.

| # | Service (what it does for us) | Why it matters at $15k/month | What to apply for |
|---|---|---|---|
| 1 | fal.ai (every picture, video and voice) | The biggest cost (most of each sale). Busy times hit its default limit on jobs running at once. | Enterprise / volume plan: higher concurrency, volume discount, invoice billing, a support contact. |
| 2 | Google YouTube Data API (our own uploads to Emma and Bailey, App Planet USA, Spark) | 10,000 units a day is about 6 uploads for all channels together. | Quota increase through Google's audit form (needs the privacy policy and a short screen recording of the admin). Can be done early. |
| 3 | Hosting (Bluehost shared) | Shared hosting throttles busy sites and its firewall blocks some requests (the 406 pages). | Move the studio to a VPS or a managed PHP host, or Cloudflare in front for caching and attack protection. |
| 4 | Stripe (payments) | Card fees are the second cost. | Ask Stripe for volume pricing (usually from about $80k–100k a month, but ask at $15k with a growth chart); turn on Radar rules for fraud. |
| 5 | Upload-Post (social posting) | More creators and posts per day hit plan limits; YouTube through it shares a limit. | The next plan up, or the business plan. |
| 6 | Brevo (studio emails) | Sign-in codes and tips emails grow with every new account. | The plan above the free daily limit, with a dedicated sending domain check. |
| 7 | Direct model accounts (optional) | At high volume, going direct for the most used models can cost less than through fal. | Compare per-model prices first; only switch a model when the saving is real and quality stays the same (rule 12: top models only). |

Ready now (no cost): this list, plus each application's wording drafted when the trigger is near.
Optional to build: a monthly sales alert in the studio's daily job that emails Joseph at $12k and $15k (sales are in
studio-data/ledger.jsonl; top-ups come from Stripe through paid.php / hook.php).
