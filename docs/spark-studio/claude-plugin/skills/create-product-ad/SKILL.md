---
name: create-product-ad
description: Create ready-to-post ad pictures from one product photo or a product description: the product in a fresh scene, with sizes for every platform. Use when a small business wants product photos, ad pictures or a product shot for social media.
---

# Create a product ad
1. Ask for: the product (a saved Brand Vault item via `my_characters`, a photo link, or a description), who it is for, the mood or season, and where it will be posted.
2. Plan 1 to 3 scenes and the shapes needed: square (Instagram, Facebook), tall (TikTok, Reels, Stories), wide (YouTube, website). Write one short headline idea per scene, but keep words out of the picture itself unless the person asks.
3. Price it with `list_prices` (one `edit_photo` per scene when there is a product photo, otherwise `create_image`) and get a yes.
4. Create the pictures, keeping the real product exactly as it is: same shape, colors, label and logo. Share each link.
5. Offer next steps: more sizes, a short video of the product with `/spark-studios:create-video-ad`, or a caption for each platform (captions are free: write them yourself, starting with #ad when it is an ad).

## Rules for every Spark Studios job
- Every creation is paid with the person's own Spark Studios credits (1 credit = 1 US cent). Before any tool that creates something (create_image, edit_photo, create_video, create_audio, talking_avatar, fix_photo), call `list_prices`, tell the person the exact price in credits and dollars, and wait for a clear yes. Pass that price as `max_credits`.
- If the balance is too low (`get_balance`), say how many credits are needed and offer the `top_up` link. Never try to get around the price check.
- Creations run in the background: poll `check_creation` every 20 to 30 seconds and share the link when it is done. Failed creations are refunded automatically; say so if one fails.
- Photos must be at a web link. The easiest way is to save the photo (person, pet, product or logo) in the Brand Vault at https://sparkstudiosai.com, then find it with `my_characters`. Only use photos the person owns or has permission to use, and set `photo_permission` only after they confirm that.
- Use the word "create", never "make", in everything you write for the person.
- If the Spark Studios tools are missing, tell the person to run `/mcp`, pick spark-studios and sign in with their Spark Studios email (new accounts can sign up at https://sparkstudiosai.com).
