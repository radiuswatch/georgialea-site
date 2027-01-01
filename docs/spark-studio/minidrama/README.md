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

### Saving to the Brand Vault (Joseph, 2026-12-25: "Can the creators be able to save their clips and images from mini drama builds to their vault")
- Every scene picture and every shot clip of a build stays in the creator's "My creations", as all creations do now.
- Pictures: the existing "★ Save to Brand Vault" button (character, product, logo, place or thing) appears on every scene
  picture of the build. Saving a place keeps the same set for the next episode.
- Clips: add a new "Clips" section to the Brand Vault with a "★ Save clip to Brand Vault" button on every finished shot
  (and on the finished episode). Saved clips can be picked in the Episode builder and in the next episode's build
  (an intro, a recap, a "previously on" shot), so the creator never pays twice for the same shot.
- Only shots that passed every check can be saved to the vault (cast check, qa.py), so a wrong-cast shot is never reused.
- Saving costs nothing. Clips stay on our server under the creator's account like other creations; deleting the
  account deletes them.

## Private build (2026-12-25)
Joseph: "Why we can't go ahead and build mini drama while it's in coming soon just don't make it live until I give your the ok".
- Live but private: `studio/drama.php` (server: scripts, shot plans, cast check) and `studio/drama.js` (the screen). Only the owner's
  at-cost accounts (studio-data/at-cost.json), an admin session, or uids in config `beta.drama` see it (`st_beta()`); everyone else
  still gets the coming-soon page, and the `drama` API answers 401/403. **Opening it to customers needs Joseph's OK.**
- Flow: idea → script (free) → cast from the Brand Vault (or create a portrait and save it) → each shot created with the top tools
  (Seedance 2.5 talking, Kling 3 Pro moving) → talking shots show their opening picture in the shot card with "Looks right: create the
  video" → every finished shot gets the cast check (first failure refunded and created again automatically) → "Build the episode"
  fills the Episode builder.
- Tested end to end in test mode (local copy, no AI key, nothing charged). Not yet tried with real creations: needs Joseph's Go with a price.
- Backup of the files it replaced: site-backups/studio-2026-12-25-before-drama-private.
- Still to build: the vault "Clips" section (above).

## First real test through the tool (2026-12-27, "The Midnight Tenant", Go 2220)
Joseph: "don't correct anything lets see how it does on it's own". Idea in, script/cast/shots/checks by the tool. Net cost 1,956 credits
($19.56): 2 portraits, 11 shots (9 + 2 free retries), 3 refunds. Test reel: appplanetusa.com/concepts/mini-drama-test/
- Fixed before the test: saved characters were reused on a bare name match (the cartoon Emma became a 30s office cleaner).
  Now only characters the idea names are reused (drama.php, `$named`).
- Fixed during the test: the cast check never ran (422: the main model needs `reasoning: true`). Same for the script writer.
- Result: 6 of 9 shots passed. Shots 1, 5 and 8 failed (both tries for 1 and 8): a solo talking shot whose line is said TO the other
  character gets an extra listener drawn in, who is not in the cast. Fix to build: when a line is said to someone, put that person in
  the shot (seen from behind) in the script and the plan.
- Too lenient: shots 2, 4 and 6 passed with a blonde woman seen from behind standing in for dark-haired Sarah.
- The episode could not be built (the tool needs every shot to pass), which is the intended safety.

### Fixes after the test (2026-12-27, Joseph: "build both fixes")
- **Listener in the shot**: a talking shot whose line is said to someone puts that person in `who` (cast name in the words or action,
  else the only other actor, else the last other speaker), saved as `listener`; the shot prompt says they are seen over the shoulder
  and do not speak. The script writer is told the same. Only for shots not created yet.
- **Stricter cast check**: a person seen from behind passes only if hair color, hairstyle, build and clothes all match; the checker
  also gets the rest of the cast's portraits marked "NOT in this shot", and any listed-nowhere person is a problem (never guessed).
  Dry run on the test shots: 2, 4, 6 now fail (blonde back for dark-haired Sarah), 3, 7, 9 still pass.
- **Cast step first** (Joseph: "create all characters first and name them so there is no guessing before they can move to the
  production step"): no shot can be planned or created until every actor has a saved character (server: `st_drama_shot_plan`;
  screen: shots and "Create all" locked with a note). "★ Save as <name>" saves the portrait under the actor's own name and casts it.

