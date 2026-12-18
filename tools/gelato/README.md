# Gelato print-on-demand: Emma & Bailey products

Approved by Joseph 2026-12-18 ("Go ahead with all five, use the party art"). Store: Gelato "Emma and Bailey"
(Shopify), id in `products.json`. Titles, descriptions, prices and Gelato US costs are in `products.json`.

| Product | Gelato product | Cost (US, no shipping) | Price |
|---|---|---|---|
| Kids tee | Tee Jays 1140B kids crewneck, white/heather/navy | $15.49 | $24.99 |
| 11 oz mug | mug_product_msz_11-oz_mmat_ceramic-white_cl_4-0 | $6.26 | $17.99 |
| 12x16 poster | flat 12x16 in, 200 gsm matte | $7.08 | $19.99 |
| Tote | classic tote, natural | $11.36 | $22.99 |
| 8x8 canvas | canvas 8x8 slim wood frame | $11.69 | $29.99 |
Kids hoodie left out: Gelato cost $55.74.

## Art
Source: party art "picture C", Higgsfield job a2b3646d-cc84-4657-8706-e22c3d91ee4c (1024 px). `cut.py` removes the
background (rembg isnet-general-use), `upscale.py` upscales 3x (OpenCV EDSR_x3, opencv-contrib < 5), `build.py` makes
the five print files (font Luckiest Guy; names say "and", white outline, white text with navy outline, as the party set).
Print files are NOT in git (14 MB); they were sent to Joseph in the session of 2026-12-18.

## Status / next steps
1. DONE 2026-12-18: Joseph reconnected the store; Gelato shows it **active** (16:44 UTC) and re-synced its products to
   Shopify at 16:46. The Shopify store xt0tep-42 is named **"App Planet USA"** in Shopify (Basic plan, USD); "Emma and
   Bailey" is only Gelato's label. Both sides show 71 products (33 active). The Shopify connector now points at this store
   (it was on Zuri Vale Fit, virvpg-9t, which needs a new sign-in to reach again).
2. Gelato's API cannot list or create templates (`/v1/templates` has no list route). Make one template per product in
   the dashboard from the print files and put the IDs in `products.json`.
3. `python3 create_products.py` (dry run), then `--publish`; then set the Shopify prices.

## Network (cloud sessions)
The Default environment allows ecommerce.gelatoapis.com, product.gelatoapis.com and d8j0ntlcm91z4.cloudfront.net, and
has the Gelato key saved for both Gelato hosts (header X-API-KEY). The clipnow.vip environment has it for *.gelatoapis.com.
