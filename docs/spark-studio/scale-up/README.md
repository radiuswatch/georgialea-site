# Spark Studios scale-up kit (on standby)

Joseph, 2026-12-25: "add to our todo list the registration to the larger usage companies so when I hit 15k a month that we
are ready to go if that's something that can be built and placed on standby let's do it". Mimi's suggestion (pasted by Joseph the
same day) is section A below.

Trigger (Joseph, 2026-12-26: "Make the sales reach $5k"): studio sales reach $5,000 in a month → start these, in this order.
The hourly watch (studio/watch.php, part 4b) emails Joseph at $4,000 (get ready) and at $5,000 (start), once each month.

| # | Service (what it does for us) | Why it matters at $5k+/month | What to apply for |
|---|---|---|---|
| 1 | fal.ai (every picture, video and voice) | The biggest cost (most of each sale). Busy times hit its default limit on jobs running at once. | Enterprise / volume plan: higher concurrency, volume discount, invoice billing, a support contact. |
| 2 | Google YouTube Data API (our own uploads to Emma and Bailey, App Planet USA, Spark) | 10,000 units a day is about 6 uploads for all channels together. | Quota increase through Google's audit form (needs the privacy policy and a short screen recording of the admin). Can be done early. |
| 3 | Hosting (Bluehost shared) | Shared hosting throttles busy sites and its firewall blocks some requests (the 406 pages). | Move the studio to a VPS or a managed PHP host, or Cloudflare in front for caching and attack protection. |
| 4 | Stripe (payments) | Card fees are the second cost. | Ask Stripe for volume pricing (usually from about $80k–100k a month, but ask at $5k with a growth chart); turn on Radar rules for fraud. |
| 5 | Upload-Post (social posting) | More creators and posts per day hit plan limits; YouTube through it shares a limit. | The next plan up, or the business plan. |
| 6 | Brevo (studio emails) | Sign-in codes and tips emails grow with every new account. | The plan above the free daily limit, with a dedicated sending domain check. |

Ready now (no cost): this list, plus each application's wording drafted when the trigger is near.
Built 2026-12-26: the monthly sales alert (see the trigger line above). Sales are counted from the studio ledger:
studio-data/ledger.jsonl; top-ups come from Stripe through paid.php / hook.php).

## A. Direct enterprise / volume agreements with the model owners (Mimi)
Today every model runs through fal.ai. At scale, going direct to the owner of our most used models can cut the cost per second.
The catch (Mimi): these usually need a monthly commitment (often $5k–$50k+ a month) and a sales call, so they fit at scale,
not at launch. Start the talks at the $5k trigger; sign only when our monthly spend on that model covers the commitment.

| Model owner | Route | Our use today | Notes |
|---|---|---|---|
| ByteDance (Seedance 2.5, OmniHuman) | BytePlus ModelArk, the enterprise API | Seedance 2.5: every talking scene (top model, rule 12). OmniHuman: talking photos. | Volume tiers lower the per-second price a lot. Biggest saving for us: talking scenes are our most expensive creations. |
| Kuaishou (Kling 3 Pro) | Kling's official International API, commercial terms | Kling 3 Pro: every moving shot | Ask for the commercial / enterprise plan and a volume price. |
| Google (Veo) | Vertex AI, committed-use contracts | Not used in the studio today | Only matters if we add Veo as a model; keep on the list. |
| OpenAI (GPT Image 2) | OpenAI API, usage tiers / enterprise | GPT Image 2: every picture | Tiers rise automatically with spend; ask sales at volume. |

How a switch would work (build only when a contract is close): the studio already keeps every model in one place
(studio/models.php). A direct route is a new entry for the same model with the owner's address and key; customers see no change
(no supplier names shown). Test each switch on owner-only drafts first and keep every QA check (rules 11 and 12).

## B. Standby checklist
1. [x] Monthly sales alert: emails Joseph at $4,000 and $5,000 (built 2026-12-26, studio/watch.php part 4b).
2. [ ] YouTube quota increase application (can be done now).
3. [ ] fal.ai enterprise / volume plan conversation.
4. [ ] BytePlus ModelArk (Seedance, OmniHuman) volume quote.
5. [ ] Kling International API commercial quote.
6. [ ] OpenAI usage tier / sales contact for GPT Image 2.
7. [ ] Hosting move plan (VPS or Cloudflare in front).
8. [ ] Stripe volume pricing request + Radar rules.
9. [ ] Upload-Post and Brevo plan upgrades.
