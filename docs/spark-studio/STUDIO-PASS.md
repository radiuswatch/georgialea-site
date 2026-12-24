# Studio Pass and referral program: plan (draft, 2026-12-24)

Kimi's point 5. Nothing is built yet; this waits for Joseph's choices.

## Why
Credit packs are one-time buys. A monthly pass turns happy customers into steady income, and "no subscription needed"
stays true: the pass is optional, and packs keep working as today.

## The numbers it is based on
- 1 credit = 1¢. Our supplier cost is about 40 to 50% of the price on most tools (for example a 12-credit picture costs us
  about 6¢, a 5-credit picture about 1¢). Stripe takes about 3% + 30¢ a payment.
- Credits never expire, so unused pass credits simply stay in the account (no rollover rules needed).

## Studio Pass (monthly, cancel any time)
| Pass | Price a month | Credits a month | Bonus vs packs | Our margin at worst case (60% cost) |
|---|---|---|---|---|
| Starter | $9.99 | 1,100 | +10% | about $3 |
| Creator | $24.99 | 2,900 | +16% | about $6.50 |
| Business | $49.99 | 6,000 | +20% | about $12 |

Perks for every pass (all cheap for us, nothing we can't deliver):
- The bonus credits above, added on each renewal.
- A "Pass member" badge and a thank-you email each month with 3 ideas to make.
- Business pass only: 10% off the Business suite (10,000 credits becomes 9,000).

Not promised: faster queues, extra models or priority support (we can't guarantee them).

How it would work: Stripe subscriptions (we already do this for Home Tours plans), credits added by the renewal webhook
(same path as top-ups), "Manage or cancel" link to Stripe's customer page in the account menu.

## Referral program
- Every account gets a share link (sparkstudiosai.com/?r=CODE).
- The friend gets 100 extra welcome credits ($1) on top of the normal 10.
- The person who shared gets 500 credits ($5) when the friend makes their **first paid top-up or pass** of $10 or more.
- Real cost of a reward: about $2.50 (credits cost us roughly half), only after we've been paid.
- Abuse limits: no reward for the same device, card or email domain trick (same IP or same card as the referrer), max 20
  rewards a month per account, rewards reversed if the friend's payment is refunded or disputed.

## Decisions for Joseph
1. Pass prices and credits: as above, or different?
2. Business pass 10% off the Business suite: yes or no?
3. Referral rewards: $1 for the friend and $5 for the sharer, or different?
4. Build order: pass first, referrals first, or both together?
