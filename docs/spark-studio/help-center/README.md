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
