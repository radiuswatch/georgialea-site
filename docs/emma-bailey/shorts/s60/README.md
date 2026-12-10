# Shorts days 15-60 (Dec 17 - Jan 31), made 2026-12-10

Spec: `../spec-15-60.json` (one entry per day: page image, headers, page narration, safety tip sentences + card text).

1. Narration (Higgsfield seed_audio, Evie preset voice) in the Higgsfield sandbox `~/s60/`: `n{i}.wav`, i even = page of spec[i//2], odd = tip.
2. `tx.py` transcribes, `fix.py` cuts repeats and long gaps -> `c{i}.wav/json`. Read `tx.log`: garbled lines must be remade (5 were: 34, 42, 62, 74, 86).
3. Pages: `../autocolor.py IMG OUTDIR subject` (Magic Book story pages: `CLOSE=5 SUBJ_MIN=0.004`), then `render_pages.py DAYS` (local, uses `../page_short.py`).
4. Safety: `build_safety.py DAYS` in the sandbox.
5. Check contact sheets, then `../add60.py creators.json VIDEODIR` + upload to portal-data/creators (see the week notes in ../../README.md).
