# Connect MCP how-to video (studio/img/connect-mcp.mp4)

Free to remake, no AI credits: 8 HTML slides rendered with Playwright, joined with ffmpeg fades.

1. Copy `../../../studio/img/character3d.jpg` here as `pic.jpg`, edit `slides.html`.
2. `node shot.js "$PWD"` writes s1.png … s8.png.
3. Join (seconds per slide 4 5 6 6 5 5 6 6, 0.5 s fades), as done on 2026-12-20:
   ffmpeg -loop 1 -t 4 -i s1.png … -filter_complex "[0:v][1:v]xfade=transition=fade:duration=0.5:offset=3.5[v1];…" -r 30 -c:v libx264 -pix_fmt yuv420p -crf 26 -movflags +faststart connect-mcp.mp4
4. Poster: s1.png saved as connect-mcp-poster.jpg. Bump app.js?v= in index.html and sw.js if the page changes.
