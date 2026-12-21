# Connect MCP how-to video

Slides and timings for `studio/img/connect-mcp-v5.mp4` (shows https://sparkstudiosai.com/mcp; v4 shows the App Planet address).
The page plays v5 when it is opened on sparkstudiosai.com and v4 on appplanetusa.com/studio.

Rebuild: render each step with `node shot5.js <folder>` (Playwright, 1280x720, writes f5/s<slide>_<step>.png from
`slides5.html` and `ev.json`), then join them to Evie's narration (`vo.mp3` in this folder):

    ffmpeg -f concat -safe 0 -i frames5.txt -i vo.mp3 -vf "fps=30,format=yuv420p" -c:v libx264 -crf 32 -preset slow \
      -c:a aac -ac 1 -b:a 48k -shortest -movflags +faststart connect-mcp-v5.mp4

`durs.txt` holds the length of each narration line.
