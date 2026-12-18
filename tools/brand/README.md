# Brand icons

`ap_icon.py` (2026-12-18): App Planet USA icons for a Shopify store, built from the real site icon
(https://appplanetusa.com/assets/appplanetusa-logo.png, 512 px; MASTER rule: real brand icon, never placeholder letters).
Upscaled 3x with OpenCV EDSR_x3 (opencv-contrib < 5, model from Saafke/EDSR_Tensorflow), font Fredoka (weight 600).
Outputs: app-planet-icon-1024.png (square store icon / Shop app / social), app-planet-favicon-512.png (Shopify favicon),
app-planet-logo-2400x800.png (header logo). Run from a folder with models/, fonts/ and ap/dl/ (see the script paths).

`eb_icon.py` (2026-12-18): Emma and Bailey store icon (1024 square, crayon-yellow background, Emma waving + Bailey,
white outline), favicon (512) and header logo (2133x800, transparent, name in Luckiest Guy, white with navy outline,
word "and"). Built from tools/gelato art (eb-3x.png = party art picture C cut out and upscaled 3x).
Shopify store xt0tep-42 renamed from "App Planet USA" to "Emma and Bailey" by Joseph (done 2026-12-18; brand logo + favicon set).
Uploaded to the store's Files (Content -> Files): emma-and-bailey-icon-1024.png, emma-and-bailey-favicon-512.png,
emma-and-bailey-logo.png. Shopify's Admin API cannot rename a store or set brand logo / live-theme favicon: Joseph does
those in admin. Upload note: Shopify staged PUT uploads fail (400) if an x-goog-acl header is sent; send only Content-Type.
