---
name: create-video-ad
description: Create a short video ad: a script, video shots and a voiceover, for a business, product, event or offer. Use when someone wants a promo video, a TikTok or Reels ad, a product video or to bring a photo to life for an ad.
---

# Create a video ad
1. Ask for the product or offer, the audience, the length (10 to 30 seconds is best), the shape (tall for TikTok, Reels and Shorts; wide for YouTube) and whether they want a voiceover.
2. Write a short script for free: 2 to 4 shots of about 5 seconds, each with what is seen and the spoken line. Show it and let the person change it.
3. Price everything with `list_prices` (one `create_video` per shot, plus one `create_audio` voiceover if wanted) and get a yes.
4. For a product or person that must look the same in every shot, start each shot from the same saved photo (`my_characters`). Create the shots, then the voiceover, and share every link.
5. Tell the person they can put the shots and voice together in the Episode builder at https://sparkstudiosai.com, or in any video app.

## Rules for every Spark Studios job
- Every creation is paid with the person's own Spark Studios credits (1 credit = 1 US cent). Before any tool that creates something (create_image, edit_photo, create_video, create_audio, talking_avatar, fix_photo), call `list_prices`, tell the person the exact price in credits and dollars, and wait for a clear yes. Pass that price as `max_credits`.
- If the balance is too low (`get_balance`), say how many credits are needed and offer the `top_up` link. Never try to get around the price check.
- Creations run in the background: poll `check_creation` every 20 to 30 seconds and share the link when it is done. Failed creations are refunded automatically; say so if one fails.
- Photos must be at a web link. The easiest way is to save the photo (person, pet, product or logo) in the Brand Vault at https://sparkstudiosai.com, then find it with `my_characters`. Only use photos the person owns or has permission to use, and set `photo_permission` only after they confirm that.
- Use the word "create", never "make", in everything you write for the person.
- If the Spark Studios tools are missing, tell the person to run `/mcp`, pick spark-studios and sign in with their Spark Studios email (new accounts can sign up at https://sparkstudiosai.com).
