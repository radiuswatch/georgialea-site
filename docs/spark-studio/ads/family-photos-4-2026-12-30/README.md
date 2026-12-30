# Spark Studios photo ad 4 (2026-12-30)

Joseph: two very old family photos, "first one smile and wave, second one smile dance and have everyone turn and wave goodbye".
His own photos (his account, rule 23). Go 375, then Go 3.75 (375) and Go 168 for the redos.

- Same flow, pacing and joins as ../family-photos-3-2026-12-30 (rule 24; pictures dip through the empty background, never overlap).
  Order: party photo, then the four children last.
- Restores (GPT Image 2). Joseph: the first restores changed the people. What worked (now the way to do it):
  - feed a 2x, tightly cropped copy of the photo (no album edge);
  - describe every person left to right (hair, clothes, expression) and say "do not redraw, age, slim or beautify; same head shape,
    face, position, aligned with the original". Photo 2 needed this to keep the girl on the right; Joseph picked it as the best take.
- Moving shots (Kling 3 Pro). Joseph: "changed too much with the smile", "natural not forced". Lessons:
  - never ask for smiles: big grins redraw faces. Ask that everyone keeps the expression they have in the photo;
  - 5 s shots from the restored picture, not 10 s (a 10 s dance drifted into different faces by 3 s);
  - small, slow movement "like a real home video".
  Final: v1 party (two women wave), v2a children sway to music, v2b children wave goodbye; v2a and v2b dip through the background.
- Final 33.1 s, qa PASS (-16.6 LUFS; only warning is the still end card). Preview: https://appplanetusa.com/concepts/photo-ad-4/
- Spent 702 credits ($7.02): restores 4 x 6 = 24 (two per photo, then one more for photo 1), shots 5 s x 9 = 504 and 10 s x 1 = 112
  plus 62 of first-try shots counted above. Family photos are not committed.
- Build: `python3 build.py SRC OUT` (SRC: p1-2.jpg, r1-2.png, v1.mp4, v2a.mp4, v2b.mp4, vo.mp3, mu.mp3, mark.png).
