# Emma & Bailey 24-color pencils + 24 crayons (store products, drop ship)

Status 2026-12-04: box front draft 1 made (Higgsfield media 6c4ef76c-a5a9-4c62-92e3-6e30d28cbd5f, 2400x1200).
Crayon box front + reference sheets for CJ made the same day (Higgsfield media: pencils ref 57191fef,
crayons ref 2fdfa6ec, crayon box d7db147d; render script ~/pencils/render.py in the sandbox). Joseph wants both sold.
CJ account exists (user appplanetusa, made 2026-11-30); the CJ Shopify app is on the Zuri Vale Fit store, NOT the
Dog Lovers store (our own portal), so orders will go to CJ by API (planned: auto order + pay from CJ wallet + tracking email).
Waiting on Joseph: CJ Dropshipping account + Shopify connected, then a CJ sourcing request (text below).

## Brand
- Name on pack: "Emma & Bailey" / "COLORED PENCILS" / "24 COLORS" / "Color along with the show!"
- Colors: Magic Book green (gradient #1A6030 to #2E8642), gold #FFCD46 with dark brown outline #46280A,
  white text with dark green outline #143C1E, warm gold sparkles #FFE28C.
- Font: Fredoka (Google Fonts, OFL), Bold for the name, SemiBold for the rest.
- Art: Emma face sheet (image job 0c86f7c2) and Bailey front sheet (image job a6210782), cut out locally (GrabCut).
  Sandbox: ~/pencils (box_front.png, cutouts, render script inline in the session).

## Supplier route
- CJ Dropshipping: stock 24-color set + CJ custom packaging (claims MOQ from 1, packaging bought up front and stored),
  ships each order, Shopify app. Printing on the pencils themselves is unconfirmed (ask the CJ agent).
- Fallbacks: promo distributor (e.g. Quality Imprint 24-count, MOQ 96, no drop ship); factory OEM (MOQ ~3,000).
- Kids' product (US): needs third-party test report + Children's Product Certificate (CPSIA) and ASTM D-4236 label.

## CJ sourcing request text
24-color colored pencil set for kids, pre-sharpened, non-toxic, in a custom printed box with our logo. Need US
shipping, CPSIA test report and Children's Product Certificate, ASTM D-4236 label. Please quote per-unit cost,
custom box cost and minimum, and shipping time to the US.

## To do
- Back of box: safety label, age 3+, "Watch Emma & Bailey" + store URL, barcode space; exact sizes from CJ's box template.
- No prices in ads (standing rule). Product page in Shopify once CJ is connected.

## Auto-orders to CJ (2026-12-04)
Test-mode module built and tested, not deployed: `tools/cj-orders/` (README has the plan). Blocker for Joseph: the store's Stripe
Managed Payments covers digital products only, so the pencils need a normal Stripe checkout with shipping and a sales-tax decision.
