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
