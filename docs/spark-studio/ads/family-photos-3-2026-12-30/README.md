# Spark Studios photo ad 3 (2026-12-30)

Joseph: "Same smile and wave make the military image give a salute and I love you sign middle of his chest" (then a new, full
soldier photo). Three of his own family photos (his account, rule 23). Approved Go 250.

- Same flow and pacing as ../family-photos-2-2026-12-30 (rule 24: slower stills, soft blends). Order 2, 3, 1: the soldier last.
- Restores (GPT Image 2, natural color): soldier with the framed portrait kept; mother and daughter with the Mother's Day text and
  rose removed; the two men (a cut-out) placed in a plain studio with the name text removed.
- Shots (Kling 3 Pro): soldier 10 s (salute good, but the second move is a flat hand on the chest, not the I love you sign),
  mother and daughter 5 s wave, two men 5 s wave. Spent 242 credits ($2.42).
- Joseph then asked for the heart sign instead ("like we made on the other ad"), Go 1.20: one 5 s Kling 3 Pro shot from the held-salute
  frame (4.4 s) to a two-hand heart at his chest (56 credits, $0.56). v1.mp4 = salute (0-4.4 s) + heart shot, last frame held 2.2 s.
  A second try ("more defined") was refused by the studio's real-people check, no credits used; the first heart is clear.
- Joseph: "a few look blurry". Fixes, now standard in this build and in photo ad 2's build:
  - moving shots are scaled with lanczos and lightly sharpened (unsharp), 20-70% crisper;
  - shots no longer cross-dissolve photo over photo (that made double images): each picture fades out to the empty background
    (logo and web address stay) and the next fades in (XF 0.5 each half);
  - the "Before" photos drift slowly inside their frame so the opening never looks stopped.
- Final: 45.4 s, qa PASS (-16.9 LUFS, smooth, no flashes). Preview: https://appplanetusa.com/concepts/photo-ad-3/ (noindex).
- Joseph: the two men letting go of hands looked unnatural (a doubled arm). Go 0.70: the restored picture was changed so they stand
  with relaxed arms (6), and a new 5 s wave from it (56): both turn and wave, clean. (In the real photo their hands rest on a white
  marble stand the cut-out lost; Joseph chose this clean version over adding the stand.) Preview updated (v2).
- Spent 360 credits ($3.60) in all; first 298: restores 18, salute shot 112, two waves 112, heart 56.
- Build: `python3 build.py SRC OUT` (SRC: p1-3.jpg, r1-3.png, v1-3.mp4, vo.mp3, mu.mp3, mark.png). Family photos are not committed.
