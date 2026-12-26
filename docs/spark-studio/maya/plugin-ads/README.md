# Plugin ads: Maya (coffee shop) and Darius (gym), 2026-12-25

Joseph: "make two more ads with Darius and Maya promoting the plugin itself highlighting all it's features", "Maya in a coffee
stop with lots of people Darius at the gym finishing lifting weights", "Change business owners to Creators", "Start Maya's
lines with the same Creators". Go 1904 (2 x 6 pictures + 2 x 946 Seedance 2.5 talking shots).

Steps:
1. New looks: edit_photo (gptedit) from each character's office picture: Maya in an oatmeal sweater at a busy cafe, Darius
   in a gray tank at a dumbbell rack. Set as their Brand Vault pictures (setpics via tools/marketing/ck.sh; old file kept
   in file_prev, voice kept).
2. Talking shots: create_video seed25, 20 s, square, characters [name], prompt with the exact lines.
3. Phone recording of claude.html + the gallery: `node rec.cjs` (prints the section times; plans use them).
4. Darius: his mouth led his voice by 0.36 s, so the sound was moved 0.36 s earlier (ffmpeg -ss 0.36 on the audio input),
   then the first 0.8 s cut (his head turn there read as a talking mouth). Words come from faster-whisper on raw 16 kHz PCM
   (this PyAV can't open mp4 inside faster-whisper).
5. Build: `python3 ../news_ad.py --talk TALK.mp4 --rec tour.webm --words X-words.json --plan X-plan.json --card end-news.png
   --out X-plugin-ad.mp4 --fix '{"chatGBT":"ChatGPT"}'` (Darius: `{"10":"ten","brand":"Brand","vault.":"Vault."}`).
6. QA: both pass (qa.py --talking --script). Preview: appplanetusa.com/concepts/plugin-ads/
Lines:
- Maya: "Creators, did you know you can create pictures, videos and voiceovers without leaving your chat? Add Spark Studios to
  Claude or ChatGPT and just ask. Product ads in every size, a week of social posts, video ads with a voiceover, talking
  avatars, even old photo repair. You always see the price first. Try it at sparkstudiosai.com."
- Darius: "Creators, stop jumping between ten different apps. Spark Studios now works right inside Claude and ChatGPT. Type
  one sentence and it creates your product ads, social posts and video ads, using your own logo and products from your Brand
  Vault. Nothing is created until you say yes. Search Spark Studios for Claude."
Posting (after Joseph approves): creator sparkstudiosai, TikTok + Instagram + YouTube, caption starts with #ad, no prices.

Posted (Joseph, 2026-12-25: "Yes post the plugin ads to TikTok and instagram"): creator sparkstudios, TikTok + Instagram
only, 11:30 ET (the free slot after the news ads): Maya 2026-12-28, Darius 2026-12-29. Captions start with #ad, AI label on,
links sparkstudiosai.com/claude.html?a=spark-plugin-maya / ?a=spark-plugin-darius. Booked with addplug.php (same as the
news ads' addnews.php) through tools/marketing/ck.sh; both passed cr_check and are "approved" for the poster.

## Fix (2026-12-26): lip sync and end card
Step 4 above was wrong. The old lip sync measure (frame change) read a false 0.36 s slip, and moving the sound 0.36 s earlier
put Darius's voice about 0.3-0.4 s ahead of his lips. Joseph caught the same mistake on Maya's UGC ad. The Darius ad was also
missing its end card: the video track stopped at 18.8 s while the sound ran to 22.3 s (news_ad.py now holds the last frame).
Rebuilt from the unshifted raw clip, trimmed at 1.3 s (past his head turn), words re-timed (darius-words-fixed2.json, kept in
the scratchpad only). Checked by eye: his lips close on the b in "between" and "Brand" and the p in "product". The checker now
judges lip sync by mouth opening, only while the face is on screen, and catches a picture shorter than its sound.
Held as draft with the fixed file (stored spark-plugin-darius-v4.mp4) until Joseph's OK. Preview:
appplanetusa.com/concepts/spark-ads-fixed/
