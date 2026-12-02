# ClipNow product promos (Remotion)

Three 60-second vertical promos, built with the open-source video-shotcraft skill (Remotion, real ClipNow screens):

| Composition | File in clipper/promo/ | Angle | Music |
|---|---|---|---|
| ClipNowPromo  | clipnow-promo-week.mp4     | One long video, a week of clips | bgm-tech-house (123 BPM) |
| ClipNowPromo2 | clipnow-promo-paid.mp4     | Get paid to clip (campaigns, with disclaimer) | tonight-hiphop (103 BPM) |
| ClipNowPromo3 | clipnow-promo-schedule.mp4 | Clip once, post all week | house-vibez (122 BPM) |

Rules applied: #ad on screen from the first frame, no prices, no earnings promises (every "paid" line carries
"Earnings depend on views and aren't guaranteed."), ends on "The link is in my bio", no real people.

Build: copy the video-shotcraft template deps (`npm ci`), put `public/` back together (footage cut from
clipper/*explainer.mp4, `tex/home.png` = 3x capture of clipper/index.html with the affiliate banner cropped out,
music from video-shotcraft assets/audio/bgm, Mixkit free licence), then
`npx remotion render src/index.ts ClipNowPromo2 out/promo2.mp4` (add `--props=props-nobgm.json` for a no-music copy).
Music cuts sit on the beat grid (`B()`, `B2()`, `B3()`).

## AI creator book ads (30 s) — composition `Book-<creator>`, src/BookAd.tsx

Zuri $9.99 / Darius $6.66 / Elena $3.33 (Dec 2026 prices). Real cover + pages rendered from each book's PDF
(`pdftoppm -r 170`), creator photo, price, link-in-bio, `#ad · AI-generated creator`, per-book disclaimer.
Finished files: `book-ads/`. Re-encode masters to ~2.3 Mbps so posting files stay under ~10 MB.

## Creator book ads, set 2 (Dec 2, 2026) — src/ElenaAds.tsx, src/DariusAds.tsx, src/ZuriAds.tsx

Three 30 s ads per creator, every line taken from that creator's book. Compositions: Elena-tonight / Elena-dates /
Elena-talk, Darius-flags / Darius-ten / Darius-plan, Zuri-twenty / Zuri-moves / Zuri-food. Finished files live in each
creator's Library (portal-data/creators, items #33–41) and gallery folder (ai-creators/<creator>/<creator>-book-*.mp4).
Music adds cat-walk and g-eazy-nba-type (Mixkit, trimmed to start on a beat: startFrom 451 frames).
Caption gotcha: the portal's rules check refuses any caption containing the word "therapy" (even "Not therapy"), so
Elena's captions say "For everyday connection between partners." The on-screen disclaimer keeps the book's wording.

## New Release promos (Dec 2, 2026) — src/NewRelease.tsx, compositions New-zuri / New-darius / New-elena

30 s BookAd grammar for the three new books (OMAD reset, Old Money & the New Money System, Becoming a Wife in 2027) with a
gold "NEW RELEASE" ribbon across the top-right corner from frame 0 (thumbnails show the first frame). Hook = the new
Higgsfield cover photo (`book/<c>2-hook.jpg`), pages rendered from the PDFs at -r 170 (`book/<c>2-pN.png`), outro circle =
the creator's usual photo (`face`). The on-screen link is the author's store (appplanetusa.com/<c>/store) because each video
is posted on ALL three creators' accounts (cross-promotion). Finished files: `new-release/`.

## Solomon promos (Dec 2, 2026)
src/MeetSolomon.tsx (Meet-v1..v3, 20 s, forest photos + his 2 books) and src/SolomonAds.tsx (Sol-kitchen/herbs/forgotten/safety, 30 s BookAd, lines from his books). Finished files: solomon/.
