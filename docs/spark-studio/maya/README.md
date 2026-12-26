# Maya: Spark Studios ad spokesperson (Joseph, 2026-12-24)

Joseph: "Save this ai image I would like to use her and our narrators voice in ads going forward."

- **Who:** Maya, an AI-made person (not a real individual): early 30s, warm brown skin, natural curly hair, mustard sweater,
  plain warm beige background. Made with the studio's own Nano Banana tool.
- **Portrait (master):** `maya-portrait.png` (1024x1024). Live copy: `https://appplanetusa.com/studio/m/sABwB9JRpYyPPo1q.png`
  (use this public link as `photo_url` for talking videos).
- **Voice:** Evie, the Emma & Bailey narrator. In the studio's talking-avatar tool the voice id is `evie`; in Higgsfield
  Seed Audio it is `7a6845a2-5865-5669-a0ca-8fc8d8e96528`.
- **First video:** `maya-intro-960.mp4` (14 s, OmniHuman, 163 credits at cost). On the site as `studio/img/avatar4.mp4`
  (third talking avatar, "Voice: Evie").
  Words: "Hi, I'm Maya! This whole video started as one photo. I typed what I wanted to say, picked a voice, and Spark
  Studios did the rest. Try it with your own photo. It's that easy."
- **Rules for Maya ads:** same face every time (start from the portrait above, never regenerate her); Evie's voice only;
  ad rules still apply (#ad first, no prices, no supplier names); she appears in Spark Studios and App Planet ads, never on
  the Emma & Bailey channels.

## Natural version (Joseph 2026-12-24: "a bit more natural", "Her speaking is the big concern", "give her time to resonate")
- **Use this portrait from now on:** `maya-portrait-natural.png` (studio edit of the first one: real skin, window light, bookshelf
  and plant behind her). Higgsfield media `7983c371-a5cd-47b1-b6aa-5b2ae1d60eb0`.
- **Recipe (replaces the studio's quick talking tool, which made her mouth too wide and the voice flat):**
  1. seed_audio, voice Evie `7a6845a2-…`, prompt starting "Speak slowly and warmly, like a friendly woman chatting… unhurried,
     with a natural pause after each phrase:" then the line. About 0.7 credits.
  2. Check words (faster-whisper on a 16 kHz float array; the file path API is broken here). Keep pauses between sentences
     (about 0.6-0.75 s) but close pauses that split a phrase (about 0.25 s). Upload as mp3.
  3. Higgsfield Intone 720p 9:16, character_images = the natural portrait, audio_references = the line; prompt: one continuous
     medium close-up at home, warm and calm like a video call, small head movements, gentle mouth never exaggerated.
     About 84 credits for a 9 s line. Takes about 15 minutes.
- Test: `maya-line2-test.mp4` (line 2), preview appplanetusa.com/concepts/maya-test/.

## Rule: vary her locations (Joseph, 2026-12-24)
"When we make these ads in the future let's move them to different locations not all in the same place."
Every batch of Maya ads mixes settings: no single location for the whole batch. Make the setting photo first
with the studio's photo edit on maya-portrait-natural.png (same face, hair, sweater, natural phone-photo look; change
only the place), then lip-sync each line on the photo for its location. Locations so far:
- Home living room with bookshelf (maya-portrait-natural.png, studio m/WPM6KzqHH4BNxXCo.png)
- Her own bakery / coffee shop counter (maya-shop.png, studio m/M8PVwAwBBuHxt4RI.png)
- Home office desk (maya-office.png, studio m/cnLl0hbyxGGwfdfB.png): used for the Shoeshine Boy end card. Maya is saved in the Brand Vault with Evie's voice (2026-12-25), so Seedance 2.5 talking shots keep her voice.
- Outdoor café table, ready, not used yet (maya-cafe.png, studio m/PswiVoB7fk9vDosd.png)
Ideas for next time: a desk in a small office, a market stall, a car (parked), a park bench, a home office, a salon.
Ad builder: make_suite_ads.py (tall 1080x1920 + wide 1920x1080 with phrase captions and the Business suite end card).

## Batch 1: Business suite ads (posted 2026-12-26 to 2027-01-03, approved by Joseph 2026-12-24)
9 ads x tall + wide = 99 posts on zuri, darius, elena, solomon, doglovers, catlovers (not Emma & Bailey).
Tall 11:00+ (tt/ig, zuri also fb), wide 20:00+ (ig, zuri also fb). The holiday ads in those slots were moved to
09:05+ / 14:35+ the same days. Lines: suite-lines.json, captions: suite-captions.json. Preview: appplanetusa.com/concepts/maya-ads/.
Places: home (1, 2, 4, 5, 9), bakery shop (7, 10), office (3, studio avatar), cafe (8, studio avatar).
Ad 6 not made yet (lip-sync garbled it); redo it in the studio at the office when wanted.
Lesson: the lip-sync tool sometimes changes the words (drops or repeats a phrase). make_suite_ads.py now compares
the spoken words with the script and refuses any clip that does not match; always run it before posting.
Then run `python3 -I tools/video-qa/qa.py <ad>.mp4 --talking --script "<line>"` on every finished ad (2026-12-24): it checks the
lip sync and catches the mouth moving with no voice. It fails the garbled ad 6 clip (words changed) and passes the 7 posted ads (ad 10 has one short silent-mouth warning at
0.9-1.4 s, checked by eye: her mouth getting ready for "look").

## Spark "news" ads: Maya + Darius (Joseph, 2026-12-25, Go 2840)
Joseph sent a reference ad (product on screen on top, a presenter talking below, big captions) and asked for one Maya and one
Darius ad for Spark Studios, with their saved natural voices, sitting in a nice home office, new clothes for Maya, the Spark end
card, posted everywhere after his approval.
- Pictures (GPT Image 2 edits, saved as their Brand Vault pictures, voices kept): Maya in a cream blazer and blush top; Darius
  in his navy suit from the listing ad. Darius's first office picture narrowed his eyes and the talking shot came out sleepy
  (eyes half shut), so it was not used; his picture was redone with eyes wide open.
- Talking shots: Seedance 2.5, 20 s, square, `characters: ["Maya"]` / `["Darius"]`, lines in quotes in the prompt.
- Top half: a fresh phone recording of the live site (hero, typing an idea, results, prices, the Claude page), never the old
  help recordings (they show supplier names and old "Make" wording). Avoid the robot-check box under Create.
- Build: `news_ad.py` (layout, word-lit captions, "AI-generated spokesperson · #ad" tag, end card `end-news.html` faded in after
  the last word, file labels stripped). Then tools/video-qa/qa.py `--talking --script`.
- Darius's remake (Go 946, prompt insists eyes stay open) passed; both ads passed QA and are on the private preview page appplanetusa.com/concepts/spark-news-5b5f92/, waiting for Joseph's approval before posting.
- Approved by Joseph ("Both are fine"). Booked on creator `sparkstudios` (TikTok, Instagram, YouTube), New York time: Maya
  2026-12-26 11:30, Darius 2026-12-27 11:30; captions `#ad` first, links `?a=spark-news-maya` / `?a=spark-news-darius`.
  Facebook left off: no Facebook Page is connected for Spark in Upload-Post yet (connect it, then add `fb`).
  Backup: site-backups/creators-2026-12-25-before-spark-news/creators.json.

## UGC sample ad (2026-12-26, Go 1082)
Maya at her kitchen table, phone-selfie style, promoting Ad Pack (15 s Seedance 2.5 talking shot, her saved voice; kitchen
picture 1OqngjcsFrBrzTmd, now her Brand Vault picture). Raw clip: voice 0.36 s behind the lips, fixed by moving the sound
earlier, then QA PASS. Built with `ugc_ad.py` (full-screen video, captions, AI spokesperson #ad tag, Spark end card), QA PASS.
Preview: appplanetusa.com/concepts/maya-ugc/ . Not posted: waiting for Joseph's approval.
Spent: 6 (picture) + 710 (talking shot, at cost) = 716 credits of the 1082 approved.

UGC ad fix (2026-12-26): the posted version had the voice ~0.3 s ahead of her lips (a wrong "fix" from the old lip sync
measure). Rebuilt from her raw talking shot (maya-ugc-adpack-v2), QA PASS; the 5 held posts now use stored
spark-ugc-maya-v2.mp4 and stay draft until Joseph's OK.
