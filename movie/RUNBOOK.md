# Automatic movie preview run (Joseph, 2026-12-28: "Go 1.30 and set up the automatic movie run")

A scheduled task checks every hour for movie orders (doglovers.space/movie) that are waiting for their free preview.
Standing OK: **up to 130 studio credits ($1.30) per order** for the preview. Everything comes from Spark Studios
(Joseph's account, at-cost prices) with the top models: GPT Image 2 pictures, Kling 3 Pro clips.

**Joseph sees every preview before the customer does** (Joseph, 2026-12-28: "Send me the preview before you send it").
Never run `auto.sh post` until Joseph has said OK in chat for that order.

The movie admin key never comes into the session: `tools/movie/auto.sh` does those steps on the server.
Never read `movie-orders/admin.key`, and never print or save customer emails.

## Each run
1. `bash tools/movie/auto.sh pending`. Empty: reply only "No movie orders." and stop.
2. For each waiting order (owner tests with code MOVIETEST are already skipped):
   - Spark Studios `get_balance`: under 300 credits, create nothing and tell Joseph.
   - `bash tools/movie/auto.sh hero KEY`: puts the child's photo in the Brand Vault as "Movie hero <first 5 of KEY>".
     Look at the photo it prints: boy or girl, about how old, hair, clothes. Adult in the photo: say "NO facial hair",
     describe a child of the age the order gives, and tell Joseph.
   - Two key pictures with `create_image` (model gptimg, shape tall, max_credits 15, characters
     ["Movie hero XXXXX", "Emma and Bailey", plus the adventure's character, e.g. "Pip"]): one Cartoon, one Real movie.
     Use the adventure's style lines and a scene with the hero and the adventure's friend from the scene file
     (dinosaur: `tools/movie/dino-scenes.py` STYLE + scene 10, Pip sniffs the hero's hand). Say "plain sneakers, no logos,
     no text on clothes". Check both against the photo: same face, hair, clothes colors, child proportions.
     Remake once if wrong (still within 130).
   - Bring each to life with `create_video` (model kling3pro, 5 s, tall, max_credits 120, photo_url = the picture,
     photo_permission true: the parent sent the photo for this). Prompts: "keep every face exactly the same as the
     first frame, smooth natural motion, no text"; Real adds "locked-off static camera, keep the whole scene in frame".
   - `bash tools/movie/auto.sh unhero KEY` as soon as the creations are done (the photo leaves the vault).
   - Download both (`https://appplanetusa.com/studio/m/<id>.mp4`), run `python3 tools/video-qa/qa.py FILE --expect-motion`
     on each and look at its stills.jpg frame by frame (faces steady, no extra limbs, no text). A FAIL is remade once or
     reported, never shown as finished.
   - `bash tools/movie/auto.sh review KEY real.mp4 cartoon.mp4` and send Joseph the page link in its own copy box,
     with the credits used ("124 credits ($1.24)"). Say nothing has been sent to the customer.
3. Orders waiting more than 2 hours with no preview: tell Joseph which (key start, adventure, how long).

## After Joseph says OK
`bash tools/movie/auto.sh post KEY` posts the Real preview (no email), then the Cartoon one, which emails the
customer "both styles"; the review page and server copies are deleted. Reply with what it printed.
If Joseph wants changes, remake and run `review` again (the old page is replaced on the next `post`).

## Clips: strip the hidden labels
Studio clips carry the supplier name in their file data (qa.py "hidden labels" FAIL). Re-encode before review:
`ffmpeg -i in.mp4 -map_metadata -1 -c:v libx264 -crf 20 -pix_fmt yuv420p -movflags +faststart out.mp4`.

## Music under every preview clip (Joseph, 2026-12-28: "Yes add the music to both clips")
The clips have no sound of their own. Lay the first 5 s of `docs/emma-bailey/music/5-magic-book-reveal.mp3` under each:
`ffmpeg -i clip.mp4 -i MUSIC -filter_complex "[1:a]atrim=0:5,asetpts=N/SR/TB,afade=t=in:st=0:d=0.4,afade=t=out:st=3.8:d=1.2,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -map_metadata -1 -shortest -movflags +faststart out.mp4`
(do the label strip first). qa.py must show "with sound" and about -16 LUFS.

## Cost (2026-12-28, first automatic order)
2 pictures at 6 + 2 Kling 3 Pro 5 s clips at 56 = 124 credits ($1.24) per order at cost.
