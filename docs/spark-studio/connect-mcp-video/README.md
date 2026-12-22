# Connect MCP how-to video (studio/img/connect-mcp.mp4)

Free to remake, no AI credits: 8 HTML slides rendered with Playwright, joined with ffmpeg fades.

1. Copy `../../../studio/img/character3d.jpg` here as `pic.jpg`, edit `slides.html`.
2. `node shot.js "$PWD"` writes s1.png … s8.png.
3. Join (seconds per slide 4 5 6 6 5 5 6 6, 0.5 s fades), as done on 2026-12-20:
   ffmpeg -loop 1 -t 4 -i s1.png … -filter_complex "[0:v][1:v]xfade=transition=fade:duration=0.5:offset=3.5[v1];…" -r 30 -c:v libx264 -pix_fmt yuv420p -crf 26 -movflags +faststart connect-mcp.mp4
4. Poster: s1.png saved as connect-mcp-poster.jpg. Bump app.js?v= in index.html and sw.js if the page changes.

## Voiceover (added 2026-12-20)
Higgsfield seed_audio, preset voice Brielle (a00bc7f3-0236-5e76-ac65-90137ce0f5a4), about 3.6 credits. Script:
"Connect Spark Studios to Claude or ChatGPT, and make pictures and videos just by asking. Step one: tap Connect MCP, then tap Copy. Step two, in Claude: open Settings, then Connectors, then Add custom connector. Name it Spark Studios and paste the address. Or in ChatGPT: open Settings, Apps and Connectors, Advanced. Turn on Developer mode, then tap Create and paste. Step three: sign in with the code we email you. Step four: tap Allow. Now just ask! It always tells you the price first, and your picture is saved in My creations."
Audio: 1.5 s of silence added at 27.95 s (after "Now just ask!"), 2.4 s tail, loudnorm -16 LUFS.
Slide seconds 3.8 3.0 5.9 8.3 2.7 2.7 3.2 7.9 with 0.4 s fades (offsets = running sums). crf 31, aac 64k.
Live file: studio/img/connect-mcp-v2.mp4 (new name so browsers don't keep the silent one).

## Evie version (2026-12-20)
studio/img/connect-mcp-v3.mp4, shown at appplanetusa.com/concepts/connect-mcp/ for Joseph to approve.
Evie (Emma & Bailey narrator, seed_audio preset 7a6845a2), speech_rate -8, one clip per slide; gaps.py shortens pauses
over 0.45 s; each slide = 0.6 s lead + clip + 1.2 s (last 2.8 s). Slide seconds 9.3 10.04 17.17 14.53 10.49 4.32 8.67 9.78.
To switch the studio to it: point app.js at connect-mcp-v3.mp4 and bump app.js?v= in index.html and sw.js.
Voice samples for choosing: appplanetusa.com/concepts/voices/.

## Step-by-step version (v4): LIVE in the studio since 2026-12-20
slides2.html reveals and highlights each part as Evie names it. ev.json = seconds into each clip when each step starts
(found from her pauses). shot2.js renders f2/s<slide>_<step>.png; frames are joined with ffmpeg's concat demuxer using
those times (plus 0.6 s lead, 0.5 on slide 1) over evie/vo.wav. Replaces v3 (removed).

## sparkstudiosai.com version (v5, 2026-12-21)

Slides and timings for `studio/img/connect-mcp-v5.mp4` (shows https://sparkstudiosai.com/mcp; v4 shows the App Planet address).
The page plays v5 when it is opened on sparkstudiosai.com and v4 on appplanetusa.com/studio.

Rebuild: render each step with `node shot5.js <folder>` (Playwright, 1280x720, writes f5/s<slide>_<step>.png from
`slides5.html` and `ev.json`), then join them to Evie's narration (`vo.mp3` in this folder):

    ffmpeg -f concat -safe 0 -i frames5.txt -i vo.mp3 -vf "fps=30,format=yuv420p" -c:v libx264 -crf 32 -preset slow \
      -c:a aac -ac 1 -b:a 48k -shortest -movflags +faststart connect-mcp-v5.mp4

`durs.txt` holds the length of each narration line.
