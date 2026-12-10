# Channel branding (2026-12-10)
Banner (2560x1440, text in the 1546x423 middle strip), watermark (150x150 transparent PNG) and three 1280x720 playlist covers
(Trailer & Episodes, Page of the Day, Bailey's Safety Tips). Inputs (not in git), all from magic-book art:
- `bg.jpg` = raw/301.png crop 700x390+300+760 stretched to 2560x1440; `kids.png` = crop 1640x1350+120+960;
  `bailey.png` = crop 400x400+390+1460 resized 300; `scene.jpg` = crop 1792x1500+0+900 resized 1280 wide;
  `page-bw.png` / `page-col.png` = Magic Page 12 plain and auto-colored (shorts autocolor layers L_base / L3).
Render: `node shot.js <folder>` -> banner.png, watermark.png, cover-*.png. Upload by hand in YouTube Studio.
