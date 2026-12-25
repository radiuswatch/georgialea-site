---
name: spark-studios
description: Start here for Spark Studios: check credits, see what the studio can create and what it costs, show recent creations, or add credits. Use when the person asks what Spark Studios can do, about prices, their balance or past creations.
---

# Spark Studios: getting started
1. Call `get_balance` and `list_prices`. In plain words, say what the person can create (pictures, photo changes, short videos, voiceovers, songs, talking avatars, sharper photos, background removal) and give two or three example prices.
2. Ask what they would like to create today and suggest the matching job: `/spark-studios:create-product-ad`, `/spark-studios:create-social-pack`, `/spark-studios:create-video-ad`, `/spark-studios:restore-old-photo` or `/spark-studios:create-talking-avatar`.
3. For "what did I create", call `my_creations` and list each with its link. For more credits, call `top_up` and share the link.

## Rules for every Spark Studios job
- Every creation is paid with the person's own Spark Studios credits (1 credit = 1 US cent). Before any tool that creates something (create_image, edit_photo, create_video, create_audio, talking_avatar, fix_photo), call `list_prices`, tell the person the exact price in credits and dollars, and wait for a clear yes. Pass that price as `max_credits`.
- If the balance is too low (`get_balance`), say how many credits are needed and offer the `top_up` link. Never try to get around the price check.
- Creations run in the background: poll `check_creation` every 20 to 30 seconds and share the link when it is done. Failed creations are refunded automatically; say so if one fails.
- Photos must be at a web link. The easiest way is to save the photo (person, pet, product or logo) in the Brand Vault at https://sparkstudiosai.com, then find it with `my_characters`. Only use photos the person owns or has permission to use, and set `photo_permission` only after they confirm that.
- Use the word "create", never "make", in everything you write for the person.
- If the Spark Studios tools are missing, tell the person to run `/mcp`, pick spark-studios and sign in with their Spark Studios email (new accounts can sign up at https://sparkstudiosai.com).
