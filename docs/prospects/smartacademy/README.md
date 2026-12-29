# Smart Academy (smartacademy901.com): redesign concept

Joseph, 2026-12-19: "Take a good look at this site and let's give it a real face lift ... this is a prospective opportunity."

- **Concept (private preview, noindex):** https://georgialea.com/preview/smartacademy/ (server folder
  public_html/preview/smartacademy; photos in img/ come from their own WordPress media library and logo, resized).
- **Content:** only facts from their current site (home, about, curriculum, contact pages). Age groups follow their Curriculum
  page (3–12 months, 1–3, 3–5). The tour form is a demo (no sending).
- **Their current site:** WordPress 7.2 + Elementor/Elementor Pro (Hello Elementor theme), ElementsKit Lite, WooCommerce
  (unused shop/cart pages), Contact Form 7; Apache, PHP 7.4. Built by UrVoyce.
- **Problems found (pitch points):** Services and Book a Visit pages still have template lorem ipsum, a "Schedule A Visiit" typo
  and claims that aren't theirs ("over 15 years", "Award Winning"); home page parent reviews render blank and the safety section's
  photos are missing; ages 6 weeks vs 3 months; two emails (info@ vs a Gmail); copyright 2025; leftover WooCommerce pages.
- The preview page sets the host's `humans_21909` cookie first thing (same bot-check issue as the movie site).

## Bear store concept (2026-12-19)
Joseph: she wants a stuff-your-own teddy bear business; "build the store and add those bears and ... the clothing ... with
descriptions ... as a markup". Live at https://georgialea.com/preview/smartacademy/store/ (source: `store.html` here), linked from
the concept's nav, a promo band and the footer.
- Working name **Smart Bears Workshop** (original, not tied to any existing brand; she can rename it).
- Catalog (sample prices): 6 bears ($24–28, incl. "Sunny the Smart Bear" mascot), 12 outfits ($10–15, incl. a Smart Academy
  uniform), 6 accessories ($3–7), 6 extras (voice box, scent, sparkle heart, carry-home house, framed certificate, gift card),
  3 party/group packages (Little Party $249, Big Bear Bash $449, Class Field Trip $22/child).
- Bears and outfits are drawn in code (SVG layers), so every bear/outfit/accessory combination renders; no image credits used.
- "Build a friend" builder (bear + outfit + accessory + name, live price), category tabs, cart drawer saved in the browser.
  Checkout is not live: a banner says it's a preview. Real store options: Shopify (like the movie site) or Stripe Checkout.

## Product photos (2026-12-19)
- 25 AI product photos (Higgsfield, GPT Image, 25 credits ≈ $1.19): 6 bears, 12 outfits, 6 accessories, 1 workshop banner.
- All outfit and accessory photos use Honey Bear as the reference so the line looks consistent.
- Live at `preview/smartacademy/store/img/*.webp` (640px squares, workshop 1600x900); copies in `store-img/`.
- The shop grid uses the photos; the "Build a friend" builder, header mascot and cart thumbnails keep the drawn SVG bears
  (they need every bear/outfit/accessory combination). Extras keep their emoji icons.
- Backup of the previous live store page: /home1/thrypjmy/backups/smartacademy-store-index-20261219.html
- Workshop banner video (2026-12-19): Grok Lite, from the workshop photo. First try had cotton rising like smoke; redone so it stays in the tub (6 + 6 credits ≈ 57¢). Played forward then reversed
  for a seamless 12 s silent loop (`img/workshop-v2.mp4` — renamed so Cloudflare/phone caches cannot keep serving the first version; 2.7 MB, poster = workshop.webp; hidden for reduced-motion users).
  Backup of the page before this change: /home1/thrypjmy/backups/smartacademy-store-index-20261219b.html
- 2026-12-19: Joseph asked for the cotton to blow only inside the machine's box, nothing coming out: third version
  `img/workshop-v3.mp4` (6 more credits; video total 18 credits ≈ 86¢). v2 (still cotton) kept on the server and in store-img/.
- 2026-12-19: "lots more movement like wind tunnel": fourth version `img/workshop-v4.mp4` (fan whirls cotton inside the box,
  nothing escapes; camera pushes in close to the machine). 6 more credits; video total 24 credits ≈ $1.14. v2/v3 kept.
- 2026-12-19: Her "Parent Resources" menu renamed **Families** in the concept (dropdown): Parent Login and Registration
  (her Brightwheel links), Tennessee Licensing Requirements (her PDF), What Parents Say, Contact Us. Opens on hover/tap.

## Proposal (2026-12-29)
Joseph: recreate her own app using Brightwheel as the guide (about $5,000 total), tell her he is creating 30 ads for the center
now, and finish her husband's PaperChase app for $2,500. Page: https://appplanetusa.com/concepts/smartacademy-proposal/
(noindex; source `proposal/index.html`). App scope = the 3 parts in `childcare-app-plan.md`.
- PaperChase: live preview georgialea.com/preview/paperchase/ (single index.html + manifest + icons), Supabase project
  "paperchase" (zeuagxgapcnzydnyiojt): 13 edge functions (quotes, chains, charts, news, screener, AI opinion, buy, exits) and
  236 logged trades. Practice trading through the user's own Alpaca paper keys. The source is not in this repo yet: copy it in
  before starting the paid work.

- 2026-12-29 Joseph: app price raised to **$7,500** ($3,000 to get everything started, $4,500 at launch). PaperChase now shown as **Included** (no separate price).
