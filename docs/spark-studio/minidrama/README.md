# Mini Dramas: how an episode is built (and checked)

Mini Dramas is "coming soon" in the studio (menu item `drama` opens `mini-dramas.html`). Until the tool opens, episodes
are built by hand with these steps; the studio tool must follow the same steps. Example episode: `shoeshine/`.

## Steps
1. **Script**: story idea → shot list (`script.md`), each shot with who is in it and the spoken words.
2. **Cast**: one portrait per character, saved in the Brand Vault with a natural voice (`save_characters.php.txt`).
   Write `cast.json`: portrait (`ref`), short description (`look`) and SIGNATURE features (`must`: hairstyle, a
   signature outfit piece). Write `plan.json`: per shot, `cast`, `faces` (whose face shows), `extras`.
3. **Pictures**: one start picture per shot with GPT Image 2, from the saved characters. Check each picture against
   `cast.json` before animating it (a wrong person in the picture becomes a wrong person in the video).
4. **Clips**: Kling 3 Pro for moving shots, Seedance 2.5 for talking shots (top tools only, CLAUDE.md rule 12).
5. **Checks on every clip** (all must pass; a FAIL is created again, never used):
   - `tools/video-qa/qa.py` (`--talking --script "words"` for talking shots, `--expect-motion` for moving shots).
   - **Cast check** (Joseph, 2026-12-25: "Add the cast check to Mini Dramas"):
     `python3 -I tools/video-qa/castcheck.py clips/c*.mp4 --cast cast.json --plan plan.json --json cast-report.json`
     Every shot must PASS. It catches strangers, look-alikes and missing signature features (details:
     `tools/video-qa/README.md`). On The Shoeshine Boy it caught all 3 known wrong takes and found the shot 8 outfit
     mistake that everyone had missed.
6. **Assemble** (`prep.py`, `vimax/assemble.py`), Maya's thank-you, then the Spark Studios end card (`endcard.py`).
7. **Final check** of the whole episode with `qa.py`, a frame-by-frame look, then Joseph's approval.

## In the studio tool (when it opens)
- Run the cast check on each shot as soon as it is created, before the customer sees anything.
- A shot that fails is created again once, automatically, at no charge (failed creations are refunded, so the redo
  costs the customer nothing). If the second try fails too, show the customer that shot with a plain note and a
  "Create again" button; never put a failed shot into a finished episode silently.
- `cast.json` comes from the customer's saved characters (portrait + description); the signature features come from
  the picture prompt (hair, outfit). `faces` is filled from the approved start picture.
- Cost: about 1 to 2 cents per shot (vision check), plus the free face match.
