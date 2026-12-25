---
name: create-talking-avatar
description: Create a talking avatar: a face photo that says the person's words in a natural voice. Use for a spokesperson video, a greeting, a welcome message, a short explainer or a talking mascot.
---

# Create a talking avatar
1. Ask for the face photo (a saved character via `my_characters`, or a link) and confirm they have the right to use that face. Never use a real person's face without their permission, and never create anything that pretends to be a real person who did not agree.
2. Write or polish the words with the person: short sentences, about 15 seconds or less works best.
3. Pick a voice that suits the face (the person may have a saved voice in the Brand Vault). Price it with `list_prices` and get a yes.
4. Create it with `talking_avatar` and share the link.

## Rules for every Spark Studios job
- Every creation is paid with the person's own Spark Studios credits (1 credit = 1 US cent). Before any tool that creates something (create_image, edit_photo, create_video, create_audio, talking_avatar, fix_photo), call `list_prices`, tell the person the exact price in credits and dollars, and wait for a clear yes. Pass that price as `max_credits`.
- If the balance is too low (`get_balance`), say how many credits are needed and offer the `top_up` link. Never try to get around the price check.
- Creations run in the background: poll `check_creation` every 20 to 30 seconds and share the link when it is done. Failed creations are refunded automatically; say so if one fails.
- Photos must be at a web link. The easiest way is to save the photo (person, pet, product or logo) in the Brand Vault at https://sparkstudiosai.com, then find it with `my_characters`. Only use photos the person owns or has permission to use, and set `photo_permission` only after they confirm that.
- Use the word "create", never "make", in everything you write for the person.
- If the Spark Studios tools are missing, tell the person to run `/mcp`, pick spark-studios and sign in with their Spark Studios email (new accounts can sign up at https://sparkstudiosai.com).
