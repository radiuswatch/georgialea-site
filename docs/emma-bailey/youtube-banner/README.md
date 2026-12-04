# YouTube channel banner (Episode 1 date)
2560x1440; text and characters sit in the 1546x423 safe strip in the middle (shows on every device).
Inputs (not in git): `bg.jpg` = magic-book `raw/301.png` crop (300,760,1000,1150) stretched to 2560x1440 (forest only, blurred
in CSS); `kids.png` = crop (120,960,1760,2310). Render: `node shot.cjs <this folder>` -> `yt-banner-feb5.png` (+ `check.png`
with the safe-area outlines). Change the date in `banner.html` for later episodes.
