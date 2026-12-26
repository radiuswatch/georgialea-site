# Channel branding (2026-12-10)
Banner (2560x1440, text in the 1546x423 middle strip), watermark (150x150 transparent PNG) and three 1280x720 playlist covers
(Trailer & Episodes, Page of the Day, Bailey's Safety Tips). Inputs (not in git), all from magic-book art:
- `bg.jpg` = raw/301.png crop 700x390+300+760 stretched to 2560x1440; `kids.png` = crop 1640x1350+120+960;
  `bailey.png` = crop 400x400+390+1460 resized 300; `scene.jpg` = crop 1792x1500+0+900 resized 1280 wide;
  `page-bw.png` / `page-col.png` = Magic Page 12 plain and auto-colored (shorts autocolor layers L_base / L3).
Render: `node shot.js <folder>` -> banner.png, watermark.png, cover-*.png. Upload by hand in YouTube Studio.

## Seasonal banners, welcome post, Episode 1 thumbnail (Joseph 2026-12-10: "Do 1, 2, 4 and 7")
- `banner-christmas.html` LIVE on the channel 2026-12-10 (Upload-Post /uploadposts/youtube/channel/banner with image_url;
  our own site's bot check answers 406 to Upload-Post, so the image was hosted on Higgsfield, media 5500813e). Swap to
  `banner-newyear` on Dec 26 and `banner-countdown` (Episode 1 Feb 5) on Jan 3, the same way.
- `welcome.html` (1080x1080) = the pinned welcome post image; `ep1thumb.html` = Episode 1 thumbnail (frame 53 s of the final cut).
- YouTube's API has no channel links, Posts-tab posts, pinning or Premieres: those are done in YouTube Studio.
- Episode 1 final is vertical 720x1280 and 2:40, so YouTube files it as a Short, and Shorts can't be Premieres.
- Horizontal Episode 1 for the Premiere (2026-12-10): final cut v4 (media 8eebbfbb) centered on a blurred, slightly darkened
  copy of itself, 1920x1080, 30 fps, sound copied unchanged, 2:40. ffmpeg: scale+crop to 1920x1080, boxblur=40:2,
  eq=brightness=-0.08, overlay the 1080-high original in the middle. Local review copy only (68 MB, not in git).
- 2026-12-26: `banner-newyear` LIVE (same method; Higgsfield media b14720f2; profile `doglovers` = We love Dogs channel;
  up_http's 4th argument must be `[]`, not null). Next: `banner-countdown` on Jan 3.
