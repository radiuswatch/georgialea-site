---
name: restore-old-photo
description: Bring an old family photo back: sharpen it, repair it, add color and, if wanted, bring it to life as a short moving video. Use when someone has an old, faded, damaged or black-and-white photo.
---

# Restore an old photo
1. Ask for the photo link (or the Brand Vault item via `my_characters`) and confirm the person has the right to use it.
2. Offer the steps, each priced with `list_prices` before you start: (a) sharpen and enlarge with `fix_photo` (upscale); (b) repair scratches and add natural color with `edit_photo`, keeping every face exactly the same; (c) bring it to life with `create_video` from the restored photo (gentle, natural movement such as a smile or a turn of the head).
3. Get a yes for the steps they choose, run them in order (each uses the previous result) and share each link.

## Rules for every Spark Studios job
- Every creation is paid with the person's own Spark Studios credits (1 credit = 1 US cent). Before any tool that creates something (create_image, edit_photo, create_video, create_audio, talking_avatar, fix_photo), call `list_prices`, tell the person the exact price in credits and dollars, and wait for a clear yes. Pass that price as `max_credits`.
- If the balance is too low (`get_balance`), say how many credits are needed and offer the `top_up` link. Never try to get around the price check.
- Creations run in the background: poll `check_creation` every 20 to 30 seconds and share the link when it is done. Failed creations are refunded automatically; say so if one fails.
- Photos must be at a web link. The easiest way is to save the photo (person, pet, product or logo) in the Brand Vault at https://sparkstudiosai.com, then find it with `my_characters`. Only use photos the person owns or has permission to use, and set `photo_permission` only after they confirm that.
- Use the word "create", never "make", in everything you write for the person.
- If the Spark Studios tools are missing, tell the person to run `/mcp`, pick spark-studios and sign in with their Spark Studios email (new accounts can sign up at https://sparkstudiosai.com).
