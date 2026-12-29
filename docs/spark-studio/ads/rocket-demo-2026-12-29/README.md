# Rocket Ads demo with Maya (2026-12-29)

Joseph: "create a demo video voiceover of Maya giving the step by step function of creating a rocket UGC ad don't rush it".
Preview (noindex): https://appplanetusa.com/concepts/rocket-ads-demo/  (166 s, tall 720x1280).

How it was made (repeatable):
1. Script: the `rocket` flow in `docs/spark-studio/help-center/record.cjs` (17 steps), run in the local practice studio.
2. Maya's voice: Spark Studios voiceover, voice evie, speed slow, two parts (38 credits, $0.38).
3. `build.py <work> lens rocket` -> record with `LEN=` -> `build.py <work> rocket` (captions; SPOKEN turns "U G C" into UGC).
4. Spark mark bottom right below the captions (150 px wide), Rocket Ads end card (centred bottom, rule 21), loudness -16 LUFS.
5. qa.py --script: PASS (words 97%, -16.5 LUFS; the only warning is the planned fade into the end card).

Fixes found here, now built into the studio for every customer product:
- Sound level: every downloaded studio video (`st_level_sound` in studio/lib.php), every Episode builder episode
  (`ST_EP_LOUD` in studio/episode.php) and every Rocket ad come out at about -16 LUFS.
- End card bottom block always centred (`bottom()` in both end card tools).
- Marks and captions never overlap; the recorder keeps the field being talked about in the middle of the screen.

## Posted (2026-12-29)
- Rocket Ads page: under "Ads on the move" (studio/img/rocket-demo.mp4, sw.js spark-141).
- Spark Studios YouTube: Lt-P6sIPopA. App Planet USA YouTube via the spark-daily note.
- 2026-12-29 09:00-10:00 Denver: Spark Studios TikTok, Instagram, Facebook, X; Zuri TikTok, Instagram, Facebook; Darius, Elena, Solomon TikTok and Instagram.
- Same day the 84 Spark posts held off the creator accounts were turned back on (rule 20). Dog and Cat Lovers stay held.
