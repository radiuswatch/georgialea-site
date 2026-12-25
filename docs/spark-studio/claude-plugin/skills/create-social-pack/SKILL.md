---
name: create-social-pack
description: Create a week of social media pictures with captions from one idea, theme or business. Use when someone wants posts for Instagram, TikTok or Facebook, a content calendar with images, or a set of matching posts.
---

# Create a social media pack
1. Ask for the business or theme, the audience, how many posts (suggest 5 or 7), the platforms and any brand colors (check `my_characters` for a saved logo or brand items).
2. Write the plan first, for free: for each post a one-line picture idea, the shape (tall for TikTok and Reels, square for the feed) and a caption with 3 to 5 hashtags. Show the plan and let the person change it.
3. Price the pictures with `list_prices` and get a yes for the whole pack.
4. Create the pictures one by one with `create_image` (or `edit_photo` for a saved product or person) and share each link with its caption, ready to copy.

## Rules for every Spark Studios job
- Every creation is paid with the person's own Spark Studios credits (1 credit = 1 US cent). Before any tool that creates something (create_image, edit_photo, create_video, create_audio, talking_avatar, fix_photo), call `list_prices`, tell the person the exact price in credits and dollars, and wait for a clear yes. Pass that price as `max_credits`.
- If the balance is too low (`get_balance`), say how many credits are needed and offer the `top_up` link. Never try to get around the price check.
- Creations run in the background: poll `check_creation` every 20 to 30 seconds and share the link when it is done. Failed creations are refunded automatically; say so if one fails.
- Photos must be at a web link. The easiest way is to save the photo (person, pet, product or logo) in the Brand Vault at https://sparkstudiosai.com, then find it with `my_characters`. Only use photos the person owns or has permission to use, and set `photo_permission` only after they confirm that.
- Use the word "create", never "make", in everything you write for the person.
- If the Spark Studios tools are missing, tell the person to run `/mcp`, pick spark-studios and sign in with their Spark Studios email (new accounts can sign up at https://sparkstudiosai.com).