### Re-test after the fixes (2026-12-27, Go 2187, drama m14dgs7kYEKa)
Same script, hands-off. 2,187 credits ($21.87). Every talking shot now had its listener in frame (seen from behind).
- Cast check: **9 of 9 passed on the first try**, no refunds or retries; all back views are the right person.
- qa.py on the 9 raw clips: words matched on 7 (shot 4 heard "ask" for "asked", shot 7 dropped the stutter "I... I").
  Lip-sync flags on most clips; by eye most are the checker following a turning or second face (shot 1 is fine), but shot 9
  looks real: Arthur's mouth barely moves while he speaks. The tool has no lip-sync check yet: worth adding next to the cast check.
- Every raw studio video carries the supplier's name in its file details (qa.py "hidden labels"). The preview copy was cleaned.
- Preview: appplanetusa.com/concepts/mini-drama-retest/

### Lip-sync check: built, switched off (2026-12-28, Joseph: "fix both")
`st_drama_lip_check()` in drama.php: finds the speaker's face in one full frame (vision model + grid), crops 16 close-ups across
the shot with the voice level under each, and asks the vision model whether the mouth follows the voice. Dry runs on the re-test
disagreed with a frame-by-frame look (passed shot 9 where Arthur's mouth barely moves, failed shot 1 which is fine), so it is off
(`ST_DRAMA_LIPCHECK = false`); a wrong fail would force needless remakes. Needs a real lip-sync measure (face landmarks or a
SyncNet-style model) before it can gate shots. The supplier name in files is a Content Credentials record that also marks the
video as AI-made: not removed, pending Joseph's decision.

### Lip-sync check live (2026-12-28, Joseph: "build the outside lip sync checker")
Replaced the vision-model version with a measured check (tools/lipcheck/, MediaPipe face landmarks) running on the existing
host: no new server or monthly cost. Every talking shot that passes the cast check is then lip-checked; a fail is a normal shot
fail (first one refunded and created again). Re-test results: 7 pass, shots 8 and 9 fail, both confirmed by eye.
Shots 8 and 9 remade (2026-12-28, Joseph: "remake shots 8 and 9"): the tool's own check failed both on lip sync and refunded them
(486 credits); remade free with the same words (AYmVCghC6CNLF9R3, ZBOw7e1np7SbBWed; shot 9's picture redone once so Arthur faces
the camera). Both pass the lip check (corr 0.54 / 0.56) and qa.py lip sync, words 100%, silent mouth; checked by eye. Preview updated.

### Sound drifting ahead of the lips in finished episodes (fixed 2026-12-28)
Joseph saw shot 9 go wrong "when the old man starts speaking his last lines". The clip itself was in sync; the episode join was
not: each clip's sound is a few hundredths of a second shorter/longer than its picture (AAC blocks vs 30 fps), and joining the
compressed parts let it add up, about 40-60 ms per clip, half a second by shot 9. Fixed in studio/episode.php (step 6): pictures
are joined as they are, each part's sound is cut/padded to exactly its picture's length as plain audio, then joined and encoded
once. Tested on the 9 re-test clips: 0 ms at every shot (was -309 ms by shot 9). The re-test preview was rebuilt the same way.
lipcheck.py now also reports the final phrase (move_end, open_end, end_from/end_to) and quiet stretches per face, for a planned
automatic "cut to the listener" on weak last words. Mini Dramas does not use them yet.

### Props and Quick mode (2027-01-01)
Joseph compared Mini Dramas with the iPhone app "Drma: AI Short Drama Maker" and picked two of its ideas ("1 and 3 only"):
- **Props**: the script now has up to 4 key objects (`props`: name, look, saved picture) and each shot lists the props in
  it. A prop saved as "place or thing" in the Brand Vault goes into the shot's reference pictures after the people (at most 3
  pictures per shot), and its look is written into the prompt ("exactly the same object in every shot"). The screen has a
  Props section: pick a saved picture, or Create picture and Save it (kind `prop`).
- **Quick mode**: "⚡ Quick mode: create the whole drama" on the start screen (writes the script, then runs quick mode) and
  "⚡ Quick mode: create everything left" on a drama. One confirmation shows the full price (missing cast and prop pictures +
  every shot), then it creates and saves the pictures one at a time and creates every shot. Talking shots still stop at their
  opening picture; "They all look right: create the videos" approves every waiting picture at once.
- Skipped for now: "what happens next" episodes with returning characters (item 2).
- Still private (st_beta). Backup of the replaced files: site-backups/studio-2027-01-01-before-drama-props. drama.js?v=4, sw spark-147.
