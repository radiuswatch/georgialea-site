---
name: short
description: >-
  Emma & Bailey Shorts Factory: make kids' Shorts (safety song, read-aloud story, coloring time-lapse)
  from one line, with only three stops for Joseph (words, credits, schedule). Use for "/short ...",
  "make a Short about ...", "make a song/story/coloring video", or a batch of Emma & Bailey Shorts.
---

# /short — Emma & Bailey Shorts Factory

Tools: `tools/shorts-factory/` (`factory.py` runs in the Higgsfield sandbox, `post.py` runs here).
Specs (one JSON per Short) live in `tools/shorts-factory/specs/`. Read `tools/shorts-factory/README.md` once.

## The three stops (Joseph's rule: he answers before you continue)
1. **Words.** Write the spec (kind `song` | `story` | `coloring`): title, YouTube title, description, the sung lines
   or story lines, Evie's last line. Show Joseph the words only, in plain text. STOP until he approves.
2. **Credits.** Run `plan`, give the cost it prints (songs about 11, a 6-picture story about 6, coloring 0.75)
   and the balance. STOP until "Go N credits".
3. **Schedule.** After building and checking, send the videos and ask the dates in one question. STOP until yes.

Everything between the stops runs without asking.

## Between stops 2 and 3
1. Commit + push the spec, then in the sandbox fetch `factory.py`, `autocolor.py` and the spec from
   raw.githubusercontent.com at that commit into `~/factory/bin/`.
2. `python3 factory.py plan SPEC` → pass `{"ref": "<audio_ref>"}` to `generate_audio_batch` and `<image_ref>` to
   `generate_image_batch`. Songs: one Epidemic bark download (`download_sound_effect`, id in README) per video.
3. `jobs_wait`, then `factory.py fetch SPEC take0.mp3=URL take1.mp3=URL evie.wav=URL bark.mp3=URL` (story:
   `n0.wav..`, `p0.png..`; coloring: `p0.png`, then one more gpt_image_2_6 with p0 as reference: "color in this exact
   page", saved as `p0c.png`, so people get natural skin colors). Look at every picture yourself.
4. `factory.py check SPEC` → it picks the best song take and trims mumbles. Anything in `remake` gets ONE paid
   remake inside the approved credits; if it fails again, tell Joseph.
5. `factory.py build SPEC` (background, one Short per job is fine: each has its own folder), then `factory.py qa SPEC`
   and look at `qa.jpg`. Fix anything in `problems`.
6. Upload `out.mp4` (media_upload + PUT + media_confirm), download it into `review/` here, send with SendUserFile.

## After stop 3
`post.py creators.json "<his words>" spec=video ...` → back up creators.json to site-backups (cmp), upload the
`up/*.mp4` files, save creators.json.new over creators.json, check the poster schedules them. Document in
`docs/emma-bailey/README.md`, commit, push branch and main. Report credits before and after.

## Proof everything before Joseph sees it (Joseph 2026-12-10)
Never send a video that has not passed `check` and `qa` AND been looked at frame by frame (qa.jpg) by you.
Also run `python3 -I tools/video-qa/qa.py FILE` (add `--talking --script "words"` when someone speaks on screen) and get QA PASS.
You cannot hear audio: words are checked by transcription, so when `check` reports a `close_call`, say so and send
both versions. Every mistake found (by you or Joseph) becomes a new automatic check in factory.py plus a line in
LESSONS below, so it cannot happen twice.

## LESSONS (newest last)
- 2026-12-10: two builds shared one folder and overwrote each other → each Short has its own folder.
- 2026-12-10: narrator added mumbles before a line → `check` trims to the approved words.
- 2026-12-10: a take with ad-libs ("kids") scored as well as a clean one → extra sung words lower the score.
- 2026-12-10: the song end card was cut 1.5 s short → audio is padded to full length.
- 2026-12-10: automatic coloring gave people purple/green faces → color people from a full-color version of the drawing.
- 2026-12-10: 14 Shorts on one day hit YouTube's daily upload limit (about 10) → post.py refuses more than 8 YouTube posts a day.
- 2026-12-10: the music model refuses any prompt that names an existing song ("…Twelve Days of Christmas melody") → never name a real song in a music prompt.
- 2026-12-10: 4 verses squeezed into one 56 s song were rushed (about 3 s a line) and ran together, cutting the last word → one verse per 30 s song at 90 bpm (about 5 s a line).
- 2026-12-10: the small speech checker missed misheard words ("Wag" heard as a bad word) → check sung words with the medium model before Joseph listens.

## House rules (built into the factory; never override)
Made for kids · no AI label on animated videos · no prices · no income/weight/cure claims · original faces ·
never clone voices · never copy other companies' characters, lyrics, tunes or art (topics only) ·
no Emma & Bailey episodes public until the Magic Book is on Amazon (Shorts are fine).
