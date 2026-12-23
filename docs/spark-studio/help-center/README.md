# Help Center videos

The 17 short videos on sparkstudiosai.com/help.html (server folder `studio/img/help/<name>.mp4` + `<name>.jpg`).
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
