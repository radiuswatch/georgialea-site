# Help Center videos

The 20 short videos (one for every tool; Joseph 2026-12-24: "Make sure that we have a video in the help center for each
tool that we offer") on sparkstudiosai.com/help.html (server folder `studio/img/help/<name>.mp4` + `<name>.jpg`).
The page shows a video only when its file exists. Bump `?v=1` in help.html when a video is replaced.

- `scripts.md`: the narration for each video (narrator: Evie, the Emma & Bailey voice; no prices, tool names or emails said).
- `record.cjs`: records the real studio on a simulated iPhone, one walkthrough per video. It runs against the studio
  served locally in demo mode (no AI key, nothing charged), so each result is replaced by a fitting sample picture.
- `build.py`: phone recording + narration wav + captions timed from the narration -> 720x1280 mp4 and a jpg poster.

Run (H = an empty local studio home with `studio-data/config.json` = `{"open":true}`; web/studio = a link to this repo's studio/):

    cd $H/web && STUDIO_HOME=$H STUDIO_MAIL_FILE=$H/mail.txt STUDIO_SITE=http://localhost:8099/studio php -S localhost:8099
    H=$H OUT=<work>/vid LEN=<work>/len.json node record.cjs [name ...]
    python3 build.py <work> [name ...]        # <work> holds lines.json, aud/<name>.wav, vid/<name>.webm

Afterwards delete the local demo results in studio/m/ (everything but .gitignore and .htaccess).
Uploads over about 1 MB can time out on the host: keep videos small (crf 27-30), or upload a big one in 300 KB pieces
(`split -b 300k`) and join them on the server with a short PHP script through tools/marketing/ck.sh (done for intro.mp4).

Since 2026-12-24 the narration comes from Spark Studios (`create_audio`, voice `evie`, about 19 credits a line at cost). Evie
leaves 2-5 s pauses between sentences: shorten every pause with `python3 tighten.py in.mp3 aud/<name>.wav` before building, then
run `tools/video-qa/qa.py out/<name>.mp4 --script "<words>"` (words must match; scrolling shows up as "jumps", which is fine).
When a new tool is added to the studio, add its guide, script, walkthrough (record.cjs) and video in the same change.


## Version 2 (2026-12-25): full walkthroughs at a beginner's pace
Joseph: "long enough to do the full task for that tool and not rushed through very fast we will have more beginners".
- `record.cjs` FLOWS: every video is a list of steps `[Evie's words, what happens on screen]`; every task is finished
  (card made, kit and book forms filled to the last button, ads set up). `node record.cjs --lines > <work>/lines.json`.
- One voiceover per video (Spark, Evie, about 19 credits each). `python3 build.py <work> lens` lines the transcript up with
  the script word by word (stops if under 90% match) and writes each step's length to len.json.
- Record with `LEN=<work>/len.json`: each step waits for its words plus a 1.3 s pause. Never sped up.
- `python3 build.py <work>` puts each step's words where that step starts on screen and adds captions. Then even the volume
  (loudnorm -16), run `tools/video-qa/qa.py --script`, look at stills.jpg.
- Live files: `studio/img/help/<name>-v2.mp4` + `-v2.jpg` (the old `<name>.mp4` files are left on the server; video files
  can't be downloaded through the cPanel login, so never overwrite one without a local master). Next version: `-v3`.
- tighten.py is no longer used.

## Version 3 (2026-12-25): clean Evie voice
Joseph: the v2 audio had "a lot of static and her tone isn't natural". Cause: the studio copies Evie from
`studio/img/voices/evie.mp3`, and that old 14 s sample had background noise all through it. Replaced with a clean 22 s
cut of the real Evie (Higgsfield seed_audio preset `7a6845a2-…`, prompt "Speak slowly and warmly, like a friendly woman
chatting with a beginner, unhurried, with a natural pause after each phrase:"). Joseph approved the new studio sound.
- Narration: 9 from Higgsfield (intro start edit talk voice photo chars biz card; it ran out of credits), 11 from the studio
  with the new sample, speed slow. Listening page: appplanetusa.com/concepts/help-voices/ (Joseph hears every file first).
- Live files: `img/help/<name>-v3.mp4` + `-v3.jpg`; kit is `-v4` (social media step, 2026-12-25). help.html picks the version per video (`ver` map).
- qa.py's word check can "hear" repeats in long calm pauses (voice, vault failed that way): re-transcribe the final audio
  with build.py's words(); both were clean.
- Studio Pass video (`pass-v3`, 2026-12-25). Prices are written out in words in the script so Evie says them naturally;
  build.py `SPOKEN` turns them back into $9.99 etc. in the captions. The transcriber writes prices as digits, so build with
  `MIN_MATCH=0.85` and run qa.py with a digits copy of the script.
